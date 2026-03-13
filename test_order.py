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
    "columns[5][data]": "estado",
    "columns[5][search][value]": "384",
    "order[0][column]": "1",
    "order[0][dir]": "desc",
    "start": "0",
    "length": "100"
}

r = requests.post(url, data=payload, headers=headers, verify=False, timeout=30)
data = r.json().get('data', [])
if data:
    print(f"First item date: {data[0].get('fecha_publicacion')} | {data[0].get('codigo_contratacion')}")
else:
    print("No data")
