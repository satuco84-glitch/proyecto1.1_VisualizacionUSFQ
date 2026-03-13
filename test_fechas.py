import requests
from bs4 import BeautifulSoup
import re

url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/informacionProcesoContratacion2.cpe?idSoliCompra=7Vk7nEnm_dZ9spu4BfQp554fHK1CSglKYSwr--mlpRo"

response = requests.get(url, verify=False)
soup = BeautifulSoup(response.content, 'html.parser')

print("Status Code:", response.status_code)

# Find all tabs
tab_divs = soup.find_all('div')
for div in tab_divs:
    if div.get('id') == 'divFechas':
        print("Found divFechas!")
        tables = div.find_all('table')
        for t in tables:
            rows = t.find_all('tr')
            for r in rows:
                cols = r.find_all(['th', 'td'])
                print([c.text.strip() for c in cols])
        break

# Let's search for "Fechas" text in all links
fechas_links = soup.find_all('a', text=re.compile('Fechas|fechas', re.IGNORECASE))
for link in fechas_links:
    print("Fechas link:", link, link.get('href'))

# Output the whole HTML to inspect if necessary
with open("page.html", "wb") as f:
    f.write(response.content)
