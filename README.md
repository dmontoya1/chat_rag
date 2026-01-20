# ⚡ Chat RAG (Gemini Lite)

Bienvenido a **Chat RAG**, una aplicación de Chat con tus PDFs optimizada para el uso eficiente de la API de Google Gemini (Free Tier friendly).

Esta aplicación permite subir documentos PDF, procesarlos en fragmentos manejables con pausas estratégicas para evitar límites de velocidad (Rate Limits), y realizar consultas sobre el contenido utilizando el modelo **Gemini 2.0 Flash Lite**.

## 🚀 Características

- **PDF RAG**: Carga y procesa archivos PDF.
- **Optimizado para Free Tier**: 
    - Ingesta por lotes con pausas (`time.sleep`) para evitar errores 429.
    - Usa el modelo `text-embedding-004` de Google.
    - Usa `gemini-2.0-flash-lite` para respuestas rápidas y ligeras.
    - Recuperación optimizada (`k=1`) para ahorrar contexto.
- **Interfaz Streamlit**: Diseño limpio y funcional.
- **Manejo de Errores**: Reintentos automáticos y mensajes claros si la API está saturada.

## 📋 Requisitos

Asegúrate de tener Python instalado (se recomienda 3.10+).

1. Clona este repositorio o descarga los archivos.
2. Crea un entorno virtual (opcional pero recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Mac/Linux
   # venv\Scripts\activate  # En Windows
   ```
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuración

Necesitarás una **Google AI Studio API Key**. Puedes obtenerla gratis en [Google AI Studio](https://aistudio.google.com/).

## ▶️ Ejecución

Para iniciar la aplicación, ejecuta el siguiente comando en tu terminal:

```bash
streamlit run src/app.py
```

La aplicación se abrirá en tu navegador (usualmente en `http://localhost:8501`).

1. Introduce tu **Google API Key** en la barra lateral.
2. Sube un archivo PDF.
3. Haz clic en **Procesar Documento**.
4. ¡Empieza a chatear con tu PDF! ⚡

## 📂 Estructura del Proyecto

- `src/app.py`: Interfaz principal de Streamlit.
- `src/rag_core.py`: Lógica de procesamiento de PDF e indexación vectorial (ChromaDB + Gemini Embeddings).
- `requirements.txt`: Lista de dependencias.
