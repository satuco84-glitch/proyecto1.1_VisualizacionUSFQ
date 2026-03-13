import urllib.request
import re

url = 'https://www.compraspublicas.gob.ec/ProcesoContratacion/compras/PC/buscarProceso.cpe?sg=1'
html = urllib.request.urlopen(url).read().decode('utf-8')

js_files = []
for m in re.findall(r'src=\"([^\"]+\.js[^\"]*)\"', html):
    if 'compraspublicas' in m or m.startswith('/'):
        js_files.append('https://www.compraspublicas.gob.ec' + m if m.startswith('/') else m)

for i, js_url in enumerate(js_files):
    try:
        content = urllib.request.urlopen(js_url).read().decode('utf-8')
        if 'cmbEstado' in content or 'Finalizada' in content or 'Adjudicada' in content:
            print(f"--- FOUND IN {js_url} ---")
            print(content[:500])  # Just print a bit to see
            matches = re.findall(r'(\[.*?\])', content)
            for m in matches:
                if 'Adjudicada' in m or 'Finalizada' in m:
                    print("ARRAY MATCH:", m)
    except Exception as e:
        print(f"Error reading {js_url}: {e}")
