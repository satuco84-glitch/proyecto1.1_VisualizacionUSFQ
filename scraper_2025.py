import pandas as pd
import time
import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL_BUSQUEDA = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1"
URL_BASE = "https://www.compraspublicas.gob.ec"
CSV_FILE = "procesos_todos_sercop_2025.csv"

def extract_from_current_page(driver):
    results = []
    
    # Identify the main results table.
    try:
        tables = driver.find_elements(By.TAG_NAME, 'table')
        target_table = None
        for tbl in tables:
            if "Código" in tbl.text and "Objeto" in tbl.text:
                target_table = tbl
                break
                
        if not target_table:
            print("[!] No se encontró la tabla de resultados en esta página.")
            return results
            
        rows = target_table.find_elements(By.TAG_NAME, 'tr')
        # Skip header
        for row in rows[1:]:
            cols = row.find_elements(By.TAG_NAME, 'td')
            if len(cols) >= 5:
                try:
                    codigo = cols[0].text.strip()
                    entidad = cols[1].text.strip()
                    objeto = cols[2].text.strip()
                    estado = cols[3].text.strip()
                    prov_canton = cols[4].text.strip()
                    
                    provincia = ""
                    ciudad = ""
                    if " / " in prov_canton:
                        provincia, ciudad = prov_canton.split(" / ", 1)
                    else:
                        provincia = prov_canton
                    
                    fecha_pub = ""
                    if len(cols) >= 7:
                        # Asumiendo que col 6 es fecha_pub
                        fecha_pub = cols[6].text.strip()
                    
                    # Check link
                    links = cols[0].find_elements(By.TAG_NAME, 'a')
                    if len(links) > 0:
                        href = links[0].get_attribute('href')
                        url_proceso = URL_BASE + href if href.startswith('/') else href
                        if url_proceso and not url_proceso.startswith('http'):
                            url_proceso = URL_BASE + '/' + url_proceso.lstrip('/')
                    else:
                        url_proceso = ""
                        
                    enlaces_archivos = ""
                    
                    # Open details page if we have a URL
                    # In Selenium we will open a new tab, do the work, and close it
                    if url_proceso:
                        driver.execute_script("window.open('');")
                        driver.switch_to.window(driver.window_handles[-1])
                        
                        try:
                            driver.get(url_proceso)
                            
                            # Click the "Archivos" tab if it exists to load the files list
                            try:
                                archivos_tab = driver.find_element(By.XPATH, '//*[text()="Archivos" or text()=" Archivos "]')
                                archivos_tab.click()
                                time.sleep(1.5) # Wait for network
                            except:
                                pass
                            
                            doc_links = []
                            anchors = driver.find_elements(By.TAG_NAME, 'a')
                            for a in anchors:
                                a_href = a.get_attribute('href')
                                if a_href and ("bajarArchivo" in a_href or "descargar" in a_href.lower() or "archivo" in a_href.lower()):
                                    full_url = URL_BASE + a_href if a_href.startswith('/') else a_href
                                    if not full_url.startswith('http'):
                                        full_url = URL_BASE + '/' + a_href
                                    doc_links.append(full_url)
                            enlaces_archivos = " | ".join(list(set(doc_links)))
                            
                        except Exception as e:
                            print(f"  [!] Error en detalles de {codigo}: {e}")
                        finally:
                            driver.close()
                            driver.switch_to.window(driver.window_handles[0])
                    else:
                        print(f"  [-] Sin enlace de detalle para: {codigo}")
                    
                    print(f"  -> Extraído: {codigo} | Archivos: {len(enlaces_archivos.split('|')) if enlaces_archivos else 0}")
                    results.append({
                        "Codigo": codigo,
                        "Entidad": entidad,
                        "Objeto": objeto,
                        "Estado": estado,
                        "Provincia": provincia,
                        "Ciudad": ciudad,
                        "Fecha_Publicacion": fecha_pub,
                        "URL": url_proceso,
                        "Enlaces_Archivos": enlaces_archivos
                    })
                except Exception as e:
                    pass
    except Exception as e:
        print("[!] Error procesando tabla:", e)
        
    return results

