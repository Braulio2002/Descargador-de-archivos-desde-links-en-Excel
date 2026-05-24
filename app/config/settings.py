# app/config/settings.py
import os
from pathlib import Path
from typing import List, Optional, Set
from app.shared.constants import (
    DEFAULT_MAX_FILE_SIZE_MB,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    DEFAULT_ALLOWED_EXTENSIONS
)


class Settings:
    """
    Clase centralizada de configuración que soporta variables de entorno
    con valores por defecto robustos y tipos de datos estrictos.
    """

    def __init__(self) -> None:
        # Carpetas de datos
        self.INPUT_DIR: Path = Path(os.environ.get(
            "DOWNLOADER_INPUT_DIR", "datos_entrada"))
        self.OUTPUT_DIR: Path = Path(os.environ.get(
            "DOWNLOADER_OUTPUT_DIR", "datos_salida"))

        # Nombre del reporte Excel final
        self.REPORT_FILENAME: str = os.environ.get(
            "DOWNLOADER_REPORT_FILENAME", "reporte_descargas.xlsx")

        # Límite máximo de tamaño de archivo (en MB)
        self.MAX_FILE_SIZE_MB: int = int(os.environ.get(
            "DOWNLOADER_MAX_FILE_SIZE_MB", DEFAULT_MAX_FILE_SIZE_MB))

        # Timeout de peticiones HTTP (en segundos)
        self.TIMEOUT: int = int(os.environ.get(
            "DOWNLOADER_TIMEOUT", DEFAULT_TIMEOUT))

        # Intentos de descarga en caso de errores de red
        self.MAX_RETRIES: int = int(os.environ.get(
            "DOWNLOADER_MAX_RETRIES", DEFAULT_MAX_RETRIES))

        # Dominios permitidos (Lista blanca). Si está vacía o es None, se permite cualquier dominio.
        # Sintaxis en env: "google.com,github.com,dropbox.com"
        allowed_domains_str: Optional[str] = os.environ.get(
            "DOWNLOADER_ALLOWED_DOMAINS", None)
        self.ALLOWED_DOMAINS: List[str] = (
            [d.strip() for d in allowed_domains_str.split(",") if d.strip()]
            if allowed_domains_str
            else []
        )

        # Restringir estrictamente las extensiones descargables por seguridad
        # Sintaxis en env: ".pdf,.xlsx,.png"
        allowed_exts_str: Optional[str] = os.environ.get(
            "DOWNLOADER_ALLOWED_EXTENSIONS", None)
        if allowed_exts_str:
            self.ALLOWED_EXTENSIONS: Set[str] = {
                e.strip().lower() for e in allowed_exts_str.split(",") if e.strip()
            }
        else:
            self.ALLOWED_EXTENSIONS: Set[str] = DEFAULT_ALLOWED_EXTENSIONS

    @property
    def max_file_size_bytes(self) -> int:
        """Retorna el tamaño máximo permitido convertido a bytes."""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024


# Instancia global única
settings = Settings()
