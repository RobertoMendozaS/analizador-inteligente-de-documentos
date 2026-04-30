import os
import io
import json
import logging
import pandas as pd
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError
from pypdf import PdfReader
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Configuración de Logging y Entorno
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    logger.error("No se encontró la API Key de Google Gemini en el archivo .env")
genai.configure(api_key=api_key)

# 2. Definición del Esquema de Datos (Robustez)
class DocumentoExtraido(BaseModel):
    """Esquema estricto para validar la respuesta de la IA"""
    fecha: str = Field(..., description="Fecha del documento en formato DD/MM/AAAA")
    monto: float = Field(..., description="Monto total detectado (solo números)")
    emisor: str = Field(..., description="Nombre de la empresa o persona que emite")

app = FastAPI(title="Analizador de Documentos Pro")

# Configuración de CORS y Archivos Estáticos
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# 3. Funciones de Apoyo
def extract_text_from_pdf(file: UploadFile) -> str:
    try:
        reader = PdfReader(file.file)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        
        if not text.strip():
            raise ValueError("El PDF parece estar vacío o contiene solo imágenes.")
        return text
    except Exception as e:
        logger.error(f"Error al leer el PDF: {str(e)}")
        raise ValueError(f"No se pudo extraer texto del PDF: {str(e)}")

def ask_gemini_structured(text: str) -> DocumentoExtraido:
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Analiza el siguiente texto extraído de un documento y extrae la información requerida.
    Devuelve estrictamente un objeto JSON con los campos: fecha, monto y emisor.
    
    Texto:
    {text[:8000]}
    """
    
    try:
        # Generación de contenido con instrucción de formato JSON
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Validación de la respuesta con Pydantic
        datos_json = json.loads(response.text)
        return DocumentoExtraido(**datos_json)
    
    except ValidationError as ve:
        logger.error(f"La IA devolvió datos con formato incorrecto: {ve.json()}")
        raise HTTPException(status_code=502, detail="Error en la validación de datos de la IA")
    except Exception as e:
        logger.error(f"Error en la comunicación con Gemini: {str(e)}")
        raise HTTPException(status_code=503, detail="Servicio de IA no disponible")

# 4. Endpoint Principal
@app.post("/analizar-pdf")
async def analizar_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="El archivo debe ser un formato PDF válido.")

    logger.info(f"Iniciando procesamiento de: {file.filename}")

    try:
        # Paso 1: Extracción
        texto = extract_text_from_pdf(file)
        
        # Paso 2: Procesamiento con IA Validada
        datos = ask_gemini_structured(texto)
        
        # Paso 3: Generación de CSV
        df = pd.DataFrame([datos.model_dump()])
        stream = io.StringIO()
        df.to_csv(stream, index=False)
        
        logger.info(f"Procesamiento exitoso para: {file.filename}")

        # Paso 4: Respuesta de descarga
        response = StreamingResponse(
            iter([stream.getvalue()]), 
            media_type="text/csv"
        )
        response.headers["Content-Disposition"] = f"attachment; filename=analisis_{file.filename}.csv"
        return response

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Error inesperado: {str(e)}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")