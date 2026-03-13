import requests
import urllib3
from bs4 import BeautifulSoup
import pandas as pd
import json
import re
import os
import time
import concurrent.futures
from threading import Lock

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Endpoints
URL_BASE = "https://www.compraspublicas.gob.ec"
URL_DATATABLES = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORetornaRegistros.cpe?lot=1"
CSV_FILE = "scraper_necesidades_contratacion.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json"
}

def extract_file_links(url_detalle):
    """
    Ingresa a la URL del detalle del proceso y extrae hasta 10 enlaces de descarga.
    """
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
                break # Éxito, salir del loop de reintentos
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"      [!] Error final obteniendo archivos: {e}")
            else:
                time.sleep(2) # Esperar antes de reintentar
                
    return download_links[:10]

def extract_nco_dates(url_detalle):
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
                break # Éxito
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"      [!] Error final obteniendo fechas NCO: {e}")
            else:
                time.sleep(2)
                
    return fecha_publicacion, fecha_proforma

def parse_html_url(html_str):
    """Extrae la URL y el nombre de la entidad del bloque HTML retornado por Datatables."""
    if not html_str:
        return "", ""
        
    soup = BeautifulSoup(html_str, 'html.parser')
    a_tag = soup.find('a')
    if a_tag:
        return a_tag.get('href', ''), a_tag.text.strip()
    return "", html_str.strip()

def fetch_page_block(start_offset, chunk_size, val_tipo, val_estado, target_year, codigos_procesados):
    """Fetches a single block of records using Legacy DataTables v1.9 parameters."""
    payload = {
        "sEcho": 1,
        "iColumns": 10,
        "sColumns": ",,,,,,,,,",
        "iDisplayStart": start_offset,
        "iDisplayLength": chunk_size,
        "mDataProp_0": "tipo_necesidad",
        "sSearch_0": val_tipo,
        "bRegex_0": "false",
        "bSearchable_0": "true",
        "bSortable_0": "false",
        
        "mDataProp_1": "codigo_contratacion",
        "sSearch_1": "",
        "bRegex_1": "false",
        "bSearchable_1": "true",
        "bSortable_1": "true",
        
        "mDataProp_2": "fecha_publicacion",
        "sSearch_2": "",
        "bRegex_2": "false",
        "bSearchable_2": "true",
        "bSortable_2": "false",
        
        "mDataProp_5": "estado",
        "sSearch_5": val_estado,
        "bRegex_5": "false",
        "bSearchable_5": "true",
        "bSortable_5": "true",
        
        "sSearch": "",
        "bRegex": "false",
        "iSortCol_0": 2,
        "sSortDir_0": "desc",
        "iSortingCols": 1
    }
    
    local_records = []
    
    try:
        response = requests.post(URL_DATATABLES, data=payload, headers=HEADERS, verify=False, timeout=30)
        response.raise_for_status()
        data_json = response.json()
        
        # In Datatables v1.9 format, the array is typically called 'aaData', falling back to 'data'
        records = data_json.get('aaData', data_json.get('data', []))
        total_records = data_json.get('iTotalDisplayRecords', 0)
        
        for rec in records:
            fecha_pub = rec.get('fecha_publicacion', '')
            try:
                record_year = int(fecha_pub.split('-')[0])
            except:
                record_year = 0
                
            codigo = rec.get('codigo_contratacion', '')
            
            if not codigo or codigo in codigos_procesados:
                continue
                
            row_dict = {
                "Codigo de Necesidad": codigo,
            }
            
            # Only do the heavy extraction work if the year matches our target
            if record_year == target_year:
                tipo = rec.get('tipo_necesidad', '')
                objeto = rec.get('objeto_contratacion', '')
                estado = rec.get('estado', '')
                direccion = rec.get('direccion_entrega', '')
                
                raw_url_html = rec.get('url', '')
                detalle_url, entidad = parse_html_url(raw_url_html)
                
                print(f"      [{start_offset}] -> Procesando: {codigo}")
                archivos = extract_file_links(detalle_url) if detalle_url else []
                fecha_pub_nco, fecha_prof_nco = extract_nco_dates(detalle_url) if detalle_url else ("", "")
                
                row_dict.update({
                    "Tipo de Necesidad": tipo,
                    "Fecha de Publicacion": fecha_pub,
                    "Descripcion": objeto,
                    "Estado": estado,
                    "Entidad Contratante": entidad,
                    "Direccion de Entrega": direccion,
                    "Link de Proceso": (URL_BASE + "/ProcesoContratacion" + detalle_url[2:] if detalle_url.startswith("../") else detalle_url).replace("/NCO/NCO/", "/compras/NCO/"),
                    "Fecha_Publicacion_NCO": fecha_pub_nco,
                    "Fecha_Entrega_Proforma": fecha_prof_nco
                })
                
                for i in range(1, 11):
                    link_val = archivos[i-1] if i-1 < len(archivos) else ""
                    row_dict[f"Archivo_{i}"] = link_val
                    
            elif record_year != target_year and codigo:
                pass
                
            local_records.append(row_dict)
            
        return local_records, total_records
        
    except Exception as e:
        print(f"  [!] Error en bloque {start_offset}: {e}")
        return [], 0

