import requests
import urllib3

urllib3.disable_warnings()

url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORetornaRegistros.cpe?lot=1"
headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json"
}

payload = {
    "draw": "2",
    "columns[0][data]": "tipo_necesidad",
    "columns[0][search][value]": "54092",
    "columns[2][data]": "fecha_publicacion",
    "columns[2][search][value]": "2025-",
    "columns[5][data]": "estado",
    "columns[5][search][value]": "384",
    "order[0][column]": "2",
    "order[0][dir]": "desc",
    "start": "0",
    "length": "100"
}

r = requests.post(url, data=payload, headers=headers, verify=False, timeout=30)
data = r.json()
print("iTotalDisplayRecords:", data.get('iTotalDisplayRecords'))
recs = data.get('data', [])
if recs:
    print(f"First item: {recs[0].get('fecha_publicacion')} | {recs[0].get('codigo_contratacion')}")
    print(f"Last item:  {recs[-1].get('fecha_publicacion')} | {recs[-1].get('codigo_contratacion')}")
    print(f"Total returned in block: {len(recs)}")
else:
    print("No data")
