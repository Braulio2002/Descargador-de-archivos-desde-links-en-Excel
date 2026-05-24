# app/shared/logger.py
import logging
import sys
from pathlib import Path


def setup_logger(name: str = "excel_downloader") -> logging.Logger:
    """
    Configura y devuelve un logger con dos handlers:
    1. Consola: logs simplificados y limpios.
    2. Archivo: logs detallados con marca de tiempo.
    """
    logger = logging.getLogger(name)

    # Si el logger ya tiene handlers, no duplicar la configuración
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # Crear directorio de logs en la raíz si no existe
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "downloader.log"

    # Formatos de logging
    console_format = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%H:%M:%S"
    )
    file_format = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | [%(filename)s:%(lineno)d] | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Handler para consola (redirigido a sys.stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_format)

    # Handler para archivo
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_format)

    # Agregar handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# Instancia global del logger para uso en toda la aplicación
logger = setup_logger()