def fetch_sercop_nco(target_year, chunk_size=1000, max_workers=10):
    print(f"\n{'='*50}")
    print(f" INICIANDO SCRAPER DE NECESIDADES DE CONTRATACIÓN (NCO) ")
    print(f" AÑO OBJETIVO: {target_year} | HILOS: {max_workers}")
    print(f"{'='*50}\n")
    
    all_records = []
    codigos_procesados = set()
    csv_filename = f"necesidades_contratacion_{target_year}.csv"
    
    if os.path.exists(csv_filename):
        try:
            df_existente = pd.read_csv(csv_filename)
            all_records = df_existente.to_dict('records')
            codigos_procesados = set(df_existente['Codigo de Necesidad'].tolist())
            print(f"[*] Se encontraron {len(codigos_procesados)} registros previos en {csv_filename}. Reanudando...")
        except Exception as e:
            print(f"[!] Error leyendo {csv_filename}: {e}")
            
    tipos_necesidad = [("54089", "Contratación"), ("54092", "Ínfima Cuantía")]
    estados = [("476", "Finalizada")]
    
    write_lock = Lock()

    
    for val_tipo, nombre_tipo in tipos_necesidad:
        for val_estado, nombre_estado in estados:
            print(f"\n>>> Buscando: [{nombre_tipo}] - Estado: [{nombre_estado}]")
            
            # Request total records first with chunk length 1
            payload_base = {
                "sEcho": 1,
                "iColumns": 10,
                "sColumns": ",,,,,,,,,",
                "iDisplayStart": 0,
                "iDisplayLength": 1,
                "mDataProp_0": "tipo_necesidad",
                "sSearch_0": val_tipo,
                "bRegex_0": "false",
                "bSearchable_0": "true",
                "bSortable_0": "false",
                
                "mDataProp_1": "codigo_contratacion",
                "sSearch_1": "",
                "bRegex_1": "false",
                "bSearchable_1": "true",
                "bSortable_1": "true",
                
                "mDataProp_2": "fecha_publicacion",
                "sSearch_2": "",
                "bRegex_2": "false",
                "bSearchable_2": "true",
                "bSortable_2": "false",
                
                "mDataProp_5": "estado",
                "sSearch_5": val_estado,
                "bRegex_5": "false",
                "bSearchable_5": "true",
                "bSortable_5": "true",
                
                "sSearch": "",
                "bRegex": "false",
                "iSortCol_0": 2,
                "sSortDir_0": "desc",
                "iSortingCols": 1
            }
            try:
                base_resp = requests.post(URL_DATATABLES, data=payload_base, headers=HEADERS, verify=False, timeout=20)
                base_data = base_resp.json()
                total_records_for_category = int(base_data.get('iTotalDisplayRecords', 0))
                if total_records_for_category == 0:
                    print("  [+] No se encontraron datos para esta categoría.")
                    continue
                print(f"  [+] Total de registros en esta categoría en la base Sercop: {total_records_for_category}")
            except Exception as e:
                print(f"  [!] Error al obtener lote base: {e}")
                continue

            # We fetch blocks concurrently for all available items
            blocks = list(range(0, total_records_for_category, chunk_size))
            print(f"  [*] Procesando {len(blocks)} lotes de {chunk_size} items...")

            # Para evitar sobrecargar a requests en categorías enormes de 200k,
            # iteraremos los futures en pequeños grupos de "concurrent_batches" (ej. 10 a la vez)
            batch_size_groups = max_workers * 2
            
            for i in range(0, len(blocks), batch_size_groups):
                current_blocks = blocks[i:i + batch_size_groups]
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                    futures = {
                        executor.submit(
                            fetch_page_block, offset, chunk_size, val_tipo, val_estado, target_year, codigos_procesados
                        ): offset for offset in current_blocks
                    }
                    
                    for future in concurrent.futures.as_completed(futures):
                        offset = futures[future]
                        try:
                            records, _total = future.result()
                                
                            if records:
                                with write_lock:
                                    registros_nuevos = 0
                                    for row in records:
                                        # Only save records that have actual target year metadata extracted
                                        if 'Fecha de Publicacion' in row and row['Codigo de Necesidad'] not in codigos_procesados:
                                            all_records.append(row)
                                            codigos_procesados.add(row['Codigo de Necesidad'])
                                            registros_nuevos += 1
                                            
                                    # Incremental save
                                    if len(all_records) > 0 and registros_nuevos > 0:
                                        df_temp = pd.DataFrame(all_records)
                                        df_temp.to_csv(csv_filename, index=False, encoding='utf-8')
                        except Exception as exc:
                            print(f"  [!] Hilo {offset} generó excepción: {exc}")
                        
            # Intermediate save per category
            if all_records:
                df_temp = pd.DataFrame(all_records)
                df_temp.to_csv(csv_filename, index=False, encoding='utf-8')
                
    # Guardado final
    print("\n" + "="*50)
    print(f"[OK] Extracción completa.")
    if all_records:
        df_final = pd.DataFrame(all_records)
        df_final.to_csv(csv_filename, index=False, encoding='utf-8')
        print(f"[+] Total de registros consolidados: {len(df_final)}")
        print(f"[+] Guardado en: {csv_filename}")
    else:
        print("[-] No se encontraron registros para el año especificado.")

if __name__ == "__main__":
    try:
        anio = int(input("Ingrese el año que desea descargar (ej. 2025): "))
        fetch_sercop_nco(anio)
    except ValueError:
        print("Error: Por favor introduzca un número de año válido.")
