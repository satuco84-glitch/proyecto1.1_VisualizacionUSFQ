import pandas as pd

try:
    df = pd.read_csv('resultados_similitud_llm.csv')
    borderline = df[(df['Porcentaje_Similaridad'] >= 60.0) & (df['Porcentaje_Similaridad'] <= 61.5) & (df['Estado_Coincidencia'] == 'Match Confiable')]
    borderline = borderline.drop_duplicates(subset='Codigo_NCO')
    
    if len(borderline) > 0:
        sample = borderline.sample(n=min(5, len(borderline)), random_state=42)[['Entidad_Procesos_Todos', 'Objeto_Procesos_Todos', 'Descripcion_Necesidad', 'Porcentaje_Similaridad']]
        
        print(f"--- ANALISIS DE MUESTRA ({len(borderline)} matches encontrados en el limite 60-61.5%) ---")
        for idx, row in sample.iterrows():
            print(f"\n[ MATCH AL {row['Porcentaje_Similaridad']}% ]")
            print(f"ENTIDAD: {row['Entidad_Procesos_Todos']}")
            print(f"PLANEADO (NCO): {row['Descripcion_Necesidad']}")
            print(f"REALIDAD (OSDC): {row['Objeto_Procesos_Todos']}")
    else:
        print("No se encontraron matches en ese rango exacto.")
except Exception as e:
    print(f"Error: {e}")
