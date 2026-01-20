import time # Importante para la espera
import streamlit as st
from langchain.chains import RetrievalQA
from langchain_google_genai import ChatGoogleGenerativeAI
from rag_core import process_document_to_chroma

st.set_page_config(page_title="Chat RAG (Gemini Lite)", page_icon="⚡")
st.title("⚡ Chat con PDF (Optimized)")

with st.sidebar:
    st.header("Configuración")
    api_key = st.text_input("Google AI Studio Key", type="password")
    st.info("Modelo: gemini-2.0-flash-lite (Optimizado para cuota)")
    
    st.divider()
    uploaded_file = st.file_uploader("Carga un PDF", type=["pdf"])
    process_button = st.button("Procesar Documento")

if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Procesamiento del Documento ---
if process_button and uploaded_file and api_key:
    with st.spinner("Procesando (con frenos para no saturar la API)..."):
        try:
            st.session_state.vectorstore = process_document_to_chroma(uploaded_file, api_key)
            st.success("¡Listo! Documento indexado.")
        except Exception as e:
            st.error(f"Error: {e}")

st.divider()

# --- Historial de Chat ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Lógica de Pregunta y Respuesta ---
if prompt := st.chat_input("Escribe tu pregunta..."):
    if not api_key:
        st.warning("Falta la API Key.")
        st.stop()
    if not st.session_state.vectorstore:
        st.warning("Sube un PDF primero.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("⏳ *Consultando a Gemini Lite...*")
        
        # CAMBIO 1: Usamos el modelo más ligero de tu lista anterior
        # Este modelo suele tener mejor tolerancia en cuentas gratuitas
        llm = ChatGoogleGenerativeAI(
            google_api_key=api_key,
            model="models/gemini-2.0-flash-lite-preview-02-05", 
            temperature=0,
            max_retries=0 
        )
        
        # CAMBIO 2: k=1. Modo "Ahorro Extremo".
        # Solo enviamos el trozo de texto más importante para ahorrar cuota.
        retriever = st.session_state.vectorstore.as_retriever(search_kwargs={"k": 1})

        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever
        )
        
        # Lógica de Reintento Manual
        response_text = ""
        max_retries = 2 # Solo 2 intentos para no bloquearnos
        
        for attempt in range(max_retries):
            try:
                response = qa_chain.invoke(prompt)
                response_text = response['result']
                break 
            
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "ResourceExhausted" in error_str:
                    wait_time = 5 # Espera corta
                    message_placeholder.warning(f"⚠️ API ocupada. Reintentando en {wait_time}s...")
                    time.sleep(wait_time)
                elif "404" in error_str:
                     # Si este modelo también falla, fallback de emergencia
                     message_placeholder.error("El modelo Lite no responde. Intenta crear una API Key nueva.")
                     response_text = "Error de modelo."
                     break
                else:
                    response_text = f"❌ Error: {e}"
                    break
        
        if not response_text:
            response_text = "❌ No pudimos conectar. Es posible que tu API Key haya agotado su cuota diaria global. Prueba mañana o crea una cuenta nueva de Google."

        message_placeholder.markdown(response_text)
        st.session_state.messages.append({"role": "assistant", "content": response_text})