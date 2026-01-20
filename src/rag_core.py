import os
import time  # Necesario para pausar entre peticiones
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

def process_document_to_chroma(uploaded_file, api_key):
    # Configurar API Key de Google
    os.environ["GOOGLE_API_KEY"] = api_key

    # Guardar archivo temporal
    temp_file_path = f"./temp_{uploaded_file.name}"
    with open(temp_file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    try:
        loader = PyPDFLoader(temp_file_path)
        documents = loader.load()

        # Dividir el texto
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
            length_function=len,
        )
        chunks = text_splitter.split_documents(documents)
        print(f"Total de fragmentos a procesar: {len(chunks)}")

        # CAMBIO 1: Usar el modelo más reciente (text-embedding-004)
        embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        
        # CAMBIO 2: Ingesta por lotes (Batching) para evitar el error 429
        # En lugar de Chroma.from_documents(chunks), lo hacemos paso a paso.
        
        # 1. Inicializamos la base de datos vacía
        vectorstore = Chroma(embedding_function=embeddings)
        
        # 2. Definimos el tamaño del lote (Batch size)
        batch_size = 5  # Procesamos 5 fragmentos cada vez
        
        # 3. Iteramos sobre los chunks
        total_batches = (len(chunks) + batch_size - 1) // batch_size
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            
            # Añadimos el lote actual
            vectorstore.add_documents(batch)
            
            print(f"Procesando lote {i//batch_size + 1}/{total_batches}...")
            
            # FRENOS: Esperamos 2 segundos entre lotes para respetar el Free Tier
            time.sleep(2)
            
        return vectorstore

    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)