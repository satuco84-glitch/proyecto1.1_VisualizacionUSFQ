import requests
from bs4 import BeautifulSoup
import urllib3
import re

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_extract_pc_dates(url):
    print(f"Original URL: {url}")
    # Extract idSoliCompra
    id_soli = ""
    if "idSoliCompra=" in url:
        id_soli = url.split("idSoliCompra=")[1].split("&")[0]
    
    if not id_soli:
        return None, None
        
    tab_url = f"https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/ProcesoContratacion/tab.php?tab=2&id={id_soli}"
    print(f"Fetching Tab URL: {tab_url}")
    
    response = requests.get(tab_url, verify=False, timeout=15)
    if response.status_code != 200:
        return None, None
        
    soup = BeautifulSoup(response.content, 'html.parser')
    
    fecha_pub = ""
    fecha_entrega = ""
    
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            cols = row.find_all(['th', 'td'])
            if len(cols) >= 2:
                text = cols[0].text.strip().lower()
                val = cols[1].text.strip()
                
                # Try to find target fields
                if 'fecha de publicación' in text:
                    fecha_pub = val
                elif 'fecha límite de entrega' in text or 'oferta' in text or 'proforma' in text or 'entrega' in text:
                    # Let's just print to see
                    print(f"Potential Delivery Date Field: '{text}' -> '{val}'")
                    if 'fecha límite de entrega' in text or 'entrega de oferta' in text:
                        fecha_entrega = val
                        
    return fecha_pub, fecha_entrega

if __name__ == "__main__":
    url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/informacionProcesoContratacion2.cpe?idSoliCompra=7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo"
    pub, ent = test_extract_pc_dates(url)
    print(f"Pub: {pub}, Entrega: {ent}")
