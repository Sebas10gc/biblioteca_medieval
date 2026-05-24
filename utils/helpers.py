import re
from datetime import datetime

def validate_email(email):
    """Valida el formato de un email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_isbn(isbn):
    """Valida el formato de un ISBN (simple)"""
    # Eliminar guiones y espacios
    isbn_clean = re.sub(r'[\s-]', '', isbn)
    # Verificar que sea ISBN-10 o ISBN-13
    if len(isbn_clean) == 10 or len(isbn_clean) == 13:
        return True
    return False

def format_date(date_string):
    """Formatea una fecha para mostrar"""
    if not date_string:
        return "Fecha no disponible"
    try:
        date_obj = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return date_obj.strftime("%d/%m/%Y %H:%M")
    except:
        return str(date_string)

def sanitize_input(text):
    """Sanitiza texto para prevenir XSS básico"""
    if not text:
        return ""
    # Reemplazar caracteres peligrosos
    replacements = {
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#x27;',
        '/': '&#x2F;'
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def truncate_text(text, max_length=100):
    """Trunca texto a una longitud máxima"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def generate_slug(text):
    """Genera un slug a partir de texto"""
    slug = text.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    slug = re.sub(r'^-+|-+$', '', slug)
    return slug