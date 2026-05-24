# app/application/services/filename_resolver_service.py
import mimetypes
import os
import re
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, unquote
from app.shared.filename_utils import sanitize_filename


class FilenameResolverService:

    def resolve(
        self,
        url: str,
        fila_excel: int,
        nombre_sugerido: Optional[str] = None,
        content_disposition: Optional[str] = None,
        content_type: Optional[str] = None
    ) -> str:
        """
        Resuelve el nombre de archivo final basándose en cabeceras, URL y sugerencias.
        Aplica sanitización completa y garantiza una extensión válida.
        """
        # 1. Determinar el nombre base tentativo (Complejidad cognitiva delegada)
        filename = self._resolve_base_name(
            url, fila_excel, nombre_sugerido, content_disposition)

        # 2. Saneamiento del nombre
        sanitized = sanitize_filename(filename)

        # 3. Garantizar que tenga extensión adecuada (Complejidad cognitiva delegada)
        return self._ensure_extension(sanitized, url, content_type)

    def _resolve_base_name(
        self,
        url: str,
        fila_excel: int,
        nombre_sugerido: Optional[str],
        content_disposition: Optional[str]
    ) -> str:
        """
        Resuelve el nombre base tentativo del archivo según prioridades estrictas.
        """
        # A. Intentar resolver desde Content-Disposition
        if content_disposition:
            filename = self._parse_content_disposition(content_disposition)
            if filename:
                return filename

        # B. Intentar resolver de la ruta de la URL, pero SOLO si tiene extensión
        url_filename = self._extract_filename_from_url(url)
        if url_filename:
            _, url_ext = os.path.splitext(url_filename)
            if url_ext:
                return url_filename

        # C. Usar el nombre sugerido del Excel
        if nombre_sugerido:
            return nombre_sugerido.strip()

        # D. Usar el nombre de la URL si no es genérico
        if url_filename and url_filename.lower() not in {"download", "get", "file", "view", "index", "show"}:
            return url_filename

        # E. Fallback por defecto usando la fila
        return f"archivo_fila_{fila_excel}"

    def _ensure_extension(
        self,
        filename: str,
        url: str,
        content_type: Optional[str]
    ) -> str:
        """
        Asegura que el nombre tenga extensión de archivo. Si no la tiene,
        la infiere del Content-Type de HTTP o de la URL original.
        """
        _, ext = os.path.splitext(filename)
        if ext:
            return filename

        # A. Intentar adivinarla mediante el Content-Type
        if content_type:
            guessed_ext = self._guess_extension(content_type)
            if guessed_ext:
                return f"{filename}{guessed_ext}"

        # B. Intentar buscar la extensión en la URL original
        url_filename = self._extract_filename_from_url(url)
        _, url_ext = os.path.splitext(url_filename)
        if url_ext:
            return f"{filename}{url_ext}"

        return filename

    def _parse_content_disposition(self, header: str) -> str:
        """
        Analiza la cabecera Content-Disposition para obtener el nombre del archivo.
        Ejemplos:
          attachment; filename="documento.pdf"
          attachment; filename*=UTF-8''documento_utf8.pdf
        """
        # Intentar con filename*=UTF-8''
        match_utf8 = re.search(
            r"filename\*=\s*utf-8''([^;\n]+)", header, re.IGNORECASE)
        if match_utf8:
            return unquote(match_utf8.group(1))

        # Intentar con filename="nombre"
        match_standard = re.search(
            r'filename=\s*["\']?([^"\';\n]+)["\']?', header, re.IGNORECASE)
        if match_standard:
            return unquote(match_standard.group(1))

        return ""

    def _extract_filename_from_url(self, url: str) -> str:
        """Extrae el nombre de archivo de la sección path de la URL."""
        try:
            parsed = urlparse(url)
            path = unquote(parsed.path)
            filename = Path(path).name
            # Asegurarse de que no sea solo caracteres raros o vacíos
            if filename and filename != "." and not filename.startswith("?"):
                return filename
        except Exception:
            pass
        return ""

    def _guess_extension(self, content_type: str) -> Optional[str]:
        """Adivina la extensión correspondiente a un Content-Type de HTTP."""
        if not content_type:
            return None

        # Limpiar posibles parámetros como '; charset=UTF-8'
        main_type = content_type.split(";")[0].strip().lower()

        # Casos especiales de mapeo manual comunes
        special_cases = {
            "text/plain": ".txt",
            "application/pdf": ".pdf",
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
            "application/zip": ".zip",
            "application/x-zip-compressed": ".zip",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
            "application/vnd.ms-excel": ".xls",
            "text/csv": ".csv",
            "application/msword": ".doc",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx"
        }

        if main_type in special_cases:
            return special_cases[main_type]

        guessed = mimetypes.guess_extension(main_type)
        return guessed
