import requests
from bs4 import BeautifulSoup
import pandas as pd
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extract_fechas(id_soli_compra):
    url = f"https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/ProcesoContratacion/tab.php?tab=2&id={id_soli_compra}"
    print(f"Fetching {url}")
    
    response = requests.get(url, verify=False)
    if response.status_code != 200:
        print(f"Failed to fetch {url}, status code: {response.status_code}")
        return None
        
    soup = BeautifulSoup(response.content, 'html.parser')
    
    tables = soup.find_all('table')
    fechas_data = []
    
    for table in tables:
        rows = table.find_all('tr')
        if not rows: continue
        
        for row in rows:
            cols = row.find_all(['th', 'td'])
            col_texts = [col.text.strip() for col in cols]
            fechas_data.append(col_texts)
            
    return fechas_data

if __name__ == "__main__":
    id_soli = "7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo"
    data = extract_fechas(id_soli)
    
    if data:
        # Save to CSV
        df = pd.DataFrame(data)
        # Drop empty columns if any
        df = df.dropna(how='all', axis=1)
        if len(df.columns) == 2:
            df.columns = ['Descripcion', 'Fecha']
        df.to_csv('fechas_extraidas.csv', index=False, encoding='utf-8-sig')
        print(f"Extracted {len(df)} rows and saved to 'fechas_extraidas.csv'")
        print("\nPreview:")
        print(df.head())
