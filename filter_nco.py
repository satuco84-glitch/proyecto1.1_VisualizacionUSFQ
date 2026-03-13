import pandas as pd
import shutil
import os

try:
    print("1. Creando copia de seguridad...")
    # Crear backup
    shutil.copy2('necesidades_contratacion_2025.csv', 'necesidades_contratacion_2025_BACKUP.csv')
    print("Copia creada exitosamente como 'necesidades_contratacion_2025_BACKUP.csv'")
    
    # 2. Cargar el original
    print("2. Cargando base de datos...")
    df = pd.read_csv('necesidades_contratacion_2025.csv', low_memory=False)
    total_original = len(df)
    
    # 3. Filtrar eliminando Ínfimas Cuantías
    print("3. Filtrando Ínfimas Cuantías...")
    # Asegurarnos de limpiar strings por si acaso hay espacios
    df['Tipo de Necesidad'] = df['Tipo de Necesidad'].astype(str).str.strip()
    
    # Filtrar aquellos que NO sean "Ínfimas Cuantías"
    df_filtrado = df[df['Tipo de Necesidad'] != 'Ínfimas Cuantías'].copy()
    
    total_nuevo = len(df_filtrado)
    eliminados = total_original - total_nuevo
    
    print(f"Total original: {total_original:,}")
    print(f"Total después del filtro: {total_nuevo:,}")
    print(f"Se eliminaron {eliminados:,} Ínfimas Cuantías.")
    
    # 4. Guardar archivo limpio pisando el original
    print("4. Guardando archivo limpio...")
    df_filtrado.to_csv('necesidades_contratacion_2025.csv', index=False)
    print("Archivo 'necesidades_contratacion_2025.csv' actualizado exitosamente.")
    
except Exception as e:
    print(f"Ocurrió un error: {e}")
