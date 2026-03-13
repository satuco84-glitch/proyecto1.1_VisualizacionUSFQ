import pandas as pd
import json

try:
    df_nco = pd.read_csv('necesidades_contratacion_2025.csv', low_memory=False)
    # df_osdc = pd.read_csv('procesos_todos_sercop_2025.csv', low_memory=False)
    df_res = pd.read_csv('resultados_similitud.csv', low_memory=False)
    
    total_nco = len(df_nco)
    nco_in_res = df_res['Codigo_NCO'].nunique() if 'Codigo_NCO' in df_res.columns else 0
    
    if 'Codigo_NCO' not in df_res.columns and 'Codigo de Necesidad' in df_res.columns:
        nco_in_res = df_res['Codigo de Necesidad'].nunique()
        
    pct_coverted = (nco_in_res / total_nco) * 100 if total_nco > 0 else 0
    
    # Identify state column in OSDC or matching results
    estado_col = None
    if 'Estado_Procesos_Todos' in df_res.columns:
        estado_col = 'Estado_Procesos_Todos'
    elif 'Estado' in df_res.columns:
        estado_col = 'Estado'
    elif 'Estado_OSDC' in df_res.columns:
        estado_col = 'Estado_OSDC'
    elif 'Estado_y' in df_res.columns: # Sometimes merge adds suffixes
        estado_col = 'Estado_y'
        
    if estado_col:
        # We need the unique formal processes, because one NCO might map to one process, but `df_res` has process level rows or matches.
        # Usually one matched row is one process.
        states = df_res[estado_col].value_counts(normalize=True).to_dict()
        states_abs = df_res[estado_col].value_counts().to_dict()
    else:
        states = {}
        states_abs = {}
        
    res = {
        'total_nco': total_nco,
        'nco_with_process': nco_in_res,
        'percentage': pct_coverted,
        'states': states,
        'states_abs': states_abs,
        'res_columns': list(df_res.columns)
    }
    
    with open('out.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=2)
except Exception as e:
    with open('out.json', 'w', encoding='utf-8') as f:
        json.dump({"error": str(e)}, f)
