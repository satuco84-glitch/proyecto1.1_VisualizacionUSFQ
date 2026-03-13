import requests

url = "https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/js/tab/ajaxTab.js"
response = requests.get(url, verify=False)

with open("ajaxTab.js", "w", encoding="utf-8") as f:
    f.write(response.text)
print("Saved ajaxTab.js, first 20 lines:")
print("\n".join(response.text.splitlines()[:20]))
