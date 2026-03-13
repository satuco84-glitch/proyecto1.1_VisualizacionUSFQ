import requests
from bs4 import BeautifulSoup
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# We will use one of the URLs from the CSV
url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORegistroDetalle.cpe?&id=yXU4nZQiEz0ebou4uAqlji8NzrIPweHE5ueEtSuoz1Q,&op=0"

print(f"Fetching {url}")
response = requests.get(url, verify=False)
if response.status_code == 200:
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Try to find dates
    # For NCO, it's typically in some table or div
    tables = soup.find_all('table')
    for t in tables:
        rows = t.find_all('tr')
        for r in rows:
            cols = r.find_all(['th', 'td'])
            text_cleaned = [c.text.strip().replace('\n', ' ').replace('\t', '') for c in cols]
            
            # Print any row that might have date info
            joined_text = " ".join(text_cleaned).lower()
            if 'fecha' in joined_text or 'publicación' in joined_text or 'proforma' in joined_text:
                print(text_cleaned)
    
    # Save the whole HTML to inspect if needed
    with open('test_nco_page.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    print("Saved HTML to test_nco_page.html")
else:
    print(f"Failed with status: {response.status_code}")
