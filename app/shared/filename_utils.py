# app/shared/filename_utils.py
import re
from app.shared.constants import ILLEGAL_FILENAME_CHARS


def sanitize_filename(filename: str, replacement: str = "_") -> str:
    """
    Sanea un nombre de archivo eliminando caracteres ilegales para Windows/Linux/Mac.
    """
    if not filename:
        return ""

    # Crear expresión regular con los caracteres prohibidos
    pattern = "[" + re.escape(ILLEGAL_FILENAME_CHARS) + "]"

    # Reemplazar caracteres prohibidos por el caracter de reemplazo
    sanitized = re.sub(pattern, replacement, filename)

    # Reemplazar múltiples caracteres de reemplazo consecutivos por uno solo
    sanitized = re.sub(rf"{re.escape(replacement)}+", replacement, sanitized)

    # Eliminar espacios extras y caracteres invisibles
    sanitized = sanitized.strip()

    # Controlar longitud del nombre para evitar errores de sistema operativo (> 255 chars)
    name_parts = sanitized.rsplit(".", 1)
    if len(name_parts) == 2:
        name, ext = name_parts[0], name_parts[1]
        # Dejar espacio para la extensión y un posible sufijo numérico
        if len(name) > 100:
            name = name[:100]
        sanitized = f"{name}.{ext}"
    else:
        if len(sanitized) > 100:
            sanitized = sanitized[:100]

    return sanitized
