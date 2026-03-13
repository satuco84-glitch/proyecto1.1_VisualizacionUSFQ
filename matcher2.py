import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import numpy as np
import time
import re
import torch
from unidecode import unidecode
from nltk.stem.snowball import SnowballStemmer
from tqdm import tqdm

# Inicializar el stemmer para las Entidades
stemmer = SnowballStemmer('spanish')

STOPWORDS_ES = set([
    'de', 'la', 'que', 'el', 'en', 'y', 'a', 'los', 'del', 'se', 'las', 'por', 'un', 'para', 'con', 'no',
    'una', 'su', 'al', 'lo', 'como', 'mas', 'pero', 'sus', 'le', 'ya', 'o', 'este', 'si', 'porque', 'esta'
])

def clean_entity_text(text):
    """Limpieza estricta puramente léxica para la Entidad Contratante"""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = unidecode(text)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    words = text.split()
    words = [w for w in words if w not in STOPWORDS_ES]
    words = [stemmer.stem(w) for w in words]
    return " ".join(words)

def clean_semantic_text(text):
    """Limpieza suave para el Objeto: Mantiene semántica real para el LLM"""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def main():
    print("--- INICIANDO MATCHING SEMÁNTICO (LLM V1) ---")
    start_time = time.time()
    
    try:
        pt_df = pd.read_csv('procesos_todos_sercop_2025.csv')
        nco_df = pd.read_csv('necesidades_contratacion_2025.csv')
    except Exception as e:
        print(f"Error al cargar los archivos CSV: {e}")
        return

    print(f"Procesos Todos: {len(pt_df)} filas.")
    print(f"Necesidades de Contratación: {len(nco_df)} filas.")

    pt_df['Entidad'] = pt_df['Entidad'].fillna('')
    pt_df['Objeto'] = pt_df['Objeto'].fillna('')
    nco_df['Entidad Contratante'] = nco_df['Entidad Contratante'].fillna('')
    nco_df['Descripcion'] = nco_df['Descripcion'].fillna('')

    print("1. Limpiando Textos (TF-IDF Lexical para Entidades)")
    pt_entidad_clean = pt_df['Entidad'].apply(clean_entity_text)
    nco_entidad_clean = nco_df['Entidad Contratante'].apply(clean_entity_text)
    
    print("2. Limpiando Textos (Para LLM Semántico de Objetos)")
    pt_objeto_clean = pt_df['Objeto'].apply(clean_semantic_text)
    nco_desc_clean = nco_df['Descripcion'].apply(clean_semantic_text)

    # ---------------------------------------------------------
    # FASE 1: FILTRO LÉXICO ESTRICTO DE ENTIDAD
    # Seguimos usando TF-IDF porque la Entidad DEBE escribirse igual
    # ---------------------------------------------------------
    print("3. Entrenando y calculando similitud léxica de Entidades...")
    vec_entidad = TfidfVectorizer(max_df=0.8, min_df=2, ngram_range=(1, 2))
    vec_entidad.fit(nco_entidad_clean)
    
    tfidf_nco_entidad = vec_entidad.transform(nco_entidad_clean)
    tfidf_pt_entidad = vec_entidad.transform(pt_entidad_clean)

    # ---------------------------------------------------------
    # FASE 2: SIMILITUD SEMÁNTICA CON MODELO DE LENGUAJE 
    # Usaremos sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)
    # ---------------------------------------------------------
    print("4. Cargando Modelo de Lenguaje Multilingüe (LLM)... Esto puede demorar la primera vez.")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Detectado entorno de ejecución: {device.upper()}")
    
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2', device=device)
    
    print("5. Calculando Embeddings Vectoriales para NCO (Masivo)...")
    # Convertir NCO a embeddings (Vectores mágicos)
    nco_embeddings = model.encode(nco_desc_clean.tolist(), show_progress_bar=True, batch_size=256, convert_to_tensor=True)
    
    best_indices = []
    best_scores = []
    
    batch_size = 64 # Lote pequeño para CPU/RAM
    total_batches = (len(pt_objeto_clean) // batch_size) + 1
    
    print(f"6. Iniciando Cruce Semántico en {total_batches} lotes...")
    
    # Lista de pt texts para el encoder
    pt_texts = pt_objeto_clean.tolist()
    
    for i in tqdm(range(0, tfidf_pt_entidad.shape[0], batch_size), desc="Analizando Lotes", unit="lote"):
        end = min(i + batch_size, tfidf_pt_entidad.shape[0])
        
        # 1. Traer la matriz lexical de entidad para este lote
        batch_pt_entidad = tfidf_pt_entidad[i:end]
        sim_entidad = cosine_similarity(batch_pt_entidad, tfidf_nco_entidad)
        
        # 2. Calcular los Embeddings semánticos OSDC para este lote 
        batch_pt_texts = pt_texts[i:end]
        batch_pt_embeddings = model.encode(batch_pt_texts, convert_to_tensor=True, show_progress_bar=False)
        
        # 3. Calcular similitud coseno fila por fila para ahorrar RAM (En lugar de matriz cruzada gigante)
        # Bucle interno sobre cada elemento del batch para comparar solo 1 vs 132000 a la vez
        for j in range(batch_pt_embeddings.shape[0]):
            
            # Si la entidad ya falló (el TFIDF previo dio < 80%), ni siquiera calcular semántica
            if sim_entidad[j].max() < 0.80:
                 best_indices.append(0)
                 best_scores.append(0.0)
                 continue
                 
            pt_tensor = batch_pt_embeddings[j].unsqueeze(0) # (1, D)
            
            # Calcular similitud coseno entre este único PT y todos los NCOs (132k)
            sims = torch.nn.functional.cosine_similarity(pt_tensor, nco_embeddings, dim=1) # (NCO_size,)
            sims_cpu = sims.cpu().numpy()
            
            # Combinar con el filtro de entidad
            sims_cpu[sim_entidad[j] < 0.80] = -1.0
            
            max_idx = np.argmax(sims_cpu)
            max_sim = sims_cpu[max_idx]
            
            if max_sim < 0:
                best_indices.append(0)
                best_scores.append(0.0)
            else:
                best_indices.append(max_idx)
                final_score = float(np.clip(max_sim, 0.0, 1.0))
                best_scores.append(final_score)
        
        # Eliminar el print manual ya que tqdm maneja la barra de progreso
        pass

    print("\n7. Generando archivo de resultados semánticos...")
    
    matched_nco = nco_df.iloc[best_indices].reset_index(drop=True)
    
    porcentajes_formateados = [round(score * 100, 2) for score in best_scores]
    # En LLMs, elevamos el rigor al 75% sugerido tras análisis forense de falsos positivos en zona límite
    estado_coincidencia = ["Match Confiable" if score >= 75.0 else "Sin coincidencia real en NCO" for score in porcentajes_formateados]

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

    output_filename = 'resultados_similitud_llm.csv'
    result_df.to_csv(output_filename, index=False, columns=[
        'Codigo_Proceso', 'Entidad_Procesos_Todos', 'Objeto_Procesos_Todos', 'Estado_Procesos_Todos',
        'Codigo_NCO', 'Entidad_Necesidades', 'Descripcion_Necesidad', 'Estado_Necesidad', 
        'Estado_Coincidencia', 'Porcentaje_Similaridad', 
        'Index_En_NCO', 'Ciudad', 'Provincia', 'URL_Procesos_Todos', 'URL_Necesidades_Contratacion'
    ])

    elapsed_time = time.time() - start_time
    print(f"¡Proceso completado exitosamente con Embeddings de LLM! ({round(elapsed_time, 2)} segundos)")
    print(f"Los resultados se han guardado en: {output_filename}")

if __name__ == '__main__':
    main()
