# app/application/interfaces/file_downloader_interface.py
from abc import ABC, abstractmethod
from app.domain.entities.download_item import DownloadItem
from app.domain.entities.download_result import DownloadResult
from app.application.interfaces.file_storage_interface import FileStorageInterface
from app.application.services.filename_resolver_service import FilenameResolverService


class FileDownloaderInterface(ABC):

    @abstractmethod
    def download(
        self,
        item: DownloadItem,
        storage: FileStorageInterface,
        filename_resolver: FilenameResolverService,
        max_size_bytes: int,
        timeout: int,
        retries: int
    ) -> DownloadResult:
        """
        Descarga el archivo desde el item y lo guarda localmente en el almacenamiento.

        Debe:
        - Realizar peticiones seguras con stream=True.
        - Inspeccionar cabeceras para validar límite de tamaño antes de descargar.
        - Utilizar el resolver para obtener el nombre final de archivo y el storage para
          generar una ruta única no colisionante.
        - Controlar el tamaño descargado progresivamente si no hay Content-Length.
        - Implementar reintentos con retrasos exponenciales básicos ante fallas de red transitorias.
        """
        pass
