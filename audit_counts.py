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
    
    with open('audit_output.txt', 'w', encoding='utf-8') as f:
        f.write("-" * 30 + "\n")
        f.write(f"Total filas resultados_similitud_llm.csv: {total_res}\n")
        f.write(f"Total Match Confiable: {total_conf}\n")
        f.write(f"Mejor match por NCO (unico): {total_best}\n")
        f.write(f"Resultado Formal (Con el que se calculan los KPIs): {total_formal}\n")
        f.write("-" * 30 + "\n")
        
        alto = len(res_formal[res_formal['Porcentaje_Similaridad'] <= 90])
        bajo = len(res_formal[res_formal['Porcentaje_Similaridad'] > 90])
        
        f.write(f"Alto Cambio (>=10%): {alto}\n")
        f.write(f"Bajo Cambio (<10%): {bajo}\n")
        f.write(f"Suma KPI: {alto + bajo}\n")
        f.write("-" * 30 + "\n")
        f.write(f"Diferencia (NCOs con match pero NO formales): {total_best - total_formal}\n")

except Exception as e:
    with open('audit_output.txt', 'w') as f:
        f.write(f"Error: {e}")
