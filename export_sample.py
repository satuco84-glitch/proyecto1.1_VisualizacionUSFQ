import pandas as pd
import json

df = pd.read_csv('resultados_similitud_llm.csv')
borderline = df[(df['Porcentaje_Similaridad'] >= 60.0) & (df['Porcentaje_Similaridad'] <= 61.5) & (df['Estado_Coincidencia'] == 'Match Confiable')].drop_duplicates(subset='Codigo_NCO')
sample = borderline.sample(n=min(5, len(borderline)), random_state=42)[['Entidad_Procesos_Todos', 'Objeto_Procesos_Todos', 'Descripcion_Necesidad', 'Porcentaje_Similaridad']]

matches = []
for idx, row in sample.iterrows():
    matches.append({
        'Similitud': row['Porcentaje_Similaridad'],
        'Entidad': row['Entidad_Procesos_Todos'],
        'NCO': row['Descripcion_Necesidad'],
        'OSDC': row['Objeto_Procesos_Todos']
    })

with open('borderline_sample.json', 'w', encoding='utf-8') as f:
    json.dump(matches, f, ensure_ascii=False, indent=2)
