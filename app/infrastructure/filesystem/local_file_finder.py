# app/infrastructure/filesystem/local_file_finder.py
from pathlib import Path
from typing import Optional
from app.domain.exceptions.domain_exceptions import ReaderError
from app.shared.logger import logger


class LocalFileFinder:

    @staticmethod
    def find_excel_file(input_dir: Path, target_filename: Optional[str] = None) -> Path:
        """
        Busca un archivo Excel (.xlsx, .xls) o CSV en el directorio de entrada.
        Si target_filename está especificado, busca ese archivo puntual.
        De lo contrario, retorna el primer archivo compatible encontrado.
        """
        if not input_dir.exists() or not input_dir.is_dir():
            raise ReaderError(
                f"El directorio de entrada no existe o no es válido: {input_dir}")

        # 1. Si se configuró un nombre específico de archivo
        if target_filename:
            specific_file = input_dir / target_filename
            if specific_file.exists() and specific_file.is_file():
                if specific_file.suffix.lower() in {".xlsx", ".xls", ".csv"}:
                    return specific_file
                raise ReaderError(
                    f"El archivo configurado '{target_filename}' no es un archivo Excel/CSV compatible.")
            raise ReaderError(
                f"El archivo configurado '{target_filename}' no fue encontrado en {input_dir}.")

        # 2. De lo contrario, buscar dinámicamente cualquier Excel o CSV
        allowed_extensions = {".xlsx", ".xls", ".csv"}
        found_files = [
            f for f in input_dir.iterdir()
            if f.is_file() and f.suffix.lower() in allowed_extensions and not f.name.startswith("~$")
        ]

        if not found_files:
            raise ReaderError(
                f"No se encontró ningún archivo Excel (.xlsx, .xls) o CSV en la carpeta '{input_dir.name}'."
            )

        if len(found_files) > 1:
            # Si hay más de uno, registrar advertencia y usar el primero
            logger.warning(
                f"Se encontraron múltiples archivos en '{input_dir.name}': "
                f"{', '.join(f.name for f in found_files)}. "
                f"Se utilizará el primero por defecto: '{found_files[0].name}'."
            )
        else:
            logger.info(
                f"Archivo Excel/CSV detectado en '{input_dir.name}': '{found_files[0].name}'")

        return found_files[0]
