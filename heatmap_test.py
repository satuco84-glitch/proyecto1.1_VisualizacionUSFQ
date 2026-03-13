import pandas as pd
import altair as alt

df = pd.read_csv('resultados_similitud.csv', nrows=1000)
df['Acronimo'] = df['Codigo_Proceso'].str.split('-').str[0]
conteo_acronimos = df['Acronimo'].value_counts()
acronimos_validos = conteo_acronimos[conteo_acronimos >= 10].index
df = df[df['Acronimo'].isin(acronimos_validos)].copy()

df['Rango_Similitud'] = pd.cut(
    df['Porcentaje_Similaridad'], 
    bins=[-1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], 
    labels=["0-10%", "11-20%", "21-30%", "31-40%", "41-50%", "51-60%", "61-70%", "71-80%", "81-90%", "91-100%"]
)
heatmap_data = df.groupby(['Acronimo', 'Rango_Similitud'], observed=False).size().reset_index(name='Cantidad_Procesos')

grafico = alt.Chart(heatmap_data).mark_rect().encode(
    x=alt.X('Rango_Similitud:O', title='Rango de Similitud'),
    y=alt.Y('Acronimo:N', title='Acrónimo de Contratación'),
    color=alt.Color('Cantidad_Procesos:Q', title='Cantidad', scale=alt.Scale(scheme='blues')),
).properties(title='Test', width=700, height=500)
print(heatmap_data.head())
print("OK")