def main():
    print("\n" + "="*50)
    print(" INICIANDO SCRAPER DE SERCOP (MODO SELENIUM / UNDETECTED) ")
    print("="*50)
    
    all_data = []
    # Load existing if any
    if os.path.exists(CSV_FILE):
        existing_df = pd.read_csv(CSV_FILE)
        all_data = existing_df.to_dict('records')
        print(f"[*] Se encontraron {len(all_data)} registros previos en {CSV_FILE}.")
    
    # Initialize undetected_chromedriver
    options = uc.ChromeOptions()
    options.add_argument("--disable-popup-blocking")
    # Uncomment next line to run headless
    # options.add_argument("--headless")
    
    # Se fuerza version_main=145 por error de incompatibilidad del driver
    driver = uc.Chrome(options=options, version_main=145)
    
    try:
        driver.maximize_window()
        driver.get(URL_BUSQUEDA)
        
        print("\n[INSTRUCCIONES MANUALES]")
        print("1. En la ventana de Chrome, puedes dejar los campos Tipo y Estado en 'Todos' (o sus valores por defecto).")
        print("2. Configura las FECHAS de tu búsqueda para obtener el año entero (ej. Desde: 2025-01-01, Hasta: 2025-12-31).")
        print("3. Resuelve el Captcha a mano y haz clic en 'Buscar'.")
        print("4. Espera a que se cargue la tabla con las decenas de resultados en la página.")
        
        input("\n>>> [PRESIONA ENTER AQUÍ] cuando la PRIMERA página de resultados esté totalmente visible... ")
        
        current_page_num = 1
        while True:
            print(f"\n[*] Extrayendo datos de la página actual ({current_page_num})...")
            
            page_results = extract_from_current_page(driver)
            all_data.extend(page_results)
            
            print(f"[+] {len(page_results)} procesos extraídos en esta página.")
            
            # Save progressively
            df = pd.DataFrame(all_data)
            df = df.drop_duplicates(subset=['Codigo'])
            df.to_csv(CSV_FILE, index=False, encoding='utf-8')
            print(f"[*] Respaldo guardado iterativamente. Total acumulado único: {len(df)}")
            
            # Paginación Automática
            try:
                # Buscamos enlaces de paginación con '>' o 'Siguiente'
                # SERCOP a veces presenta saltos como '>>'
                siguiente_btn = driver.find_elements(By.XPATH, "//a[text()='>' or text()='>>' or text()='Siguiente']")
                
                if len(siguiente_btn) > 0:
                    print("[*] Avanzando automáticamente a la siguiente página...")
                    
                    # Nos aseguramos de dar click en el último botón de la paginación inferior para evitar el de arriba
                    driver.execute_script("arguments[0].scrollIntoView();", siguiente_btn[-1])
                    time.sleep(1) # Esperar 1 segundo tal cual solicitó el usuario
                    
                    siguiente_btn[-1].click()
                    
                    # Esperamos a que la nueva tabla cargue (para que no procese datos viejos)
                    WebDriverWait(driver, 10).until(
                        EC.staleness_of(siguiente_btn[-1])
                    )
                    
                    time.sleep(1.5) # Un poco de tiempo para que Javascript asiente el DOM de la nueva tabla
                    current_page_num += 1
                else:
                    print("[+] No se encontraron botones para la siguiente página. Extracción completa.")
                    break
                    
            except Exception as e:
                print(f"[!] Aviso al intentar avanzar de página: {e}")
                print("[-] Puede que ya no existan más resultados o la sesión haya caducado.")
                break
                
        print(f"\n[OK] Extracción finalizada. {len(df)} resultados consolidados en {CSV_FILE}.")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
