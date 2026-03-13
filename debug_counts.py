import pandas as pd

try:
    res = pd.read_csv('resultados_similitud_llm.csv')
    total_res = len(res)
    
    res_conf = res[res['Estado_Coincidencia'] == 'Match Confiable'].copy()
    total_conf = len(res_conf)
    
    res_best = res_conf.sort_values(['Codigo_NCO', 'Porcentaje_Similaridad'], ascending=[True, False]).drop_duplicates(subset='Codigo_NCO', keep='first').copy()
    total_best = len(res_best)
    
    def es_resultado_formal(estado):
        if pd.isna(estado): return False
        estado = str(estado).strip().lower()
        claves = ["adjudic", "contrat", "ejecución", "ejecucion", "recepción", "recepcion", "finalizada", "finalizado"]
        return any(k in estado for k in claves)
    
    res_formal = res_best[res_best['Estado_Procesos_Todos'].apply(es_resultado_formal)].copy()
    total_formal = len(res_formal)
    
    print("-" * 30)
    print(f"Total filas resultados_similitud_llm.csv: {total_res:,}")
    print(f"Total Match Confiable: {total_conf:,}")
    print(f"Mejor match por NCO (unico): {total_best:,}")
    print(f"Resultado Formal (Filtro actual): {total_formal:,}")
    print("-" * 30)
    
    alto = len(res_formal[res_formal['Porcentaje_Similaridad'] <= 90]) # Cambio >= 10
    bajo = len(res_formal[res_formal['Porcentaje_Similaridad'] > 90])
    
    print(f"Alto Cambio (>=10%): {alto:,}")
    print(f"Bajo Cambio (<10%): {bajo:,}")
    print(f"Suma KPI: {alto + bajo:,}")
    print("-" * 30)

except Exception as e:
    print(f"Error: {e}")
