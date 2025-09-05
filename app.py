import streamlit as st
import requests
import json

# --- Configuración de la Página y Título ---
st.set_page_config(page_title="Estudio Creativo con IA", layout="wide")
st.title("🎨 Estudio Creativo con IA")
st.markdown("Genera imágenes y edita contenido con el poder de Amazon Bedrock.")

# --- URLs de tu API Gateway (¡IMPORTANTE!) ---
# Estas URLs las cargaremos desde los "Secrets" de Streamlit para mayor seguridad.
IMAGE_API_URL = st.secrets.get("IMAGE_API_URL", "URL_IMAGEN_NO_CONFIGURADA")
TEXT_API_URL = st.secrets.get("TEXT_API_URL", "URL_TEXTO_NO_CONFIGURADA")

# --- Inicializar el estado de la sesión para la galería ---
if 'gallery_images' not in st.session_state:
    st.session_state.gallery_images = []

# --- Creación de la Interfaz con Columnas ---
col1, col2 = st.columns(2)

# --- Columna 1: Generador de Imágenes ---
with col1:
    st.header("1. Generador de Imágenes")
    
    with st.form("image_form"):
        prompt_text = st.text_area("Describe la imagen que quieres crear:", height=100, placeholder="Ej: Un astronauta montando a caballo en Marte, estilo fotorrealista.")
        
        style_preset = st.selectbox(
            "Selecciona un estilo:",
            ("photographic", "anime", "digital-art", "cinematic", "comic-book", "fantasy-art")
        )
        
        submitted = st.form_submit_button("Generar Imagen")

    if submitted and prompt_text:
        if IMAGE_API_URL == "URL_IMAGEN_NO_CONFIGURADA":
            st.error("La URL de la API de imágenes no está configurada en los Secrets.")
        else:
            payload = {
                "prompt": prompt_text,
                "style": style_preset
            }
            
            with st.spinner("Generando imagen... Esto puede tardar un momento."):
                try:
                    response = requests.post(IMAGE_API_URL, data=json.dumps(payload))
                    if response.status_code == 200:
                        image_url = response.json().get("imageUrl")
                        st.image(image_url, caption="Resultado de la generación", use_column_width=True)
                        # Añadir a la galería
                        st.session_state.gallery_images.append(image_url)
                    else:
                        st.error(f"Error en la API: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"Ocurrió un error al contactar la API: {e}")

    # Mostrar la galería
    if st.session_state.gallery_images:
        st.subheader("Galería de Sesión")
        st.image(st.session_state.gallery_images, width=100)


# --- Columna 2: Editor de Contenido Asistido ---
with col2:
    st.header("2. Editor de Contenido Asistido")
    
    text_input = st.text_area("Pega tu texto aquí:", height=200, placeholder="Escribe o pega el contenido que quieres mejorar...")
    
    action_buttons_cols = st.columns(4)
    actions = {
        "Resumir": "summarize",
        "Corregir": "correct",
        "Expandir": "expand",
        "Variar": "variations"
    }
    
    chosen_action = None
    with action_buttons_cols[0]:
        if st.button("Resumir"): chosen_action = "summarize"
    with action_buttons_cols[1]:
        if st.button("Corregir"): chosen_action = "correct"
    with action_buttons_cols[2]:
        if st.button("Expandir"): chosen_action = "expand"
    with action_buttons_cols[3]:
        if st.button("Variar"): chosen_action = "variations"
        
    if chosen_action and text_input:
        if TEXT_API_URL == "URL_TEXTO_NO_CONFIGURADA":
            st.error("La URL de la API de texto no está configurada en los Secrets.")
        else:
            payload = {
                "text": text_input,
                "action": chosen_action
            }
            with st.spinner("Procesando texto..."):
                try:
                    response = requests.post(TEXT_API_URL, data=json.dumps(payload))
                    if response.status_code == 200:
                        edited_text = response.json().get("editedText")
                        st.text_area("Texto Mejorado:", value=edited_text.strip(), height=200, disabled=True)
                    else:
                        st.error(f"Error en la API: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"Ocurrió un error al contactar la API: {e}")