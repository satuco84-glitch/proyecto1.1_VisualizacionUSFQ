import requests
import urllib3
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL_DATATABLES = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORetornaRegistros.cpe?lot=1"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json"
}

def get_total_for_year(val_tipo, target_year):
    # En SERCOP NCO, no hay un filtro de "Año" directo en el payload de Datatables que sea confiable 
    # sin buscar por texto, pero el iTotalDisplayRecords normalmente refleja el total del filtro activo.
    # El scraper filtra por año DESPUÉS de recibir los datos. 
    # Por lo tanto, el total "real" a descargar depende de cuántos registros hay en total para ese tipo y estado,
    # y luego el script los descarta si no son del año. 
    # Sin embargo, SERCOP suele ordenar por fecha descendente.
    
    payload = {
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
        "mDataProp_5": "estado",
        "sSearch_5": "476", # Finalizada
        "bRegex_5": "false",
        "bSearchable_5": "true",
        "bSortable_5": "true",
        "sSearch": "",
        "bRegex": "false",
        "iSortCol_0": 2, # Fecha de publicación
        "sSortDir_0": "desc",
        "iSortingCols": 1
    }
    try:
        response = requests.post(URL_DATATABLES, data=payload, headers=HEADERS, verify=False, timeout=20)
        data = response.json()
        return data.get('iTotalDisplayRecords', 0)
    except Exception as e:
        return 0

tipos = [("54089", "Contratación"), ("54092", "Ínfima Cuantía")]
target_year = "2025"

total_global = 0
for val, name in tipos:
    total = get_total_for_year(val, target_year)
    print(f"Total {name}: {total}")
    total_global += int(total) if total else 0

print(f"Total General Estimado: {total_global}")
