import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL_DATATABLES = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/NCO/NCORetornaRegistros.cpe?lot=1"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json"
}

def check_id(val_tipo):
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
        "sSearch": "",
        "bRegex": "false",
        "iSortCol_0": 2,
        "sSortDir_0": "desc",
        "iSortingCols": 1
    }
    try:
        response = requests.post(URL_DATATABLES, data=payload, headers=HEADERS, verify=False, timeout=20)
        data = response.json()
        total = data.get('iTotalDisplayRecords', 0)
        # In Datatables v1.9, records are in aaData
        records = data.get('aaData', [])
        if records:
            tipo_name = records[0].get('tipo_necesidad', 'Unknown')
            print(f"ID {val_tipo}: {total} records. Example: {tipo_name}")
            return True
        else:
            print(f"ID {val_tipo}: 0 records.")
            return False
    except Exception as e:
        print(f"Error checking ID {val_tipo}: {e}")
        return False

# Check common IDs
for i in range(54088, 54095):
    check_id(str(i))
