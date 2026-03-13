import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import time
import re
from unidecode import unidecode
from nltk.stem.snowball import SnowballStemmer

# Inicializar el stemmer (extrae la raíz de la palabra)
stemmer = SnowballStemmer('spanish')

# Lista de Stopwords en Español para ignorar preposiciones y conectores
STOPWORDS_ES = set([
    'de', 'la', 'que', 'el', 'en', 'y', 'a', 'los', 'del', 'se', 'las', 'por', 'un', 'para', 'con', 'no',
    'una', 'su', 'al', 'lo', 'como', 'mas', 'pero', 'sus', 'le', 'ya', 'o', 'este', 'si', 'porque', 'esta',
    'entre', 'cuando', 'muy', 'sin', 'sobre', 'tambien', 'me', 'hasta', 'hay', 'donde', 'quien', 'desde',
    'todo', 'nos', 'durante', 'todos', 'uno', 'les', 'ni', 'contra', 'otros', 'ese', 'eso', 'ante', 'ellos',
    'e', 'esto', 'mi', 'antes', 'algunos', 'que', 'unos', 'yo', 'otro', 'otras', 'otra', 'el', 'tanto', 'esa',
    'estos', 'mucho', 'quienes', 'nada', 'muchos', 'cual', 'poco', 'ella', 'estar', 'estas', 'algunas', 'algo',
    'nosotros', 'mi', 'mis', 'tu', 'te', 'ti', 'tu', 'tus', 'ellas', 'nosotras', 'vosotros', 'vosotras', 'os',
    'mio', 'mia', 'mios', 'mias', 'tuyo', 'tuya', 'tuyos', 'tuyas', 'suyo', 'suya', 'suyos', 'suyas', 'nuestro',
    'nuestra', 'nuestros', 'nuestras', 'vuestro', 'vuestra', 'vuestros', 'vuestras', 'esos', 'esas', 'estoy',
    'estas', 'esta', 'estamos', 'estais', 'estan', 'este', 'estes', 'estemos', 'esteis', 'esten', 'estare',
    'estaras', 'estara', 'estaremos', 'estareis', 'estaran', 'estaria', 'estarias', 'estariamos', 'estariais',
    'estarian', 'estaba', 'estabas', 'estabamos', 'estabais', 'estaban', 'estuve', 'estuviste', 'estuvo',
    'estuvimos', 'estuvisteis', 'estuvieron', 'estuviera', 'estuvieras', 'estuvieramos', 'estuvierais',
    'estuvieran', 'estuviese', 'estuvieses', 'estuviesemos', 'estuvieseis', 'estuviesen', 'estando', 'estado',
    'estada', 'estados', 'estadas', 'estad', 'he', 'has', 'ha', 'hemos', 'habeis', 'han', 'haya', 'hayas',
    'hayamos', 'hayais', 'hayan', 'habre', 'habras', 'habra', 'habremos', 'habreis', 'habran', 'habria',
    'habrias', 'habriamos', 'habriais', 'habrian', 'habia', 'habias', 'habiamos', 'habiais', 'habian', 'hube',
    'hubiste', 'hubo', 'hubimos', 'hubisteis', 'hubieron', 'hubiera', 'hubieras', 'hubieramos', 'hubierais',
    'hubieran', 'hubiese', 'hubieses', 'hubiesemos', 'hubieseis', 'hubiesen', 'habiendo', 'habido', 'habida',
    'habidos', 'habidas', 'soy', 'eres', 'es', 'somos', 'sois', 'son', 'sea', 'seas', 'seamos', 'seais', 'sean',
    'sere', 'seras', 'sera', 'seremos', 'sereis', 'seran', 'seria', 'serias', 'seriamos', 'seriais', 'serian',
    'era', 'eras', 'eramos', 'erais', 'eran', 'fui', 'fuiste', 'fue', 'fuimos', 'fuisteis', 'fueron', 'fuera',
    'fueras', 'fueramos', 'fuerais', 'fueran', 'fuese', 'fueses', 'fuesemos', 'fueseis', 'fuesen', 'siendo',
    'sido', 'tengo', 'tienes', 'tiene', 'tenemos', 'teneis', 'tienen', 'tenga', 'tengas', 'tengamos', 'tengais',
    'tengan', 'tendre', 'tendras', 'tendra', 'tendremos', 'tendreis', 'tendran', 'tendria', 'tendrias',
    'tendriamos', 'tendriais', 'tendrian', 'tenia', 'tenias', 'teniamos', 'teniais', 'tenian', 'tuve', 'tuviste',
    'tuvo', 'tuvimos', 'tuvisteis', 'tuvieron', 'tuviera', 'tuvieras', 'tuvieramos', 'tuvierais', 'tuvieran',
    'tuviese', 'tuvieses', 'tuviesemos', 'tuvieseis', 'tuviesen', 'teniendo', 'tenido', 'tenida', 'tenidos',
    'tenidas', 'tened'
])

