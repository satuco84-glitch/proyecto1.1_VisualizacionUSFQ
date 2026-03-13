import pandas as pd

try:
    df = pd.read_csv('resultados_similitud.csv')
    df['Similitud_Entera'] = pd.to_numeric(df['Porcentaje_Similaridad'], errors='coerce').fillna(0).astype(int)
    
    conteo = df['Similitud_Entera'].value_counts().sort_index()
    
    print("| % Similitud | Cantidad de Procesos |")
    print("|:---:|:---:|")
    for pct in range(0, 101):
        count = conteo.get(pct, 0)
        # Solo imprimir si hay procesos en ese porcentaje, o si el usuario quiere del 1 al 100 riguroso:
        if pct == 0 or count > 0 or True: 
            print(f"| {pct}% | {count:,} |")
            
except Exception as e:
    print(f"Error: {e}")
