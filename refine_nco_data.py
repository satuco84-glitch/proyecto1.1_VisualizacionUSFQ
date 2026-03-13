import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import time
import os
import urllib3
import concurrent.futures
from threading import Lock

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configuración básica (Igual que el scraper)
URL_BASE = "https://www.compraspublicas.gob.ec"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json"
}

def extract_file_links(url_detalle):
    if not url_detalle or pd.isna(url_detalle): return []
    if url_detalle.startswith("../"):
        url_detalle = URL_BASE + "/ProcesoContratacion" + url_detalle[2:]
        
    download_links = []
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.get(url_detalle, headers=HEADERS, verify=False, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for a in soup.find_all('a', href=True):
                    href = a['href']
                    if "bajarArchivo" in href or "descargar" in href.lower() or "archivo" in href.lower():
                        if href.startswith("../"):
                            full_url = URL_BASE + "/ProcesoContratacion" + href[2:]
                        elif href.startswith("/"):
                            full_url = URL_BASE + href
                        else:
                            full_url = URL_BASE + "/ProcesoContratacion/compras/GE/" + href
                        if full_url not in download_links:
                            download_links.append(full_url)
                break
        except Exception:
            if attempt < max_retries - 1: time.sleep(2)
    return download_links[:10]

def extract_nco_dates(url_detalle):
    if not url_detalle or pd.isna(url_detalle): return "", ""
    if url_detalle.startswith("../"):
        url_detalle = URL_BASE + "/ProcesoContratacion" + url_detalle[2:]
    
    url_detalle = url_detalle.replace("/NCO/NCO/", "/compras/NCO/")
        
    fecha_publicacion = ""
    fecha_proforma = ""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.get(url_detalle, headers=HEADERS, verify=False, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for element in soup.find_all(['th', 'td', 'span', 'strong']):
                    text = element.text.strip().lower()
                    if 'fecha de publicación:' in text or 'fecha de publicación' in text:
                        next_element = element.find_next_sibling()
                        if not next_element: next_element = element.parent.find_next_sibling()
                        if next_element:
                            val = next_element.text.strip()
                            if re.match(r'\d{4}-\d{2}-\d{2}', val): fecha_publicacion = val
                    elif 'límite para la entrega de proformas:' in text or 'límite para la entrega de proforma' in text:
                        next_element = element.find_next_sibling()
                        if not next_element: next_element = element.parent.find_next_sibling()
                        if next_element:
                            val = next_element.text.strip()
                            if re.match(r'\d{4}-\d{2}-\d{2}', val): fecha_proforma = val
                
                if not fecha_publicacion or not fecha_proforma:
                    for th in soup.find_all('th'):
                        text = th.text.strip().lower()
                        if 'fecha de publicación' in text:
                            td = th.find_next_sibling('td')
                            if td: fecha_publicacion = td.text.strip()
                        elif 'entrega de proforma' in text:
                            td = th.find_next_sibling('td')
                            if td: fecha_proforma = td.text.strip()
                break
        except Exception:
            if attempt < max_retries - 1: time.sleep(2)
    return fecha_publicacion, fecha_proforma

def refine_row(row, write_lock, csv_filename):
    # Condición para refinar: falta fecha de publicación
    if pd.isna(row.get('Fecha_Publicacion_NCO', '')) or row.get('Fecha_Publicacion_NCO', '') == "":
        codigo = row.get('Codigo de Necesidad', 'Desconocido')
        url_proceso = row.get('Link de Proceso', '')
        
        if url_proceso:
            # Reconvertir URL de proceso a URL de detalle de NCO si es necesario
            # El scraper guarda: URL_BASE + "/ProcesoContratacion" + detalle_url[2:]
            # Ejemplo: https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORegistroDetalle.cpe?id=...
            # Las funciones esperan algo que empiece con ../ o absoluto.
            
            print(f"[*] Refinando: {codigo}")
            f_pub, f_prof = extract_nco_dates(url_proceso)
            archivos = extract_file_links(url_proceso)
            
            with write_lock:
                # Actualizar el row original (aunque sea una referencia local del thread)
                row['Fecha_Publicacion_NCO'] = f_pub
                row['Fecha_Entrega_Proforma'] = f_prof
                for i in range(1, 11):
                    row[f"Archivo_{i}"] = archivos[i-1] if i-1 < len(archivos) else ""
                
                return row
    return None

def main():
    csv_file = "necesidades_contratacion_2025.csv"
    if not os.path.exists(csv_file):
        print(f"[!] No existe el archivo {csv_file}")
        return

    print(f"[*] Cargando {csv_file}...")
    df = pd.read_csv(csv_file)
    
    # Asegurar columnas
    required_cols = ['Fecha_Publicacion_NCO', 'Fecha_Entrega_Proforma'] + [f"Archivo_{i}" for i in range(1, 11)]
    for col in required_cols:
        if col not in df.columns:
            df[col] = ""

    # Filtrar filas que necesitan refinamiento
    mask_missing = df['Fecha_Publicacion_NCO'].isna() | (df['Fecha_Publicacion_NCO'] == "")
    rows_to_refine = df[mask_missing].index.tolist()
    
    print(f"[*] Se encontraron {len(rows_to_refine)} filas con datos faltantes.")
    
    write_lock = Lock()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(refine_row, df.loc[idx].to_dict(), write_lock, csv_file): idx for idx in rows_to_refine}
        
        count = 0
        for future in concurrent.futures.as_completed(futures):
            idx = futures[future]
            updated_row = future.result()
            if updated_row:
                for k, v in updated_row.items():
                    df.at[idx, k] = v
                count += 1
                if count % 100 == 0:
                    print(f"[*] Guardando progreso... ({count}/{len(rows_to_refine)})")
                    df.to_csv(csv_file, index=False)
    
    df.to_csv(csv_file, index=False)
    print(f"[*] Refinamiento completado. Se actualizaron {count} filas.")

if __name__ == "__main__":
    main()
