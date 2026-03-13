import pandas as pd
import requests
from bs4 import BeautifulSoup
import urllib3
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# We will reuse the same logic
def extract_nco_dates(url_detalle):
    if pd.isna(url_detalle) or not str(url_detalle).startswith("http"):
        return "", ""
        
    fecha_publicacion = ""
    fecha_proforma = ""
    try:
        response = requests.get(url_detalle, verify=False, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Scrape as designed
        for element in soup.find_all(['th', 'td', 'span', 'strong']):
            text = element.text.strip().lower()
            
            if 'fecha de publicación:' in text or 'fecha de publicación' in text:
                next_element = element.find_next_sibling()
                if not next_element:
                    next_element = element.parent.find_next_sibling()
                if next_element:
                    val = next_element.text.strip()
                    if re.match(r'\d{4}-\d{2}-\d{2}', val):
                        fecha_publicacion = val
                        
            elif 'límite para la entrega de proformas:' in text or 'límite para la entrega de proforma' in text:
                next_element = element.find_next_sibling()
                if not next_element:
                    next_element = element.parent.find_next_sibling()
                if next_element:
                    val = next_element.text.strip()
                    if re.match(r'\d{4}-\d{2}-\d{2}', val):
                        fecha_proforma = val
                        
        if not fecha_publicacion or not fecha_proforma:
            for th in soup.find_all('th'):
                text = th.text.strip().lower()
                if 'fecha de publicación' in text:
                    td = th.find_next_sibling('td')
                    if td:
                        fecha_publicacion = td.text.strip()
                elif 'entrega de proforma' in text:
                    td = th.find_next_sibling('td')
                    if td:
                        fecha_proforma = td.text.strip()
    except Exception as e:
        pass
        
    return fecha_publicacion, fecha_proforma

def extract_pc_dates(url):
    if pd.isna(url) or "idSoliCompra=" not in str(url):
        return "", ""
        
    id_soli = str(url).split("idSoliCompra=")[1].split("&")[0]
    tab_url = f"https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/ProcesoContratacion/tab.php?tab=2&id={id_soli}"
    
    fecha_pub = ""
    fecha_entrega = ""
    try:
        response = requests.get(tab_url, verify=False, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cols = row.find_all(['th', 'td'])
                if len(cols) >= 2:
                    text = cols[0].text.strip().lower()
                    val = cols[1].text.strip()
                    
                    if 'fecha de publicación' in text:
                        fecha_pub = val
                    elif 'fecha límite de entrega' in text or 'entrega de oferta' in text:
                        fecha_entrega = val
    except Exception as e:
        pass
        
    return fecha_pub, fecha_entrega

def process_row(index, row):
    url_nco = row.get('URL_Necesidades_Contratacion', '')
    url_pc = row.get('URL_Procesos_Todos', '')
    
    pub_nco, prof_nco = extract_nco_dates(url_nco)
    pub_pc, ent_pc = extract_pc_dates(url_pc)
    
    return index, pub_nco, prof_nco, pub_pc, ent_pc

def update_csv():
    # File to update
    file_path = 'c:\\Users\\MY  DELL\\OneDrive\\Documentos\\USFQ_MAESTRIA\\tesis\\dbs\\resultados_similitud_llm.csv'
    print(f"Loading {file_path}")
    df = pd.read_csv(file_path)
    
    if 'Fecha_Publicacion_NCO' not in df.columns:
        df['Fecha_Publicacion_NCO'] = ""
    if 'Fecha_Entrega_Proforma' not in df.columns:
        df['Fecha_Entrega_Proforma'] = ""
    if 'Fecha_Publicacion_Procesos' not in df.columns:
        df['Fecha_Publicacion_Procesos'] = ""
    if 'Fecha_Entrega_Procesos' not in df.columns:
        df['Fecha_Entrega_Procesos'] = ""
        
    # We will process in parallel mapping index -> (pub, prof)
    print("Extracting URLs in parallel...")
    total = len(df)
    
    # Selecting all rows to be processed
    test_df = df.copy()
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(process_row, index, row): index for index, row in test_df.iterrows()}
        for i, future in enumerate(as_completed(futures)):
            index, pub_nco, prof_nco, pub_pc, ent_pc = future.result()
            if i % 100 == 0:
                print(f"[{i}/{total}] Procesando...")
                
            df.at[index, 'Fecha_Publicacion_NCO'] = pub_nco
            df.at[index, 'Fecha_Entrega_Proforma'] = prof_nco
            df.at[index, 'Fecha_Publicacion_Procesos'] = pub_pc
            df.at[index, 'Fecha_Entrega_Procesos'] = ent_pc

    # Save to a new file so the user can see it works
    out_file = 'resultados_similitud_llm_fechas_completas.csv'
    df.to_csv(out_file, index=False, encoding='utf-8-sig')
    print(f"Saved to {out_file}")
    print("Preview of first 5 rows' dates:")
    print(df[['URL_Necesidades_Contratacion', 'Fecha_Publicacion_NCO', 'Fecha_Entrega_Proforma', 'URL_Procesos_Todos', 'Fecha_Publicacion_Procesos', 'Fecha_Entrega_Procesos']].head())
    
if __name__ == '__main__':
    update_csv()
