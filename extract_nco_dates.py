import requests
from bs4 import BeautifulSoup
import urllib3
import re

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extract_nco_dates(url):
    print(f"Fetching {url}")
    response = requests.get(url, verify=False)
    if response.status_code != 200:
        print(f"Failed to fetch {url}, status code: {response.status_code}")
        return None, None
        
    soup = BeautifulSoup(response.content, 'html.parser')
    
    fecha_publicacion = None
    fecha_proforma = None
    
    # In the provided HTML structure, these details usually appear in elements like:
    # <th>Fecha de Publicación:</th><td>2025-01-01 10:00:00</td>
    # Or in spans, or divs.
    
    # Find all table cells or span pairs
    for element in soup.find_all(['th', 'td', 'span', 'strong']):
        text = element.text.strip().lower()
        
        if 'fecha de publicación:' in text or 'fecha de publicación' in text:
            # Look at next sibling or parent's next element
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
                    
    # Sometimes it's structured as a table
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

    return fecha_publicacion, fecha_proforma

if __name__ == "__main__":
    url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORegistroDetalle.cpe?&id=yXU4nZQiEz0ebou4uAqlji8NzrIPweHE5ueEtSuoz1Q,&op=0"
    pub, proforma = extract_nco_dates(url)
    
    print("\n--- Resultados ---")
    print(f"Fecha de Publicación: {pub}")
    print(f"Fecha de Entrega de Proforma: {proforma}")
