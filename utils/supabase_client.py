import os
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

if not url or not key:
    logger.error("Faltan las variables de entorno SUPABASE_URL o SUPABASE_KEY")
    raise ValueError("Faltan las variables de entorno SUPABASE_URL o SUPABASE_KEY")

try:
    supabase: Client = create_client(url, key)
    logger.info("Conexión a Supabase establecida correctamente")
except Exception as e:
    logger.error(f"Error al conectar con Supabase: {e}")
    raise

def get_supabase_client() -> Client:
    """Retorna el cliente de Supabase"""
    return supabase

def test_connection() -> bool:
    """Prueba la conexión a Supabase"""
    try:
        response = supabase.table("users").select("count").limit(1).execute()
        return True
    except Exception as e:
        logger.error(f"Error en prueba de conexión: {e}")
        return False