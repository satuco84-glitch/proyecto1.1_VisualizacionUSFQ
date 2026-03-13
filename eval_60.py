import pandas as pd
df = pd.read_csv('resultados_similitud_llm.csv')
borderline = df[(df['Porcentaje_Similaridad'] >= 60.0) & (df['Porcentaje_Similaridad'] < 62.0) & (df['Estado_Coincidencia'] == 'Match Confiable')].drop_duplicates(subset='Codigo_NCO')
sample = borderline.sample(n=min(5, len(borderline)), random_state=42)[['Entidad_Procesos_Todos', 'Objeto_Procesos_Todos', 'Descripcion_Necesidad', 'Porcentaje_Similaridad']]
for idx, row in sample.iterrows():
    print(f'\n--- MATCH AL {row.Porcentaje_Similaridad}% ---')
    print(f'ENTIDAD: {row.Entidad_Procesos_Todos}')
    print(f'NCO (Soñado): {row.Descripcion_Necesidad}')
    print(f'OSDC (Realidad): {row.Objeto_Procesos_Todos}')
