import pandas as pd

# Path to the file
file_path = 'c:\\Users\\MY  DELL\\OneDrive\\Documentos\\USFQ_MAESTRIA\\tesis\\dbs\\resultados_similitud_llm.csv'

# Load the CSV
print("Loading CSV...")
df = pd.read_csv(file_path)

# Show a sample before
if 'URL_Necesidades_Contratacion' in df.columns:
    print("Before:")
    print(df['URL_Necesidades_Contratacion'].head(3).tolist())
    
    # Replace the substring
    # The user wants to replace the first "NCO" with "compras"
    # Old: https://www.compraspublicas.gob.ec/ProcesoContratacion/NCO/NCO/NCORegistroDetalle.cpe?&id=...
    # New: https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORegistroDetalle.cpe?&id=...
    # We can effectively replace "/NCO/NCO/NCORegistroDetalle" with "/compras/NCO/NCORegistroDetalle"
    print("Replacing URLs...")
    df['URL_Necesidades_Contratacion'] = df['URL_Necesidades_Contratacion'].str.replace(
        '/NCO/NCO/', '/compras/NCO/', regex=False
    )
    
    print("After:")
    print(df['URL_Necesidades_Contratacion'].head(3).tolist())
    
    # Save back to CSV
    print("Saving to CSV...")
    df.to_csv(file_path, index=False, encoding='utf-8-sig')
    print("Done!")
else:
    print("Column 'URL_Necesidades_Contratacion' not found!")
