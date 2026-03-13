from bs4 import BeautifulSoup

try:
    with open('search_page.html', 'r', encoding='utf-8', errors='ignore') as f:
        soup = BeautifulSoup(f, 'html.parser')
        
        # Look for the 'tipo_necesidad' select
        select_tipo = soup.find('select', {'id': 'tipo_necesidad'})
        if select_tipo:
            print("Options for tipo_necesidad:")
            for option in select_tipo.find_all('option'):
                print(f"{option.get('value')}: {option.text.strip()}")
        else:
            # Maybe it's just named or has a different ID
            selects = soup.find_all('select')
            for s in selects:
                print(f"Select ID: {s.get('id')}, Name: {s.get('name')}")
                for o in s.find_all('option'):
                    print(f"  {o.get('value')}: {o.text.strip()}")
except Exception as e:
    print(f"Error: {e}")
