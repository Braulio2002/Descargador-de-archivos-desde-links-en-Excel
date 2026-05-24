# app/shared/constants.py

# Categorías de extensiones de archivos permitidas
PDF_EXTENSIONS = {".pdf"}
WORD_EXTENSIONS = {".doc", ".docx"}
EXCEL_EXTENSIONS = {".xls", ".xlsx", ".csv"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
COMPRESSED_EXTENSIONS = {".zip", ".rar", ".7z"}
TEXT_EXTENSIONS = {".txt"}

# Diccionario agrupado de extensiones permitidas por defecto
DEFAULT_ALLOWED_EXTENSIONS = (
    PDF_EXTENSIONS
    | WORD_EXTENSIONS
    | EXCEL_EXTENSIONS
    | IMAGE_EXTENSIONS
    | COMPRESSED_EXTENSIONS
    | TEXT_EXTENSIONS
)

# Nombres de columnas esperados en el Excel de entrada
EXPECTED_URL_COLUMNS = ["url", "link", "enlace", "descarga"]

# Configuraciones por defecto
DEFAULT_TIMEOUT = 30  # segundos
DEFAULT_MAX_RETRIES = 3
DEFAULT_MAX_FILE_SIZE_MB = 100
DEFAULT_CHUNK_SIZE = 1024 * 1024  # 1 MB para descarga en stream

# Caracteres ilegales en nombres de archivos para sanitización en Windows/Linux
ILLEGAL_FILENAME_CHARS = r'/\\:*?"<>|'

# Separadores visuales de logs
LOG_SEPARATOR_EQUAL = "=========================================="
LOG_SEPARATOR_DASH = "------------------------------------------"
