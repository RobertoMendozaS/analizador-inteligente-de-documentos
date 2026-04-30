# 📑 Analizador Inteligente de Documentos (FastAPI + Google Gemini)

Este proyecto es una solución de nivel empresarial diseñada para automatizar la extracción de datos críticos desde documentos PDF (como facturas, recibos o contratos) utilizando Inteligencia Artificial Generativa.

## 🎯 El Problema (Valor de Negocio)
Muchas empresas pierden cientos de horas hombre al mes realizando la captura manual de datos desde archivos PDF a sus sistemas contables o ERPs. Este proceso no solo es lento, sino propenso a errores humanos que pueden costar dinero.

## 🚀 La Solución
He desarrollado una herramienta que combina la velocidad de **FastAPI** con la potencia de **Google Gemini AI** para:
1. **Digitalizar:** Extraer texto de archivos PDF de forma eficiente.
2. **Estructurar:** Usar IA para identificar y validar campos clave (Fecha, Monto, Emisor).
3. **Exportar:** Entregar un archivo CSV listo para ser importado en cualquier software de análisis de datos o contabilidad.

## 🛠 Stack Tecnológico
- **Lenguaje:** Python 3.11+
- **Framework:** FastAPI (Backend de alto rendimiento)
- **IA:** Google Generative AI (Gemini 1.5 Flash)
- **Validación:** Pydantic (Garantiza la integridad de los datos extraídos)
- **Contenerización:** Docker & Docker Compose (Despliegue consistente)
- **Frontend:** HTML5 / JavaScript / Bootstrap (Interfaz de usuario limpia y funcional)

## 📦 Instalación y Uso (Docker)

Para garantizar que el proyecto funcione en cualquier entorno sin conflictos de dependencias, se utiliza Docker.

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/RobertoMendozaS/analizador-inteligente-de-documentos.git