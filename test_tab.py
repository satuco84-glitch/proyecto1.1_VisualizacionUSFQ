import requests
from bs4 import BeautifulSoup
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

base_urls = [
    "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/ProcesoContratacion/tab.php?tab=2&id=7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo",
    "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/tab.php?tab=2&id=7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo",
    "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/tab.php?tab=2&id=7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo"
]

for url in base_urls:
    print(f"Trying {url}")
    response = requests.get(url, verify=False)
    print("Status:", response.status_code)
    if response.status_code == 200 and len(response.text) > 100:
        soup = BeautifulSoup(response.content, 'html.parser')
        tables = soup.find_all('table')
        if tables:
            print(f"Found {len(tables)} tables!")
            # print the first table text briefly
            print(tables[0].text[:200].replace('\n', ' ').strip())
            break
        else:
            print("No tables found, text snippet:", response.text[:200])