# Familias Semánticas para Castigar/Premiar Emparejamientos
CONTEXTUAL_KEYWORDS = {
    'medicina_salud': ['hospital', 'medicina', 'medicamento', 'farmaco', 'salud', 'clinica', 'quirurgico', 'medico', 'pacientes', 'laboratorio', 'insumos medicos'],
    'tecnologia_it': ['computador', 'servidor', 'software', 'licencia', 'hardware', 'informatica', 'tecnologia', 'redes', 'internet', 'antivirus', 'fibra'],
    'vehicular': ['vehiculo', 'automotor', 'mantenimiento vehicular', 'repuestos', 'llantas', 'aceite', 'mecanico', 'camioneta', 'auto'],
    'construccion': ['ferreteria', 'construccion', 'cemento', 'pintura', 'hormigon', 'arena', 'ladrillo', 'tuberia', 'herramientas', 'obra'],
    'alimentos': ['alimento', 'comida', 'raciones', 'catering', 'viveres', 'desayuno', 'almuerzo'],
    'limpieza': ['limpieza', 'aseo', 'detergente', 'desinfectante', 'escoba'],
    'seguridad': ['vigilancia', 'guardia', 'seguridad', 'armas', 'municion'],
    'oficina': ['papeleria', 'oficina', 'impresora', 'tinta', 'toner', 'hojas', 'esferos', 'escritorio']
}

def clean_text(text):
    if not isinstance(text, str):
        return ""
    # Convertir a minúsculas
    text = text.lower()
    # Eliminar acentos
    text = unidecode(text)
    # Eliminar signos de puntuación, mantener solo letras y números
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Remover múltiples espacios
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remover stopwords
    words = text.split()
    words = [w for w in words if w not in STOPWORDS_ES]
    
    # Reducir a nivel raíz (Stemming) para que 'computadoras' y 'computador' sean iguales
    words = [stemmer.stem(w) for w in words]
    
    return " ".join(words)

def compute_context_modifier(text1, text2):
    """
    Penaliza o premia la similitud si pertenecen a áreas fundamentalmente distintas
    Se busca si alguna familia de palabras coinciden o difieren drásticamente.
    """
    multiplier = 1.0
    
    # Evaluar contexto para cada familia
    for category, keywords in CONTEXTUAL_KEYWORDS.items():
        # Cuenta cuantas palabras clave hay en text1
        hits1 = sum(1 for kw in keywords if kw in text1)
        # Cuenta cuantas palabras clave hay en text2
        hits2 = sum(1 for kw in keywords if kw in text2)
        
        # Si ambos hablan de esa area (contexto coincidente), premia
        if hits1 > 0 and hits2 > 0:
            multiplier += 0.20 # Bonus de contexto
        # Si uno habla mucho de esa area (es claramente de esa area) y el otro ABSOLUTAMENTE NADA, castiga
        elif (hits1 > 0 and hits2 == 0) or (hits1 == 0 and hits2 > 0):
            multiplier -= 0.15 # Castigo severo
            
    # Límite para que no caiga a un nÃºmero ilógico ni suba exorbitante
    return max(0.2, min(multiplier, 1.3))

