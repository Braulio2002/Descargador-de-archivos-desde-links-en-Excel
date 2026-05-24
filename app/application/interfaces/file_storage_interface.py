# app/application/interfaces/file_storage_interface.py
from abc import ABC, abstractmethod
from pathlib import Path


class FileStorageInterface(ABC):

    @abstractmethod
    def exists(self, filename: str) -> bool:
        """Verifica si un archivo ya existe en el almacenamiento."""
        pass

    @abstractmethod
    def get_unique_path(self, filename: str) -> Path:
        """
        Genera una ruta de guardado única para el archivo.
        Si el archivo ya existe, debe agregar un sufijo numérico (ej: archivo_1.pdf).
        """
        pass

    @abstractmethod
    def create_directories(self) -> None:
        """Crea las carpetas de entrada y salida si no existen."""
        pass

    @abstractmethod
    def get_output_dir(self) -> Path:
        """Retorna la ruta del directorio de salida."""
        pass

    @abstractmethod
    def get_input_dir(self) -> Path:
        """Retorna la ruta del directorio de entrada."""
        pass
