# app/infrastructure/filesystem/local_file_storage.py
import os
from pathlib import Path
from app.application.interfaces.file_storage_interface import FileStorageInterface
from app.shared.logger import logger


class LocalFileStorage(FileStorageInterface):

    def __init__(self, input_dir_name: str = "datos_entrada", output_dir_name: str = "datos_salida") -> None:
        self._input_dir = Path(input_dir_name)
        self._output_dir = Path(output_dir_name)

    def exists(self, filename: str) -> bool:
        """Verifica si un archivo ya existe en el directorio de salida."""
        return (self._output_dir / filename).exists()

    def get_unique_path(self, filename: str) -> Path:
        """
        Retorna una ruta de guardado única dentro de datos_salida/.
        Si el nombre colisiona con un archivo existente, añade un sufijo numérico (ej: archivo_1.pdf).
        """
        # Asegurarse de que el directorio de salida exista
        self.create_directories()

        target_path = self._output_dir / filename
        if not target_path.exists():
            return target_path

        # Descomponer base y extensión
        name_parts = filename.rsplit(".", 1)
        if len(name_parts) == 2:
            base, ext = name_parts[0], name_parts[1]
            ext = f".{ext}"
        else:
            base, ext = filename, ""

        counter = 1
        while True:
            new_filename = f"{base}_{counter}{ext}"
            new_path = self._output_dir / new_filename
            if not new_path.exists():
                logger.info(
                    f"Colisión detectada para '{filename}'. Se resolvió como: '{new_filename}'")
                return new_path
            counter += 1

    def create_directories(self) -> None:
        """Crea las carpetas datos_entrada/ y datos_salida/ si no existen."""
        if not self._input_dir.exists():
            logger.info(f"Creando carpeta {self._input_dir} si no existe...")
            self._input_dir.mkdir(parents=True, exist_ok=True)

        if not self._output_dir.exists():
            logger.info(f"Creando carpeta {self._output_dir} si no existe...")
            self._output_dir.mkdir(parents=True, exist_ok=True)

    def get_output_dir(self) -> Path:
        """Retorna la ruta del directorio de salida."""
        return self._output_dir

    def get_input_dir(self) -> Path:
        """Retorna la ruta del directorio de entrada."""
        return self._input_dir
