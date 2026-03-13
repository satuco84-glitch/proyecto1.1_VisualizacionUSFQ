import re

with open('index.qmd', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = (
    r'import pandas as pd\n'
    r'import altair as alt\n\n'
    r'alt\.renderers\.enable\("html"\)\n'
    r'alt\.data_transformers\.disable_max_rows\(\)\n\n'
    r'# =========================\n'
    r'# 1\. Cargar datos\n'
    r'# =========================\n'
    r'res = pd\.read_csv\("resultados_similitud\.csv"\)\n'
)

# Replace the pattern with an empty string
new_text = re.sub(pattern, '', text)

with open('index.qmd', 'w', encoding='utf-8') as f:
    f.write(new_text)

print('Redundant imports removed.')
