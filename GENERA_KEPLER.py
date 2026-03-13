import pandas as pd
import geopandas as gpd
import unicodedata
import re

# =========================
# 1. Funciones auxiliares
# =========================
def normalizar_texto(x):
    if pd.isna(x):
        return None
    x = str(x).strip().lower()
    x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode("utf-8")
    x = re.sub(r"[^a-z0-9\s]", " ", x)
    x = re.sub(r"\s+", " ", x).strip()
    return x

def elegir_columna(df, candidatas):
    for c in candidatas:
        if c in df.columns:
            return c
    raise ValueError(f"No encontré ninguna de estas columnas: {candidatas}")

# =========================
# 2. Cargar GeoJSON de Ecuador
# =========================
geo_url = "https://raw.githubusercontent.com/erickedu85/dataset/refs/heads/master/geo/ecuador.geojson"
gdf = gpd.read_file(geo_url)

print("Columnas del GeoJSON:")
print(gdf.columns.tolist())

# Ajusta automáticamente columnas probables
col_canton_geo = elegir_columna(gdf, ["DPA_DESCAN", "canton", "CANTON", "name", "NAME_2"])
col_prov_geo   = elegir_columna(gdf, ["DPA_DESPRO", "provincia", "PROVINCIA", "name_1", "NAME_1"])

# =========================
# 3. Calcular centroides
# =========================
# Se proyecta primero para evitar centroides incorrectos en coordenadas geográficas
gdf_proj = gdf.to_crs(epsg=3857)
centroides_proj = gdf_proj.geometry.centroid
centroides_wgs84 = gpd.GeoSeries(centroides_proj, crs="EPSG:3857").to_crs(epsg=4326)

gdf["longitud"] = centroides_wgs84.x
gdf["latitud"] = centroides_wgs84.y

# =========================
# 4. Crear catálogo de cantones
# =========================
catalogo = gdf[[col_prov_geo, col_canton_geo, "latitud", "longitud"]].copy()
catalogo.columns = ["provincia_geo", "canton_geo", "latitud", "longitud"]

catalogo["provincia_norm"] = catalogo["provincia_geo"].apply(normalizar_texto)
catalogo["canton_norm"] = catalogo["canton_geo"].apply(normalizar_texto)

catalogo = catalogo.drop_duplicates(subset=["provincia_norm", "canton_norm"]).copy()

# Guarda catálogo por si quieres revisarlo
catalogo.to_csv("catalogo_cantones_centroides.csv", index=False, encoding="utf-8-sig")

print("\nEjemplo del catálogo:")
print(catalogo.head())

# =========================
# 5. Cargar resultados de similitud
# =========================
df = pd.read_csv("resultados_similitud.csv")

print("\nColumnas de resultados_similitud.csv:")
print(df.columns.tolist())

# =========================
# 6. Filtrar mejores matches
# =========================
df["Porcentaje_Similaridad"] = pd.to_numeric(df["Porcentaje_Similaridad"], errors="coerce")

df_conf = df[df["Estado_Coincidencia"] == "Match Confiable"].copy()

df_best = (
    df_conf
    .sort_values(["Codigo_NCO", "Porcentaje_Similaridad"], ascending=[True, False])
    .drop_duplicates(subset="Codigo_NCO", keep="first")
    .copy()
)

# =========================
# 7. Crear variables analíticas
# =========================
df_best["cambio_textual"] = 100 - df_best["Porcentaje_Similaridad"]
df_best["alto_cambio"] = df_best["cambio_textual"] >= 20

# Tipo de contratación desde Codigo_Proceso
if "Codigo_Proceso" in df_best.columns:
    df_best["tipo_contratacion"] = (
        df_best["Codigo_Proceso"]
        .astype(str)
        .str.split("-")
        .str[0]
    )
else:
    df_best["tipo_contratacion"] = None

# =========================
# 8. Preparar claves para unir con el catálogo
# =========================
# Aquí asumo:
# - Provincia = provincia
# - Ciudad = cantón o ciudad de referencia en tu dataset
# Si tu archivo tiene una columna llamada Canton, cámbiala aquí.
col_prov_df = elegir_columna(df_best, ["Provincia", "provincia", "PROVINCIA"])
col_canton_df = elegir_columna(df_best, ["Ciudad", "Canton", "Cantón", "canton", "ciudad", "CIUDAD"])

df_best["provincia_norm"] = df_best[col_prov_df].apply(normalizar_texto)
df_best["canton_norm"] = df_best[col_canton_df].apply(normalizar_texto)

# =========================
# 9. Unión con catálogo geográfico
# =========================
df_geo = df_best.merge(
    catalogo[["provincia_norm", "canton_norm", "latitud", "longitud"]],
    on=["provincia_norm", "canton_norm"],
    how="left"
)

# =========================
# 10. Revisar faltantes geográficos
# =========================
faltantes = df_geo[df_geo["latitud"].isna()][[col_prov_df, col_canton_df]].drop_duplicates()

print(f"\nProcesos sin coordenadas: {df_geo['latitud'].isna().sum():,}")
print("\nPrimeros cantones/ciudades sin match geográfico:")
print(faltantes.head(20))

faltantes.to_csv("cantones_sin_match_geografico.csv", index=False, encoding="utf-8-sig")

# =========================
# 11. Exportar CSV listo para Kepler
# =========================
columnas_salida = [
    "Codigo_NCO",
    "Codigo_Proceso",
    "Entidad_Procesos_Todos",
    "Estado_Procesos_Todos",
    "Porcentaje_Similaridad",
    "cambio_textual",
    "alto_cambio",
    "tipo_contratacion",
    col_prov_df,
    col_canton_df,
    "latitud",
    "longitud"
]

# Deja solo columnas existentes
columnas_salida = [c for c in columnas_salida if c in df_geo.columns]

kepler_df = df_geo[columnas_salida].copy()

# Solo filas con coordenadas válidas
kepler_df = kepler_df.dropna(subset=["latitud", "longitud"]).copy()

kepler_df.to_csv("procesos_kepler_puntos.csv", index=False, encoding="utf-8-sig")

print("\nArchivo generado:")
print("procesos_kepler_puntos.csv")
print(f"Filas exportadas: {len(kepler_df):,}")