def main():
    print("Cargando bases de datos...")
    start_time = time.time()
    
    try:
        pt_df = pd.read_csv('procesos_todos_sercop_2025.csv')
        nco_df = pd.read_csv('necesidades_contratacion_2025.csv')
    except Exception as e:
        print(f"Error al cargar los archivos CSV: {e}")
        return

    print(f"Procesos Todos cargados: {len(pt_df)} filas.")
    print(f"Necesidades de Contratacion cargados: {len(nco_df)} filas.")

    # Fill NaNs
    pt_df['Entidad'] = pt_df['Entidad'].fillna('')
    pt_df['Objeto'] = pt_df['Objeto'].fillna('')
    nco_df['Entidad Contratante'] = nco_df['Entidad Contratante'].fillna('')
    nco_df['Descripcion'] = nco_df['Descripcion'].fillna('')

    print("Limpiando y Normalizando Textos (N-Grams, Stopwords, Acentos)...")
    
    # Textos Limpios para Entidades
    pt_entidad_clean = pt_df['Entidad'].apply(clean_text)
    nco_entidad_clean = nco_df['Entidad Contratante'].apply(clean_text)
    
    # Textos Limpios para Descripciones
    pt_objeto_clean = pt_df['Objeto'].apply(clean_text)
    nco_desc_clean = nco_df['Descripcion'].apply(clean_text)

    # VECTORIZADORES SEPARADOS
    print("Calculando Matrices TF-IDF (40% Entidad - 60% Objeto)...")
    
    # El ngram_range=(1,2) permite atrapar pares analíticos (ej: vehiculo mantenimiento)
    vec_entidad = TfidfVectorizer(max_df=0.8, min_df=2, ngram_range=(1, 2))
    vec_objeto = TfidfVectorizer(max_df=0.8, min_df=2, ngram_range=(1, 2))
    
    # Entrenar Vectorizadores Individuales
    vec_entidad.fit(nco_entidad_clean)
    vec_objeto.fit(nco_desc_clean)
    
    # Transformar NCO
    tfidf_nco_entidad = vec_entidad.transform(nco_entidad_clean)
    tfidf_nco_objeto = vec_objeto.transform(nco_desc_clean)
    
    # Transformar PT
    tfidf_pt_entidad = vec_entidad.transform(pt_entidad_clean)
    tfidf_pt_objeto = vec_objeto.transform(pt_objeto_clean)

    # Variables
    best_indices = []
    best_scores = []
    
    batch_size = 500
    total_batches = (tfidf_pt_entidad.shape[0] // batch_size) + 1
    
    print(f"Mejorando Similitudes con Contexto en {total_batches} lotes...")
    
    # LISTA RAPIDA DE NOMBRES/DESC NORMALIZADOS PARA BUSQUEDA DE PALABRAS CLAVE AL VUELO
    pt_obj_list = pt_objeto_clean.tolist()
    nco_obj_list = nco_desc_clean.tolist()
    
    for i in range(0, tfidf_pt_entidad.shape[0], batch_size):
        end = min(i + batch_size, tfidf_pt_entidad.shape[0])
        
        batch_pt_entidad = tfidf_pt_entidad[i:end]
        batch_pt_objeto = tfidf_pt_objeto[i:end]
        
        # Calcular dos similitudes independientes
        sim_entidad = cosine_similarity(batch_pt_entidad, tfidf_nco_entidad)
        sim_objeto = cosine_similarity(batch_pt_objeto, tfidf_nco_objeto)
        
        # OBLIGATORIO: Forzar que sea la misma entidad (tomando en cuenta ortografia y mayusculas)
        # Anulamos la similitud del objeto entre filas que no coincidan en entidad al menos un 80%
        sim_objeto[sim_entidad < 0.80] = -1.0
        
        # Conseguir el top 1 basado EXCLUSIVAMENTE en la coincidencia del objeto a contratar
        for j in range(sim_objeto.shape[0]):
            max_idx = np.argmax(sim_objeto[j])
            max_sim = sim_objeto[j, max_idx]
            
            # Si ninguna entidad NCO superó la validación del 80% de similitud para este proceso
            if max_sim < 0:
                best_indices.append(0) # Índice irrelevante, el score se anula
                best_scores.append(0.0)
                continue
            
            # Aplicar la regla de contexto categorico para castigar o curar cruzamientos ilogicos (Ferreteria vs Medicina)
            # Analizamos text1 (PT objecto) con text2 (NCO objeto maximo)
            texto_pt = pt_obj_list[i + j]
            texto_nco = nco_obj_list[max_idx]
            
            modifier = compute_context_modifier(texto_pt, texto_nco)
            
            final_score = max_sim * modifier
            # Limitar a que no pase del 100% de la similitud normal máxima lograda matematica real 
            final_score = min(final_score, 1.0)
            
            best_indices.append(max_idx)
            best_scores.append(final_score)
        
        current_batch = (i // batch_size) + 1
        if current_batch % 10 == 0 or current_batch == total_batches:
            print(f"Procesado lote avanzado {current_batch}/{total_batches}...")

    print("Generando archivo de resultados refinados...")
    
    matched_nco = nco_df.iloc[best_indices].reset_index(drop=True)
    
    # Evaluar umbral de confianza (60%)
    porcentajes_formateados = [round(score * 100, 2) for score in best_scores]
    estado_coincidencia = ["Match Confiable" if score >= 60 else "Sin coincidencia real en NCO" for score in porcentajes_formateados]

    result_df = pd.DataFrame({
        'Codigo_Proceso': pt_df['Codigo'],
        'Entidad_Procesos_Todos': pt_df['Entidad'],
        'Objeto_Procesos_Todos': pt_df['Objeto'],
        'Estado_Procesos_Todos': pt_df['Estado'],
        'Codigo_NCO': matched_nco['Codigo de Necesidad'],
        'Entidad_Necesidades': matched_nco['Entidad Contratante'],
        'Descripcion_Necesidad': matched_nco['Descripcion'],
        'Estado_Necesidad': matched_nco['Estado'],
        'Estado_Coincidencia': estado_coincidencia,
        'Porcentaje_Similaridad': porcentajes_formateados,
        'Index_En_NCO': best_indices,
        'Ciudad': pt_df['Ciudad'],
        'Provincia': pt_df['Provincia'],
        'URL_Procesos_Todos': pt_df['URL'],
        'URL_Necesidades_Contratacion': matched_nco['Link de Proceso'].astype(str).str.replace('/NCORegistroDetalle', '/NCO/NCORegistroDetalle', regex=False)
    })

    output_filename = 'resultados_similitud.csv'
    result_df.to_csv(output_filename, index=False, columns=[
        'Codigo_Proceso', 'Entidad_Procesos_Todos', 'Objeto_Procesos_Todos', 'Estado_Procesos_Todos',
        'Codigo_NCO', 'Entidad_Necesidades', 'Descripcion_Necesidad', 'Estado_Necesidad', 
        'Estado_Coincidencia', 'Porcentaje_Similaridad', 
        'Index_En_NCO', 'Ciudad', 'Provincia', 'URL_Procesos_Todos', 'URL_Necesidades_Contratacion'
    ])

    elapsed_time = time.time() - start_time
    print(f"¡Proceso completado exitosamente con Inteligencia Contextual Avanzada! ({round(elapsed_time, 2)} segundos)")
    print(f"Los resultados se han guardado en: {output_filename}")

if __name__ == '__main__':
    main()
