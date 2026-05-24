# app/infrastructure/downloaders/requests_file_downloader.py
import time
import requests
from pathlib import Path
from app.application.interfaces.file_downloader_interface import FileDownloaderInterface
from app.application.interfaces.file_storage_interface import FileStorageInterface
from app.application.services.filename_resolver_service import FilenameResolverService
from app.domain.entities.download_item import DownloadItem
from app.domain.entities.download_result import DownloadResult
from app.domain.value_objects.download_status import DownloadStatus
from app.shared.constants import DEFAULT_CHUNK_SIZE
from app.shared.logger import logger


class RequestsFileDownloader(FileDownloaderInterface):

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
        Descarga un archivo aplicando políticas de reintentos y backoff.
        """
        url = item.url
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

        last_error = ""
        attempt = 0
        backoff_factor = 2

        while attempt < retries:
            attempt += 1
            try:
                logger.info(
                    f"Iniciando intento {attempt}/{retries} para: {url}")

                # Ejecutar el intento de descarga (delegado para reducir complejidad)
                result = self._execute_download_attempt(
                    item=item,
                    storage=storage,
                    filename_resolver=filename_resolver,
                    max_size_bytes=max_size_bytes,
                    timeout=timeout,
                    headers=headers
                )

                # Si el resultado es exitoso o fue omitido por tamaño excesivo, retornar de inmediato
                if result.estado == DownloadStatus.SUCCESS or "excede el máximo" in (result.mensaje_error or ""):
                    return result

                last_error = result.mensaje_error or "Error desconocido"

            except requests.exceptions.Timeout:
                last_error = f"Timeout en la conexión ({timeout}s)"
                logger.warning(
                    f"Intento {attempt} fallido por Timeout: {last_error}")
            except requests.exceptions.RequestException as req_err:
                last_error = f"Error de red: {str(req_err)}"
                logger.warning(
                    f"Intento {attempt} fallido por error de red: {last_error}")
            except Exception as gen_err:
                last_error = f"Error inesperado: {str(gen_err)}"
                logger.warning(
                    f"Intento {attempt} fallido por error inesperado: {last_error}")

            # Aplicar retardo exponencial antes del siguiente intento
            if attempt < retries:
                sleep_time = backoff_factor * (2 ** (attempt - 1))
                logger.info(
                    f"Esperando {sleep_time} segundos para reintentar...")
                time.sleep(sleep_time)

        logger.error(
            f"Se agotaron los {retries} intentos. Fallo al descargar: {url}. Último error: {last_error}")
        return DownloadResult.failed(url, f"Error tras {retries} intentos. Detalle: {last_error}")

    def _execute_download_attempt(
        self,
        item: DownloadItem,
        storage: FileStorageInterface,
        filename_resolver: FilenameResolverService,
        max_size_bytes: int,
        timeout: int,
        headers: dict
    ) -> DownloadResult:
        """
        Realiza la petición HTTP y ejecuta validaciones básicas de estado y cabeceras.
        """
        url = item.url
        response = requests.get(
            url,
            headers=headers,
            stream=True,
            timeout=timeout
        )

        if response.status_code != 200:
            response.close()
            msg = f"Servidor respondió con código HTTP {response.status_code}"
            return DownloadResult.failed(url, msg, response.status_code)

        # 1. Validar tamaño máximo mediante Content-Length
        content_length_str = response.headers.get("Content-Length")
        if content_length_str:
            try:
                content_length = int(content_length_str)
                if content_length > max_size_bytes:
                    response.close()
                    msg = f"Tamaño del archivo ({content_length / (1024*1024):.2f} MB) excede el máximo permitido ({max_size_bytes / (1024*1024):.1f} MB)."
                    logger.error(msg)
                    return DownloadResult.failed(url, msg, response.status_code)
            except ValueError:
                pass

        # 2. Resolver el nombre de archivo final
        content_disposition = response.headers.get("Content-Disposition")
        content_type = response.headers.get("Content-Type")

        filename = filename_resolver.resolve(
            url=url,
            fila_excel=item.fila_excel,
            nombre_sugerido=item.nombre_sugerido,
            content_disposition=content_disposition,
            content_type=content_type
        )

        # 3. Obtener ruta única segura
        destination_path = storage.get_unique_path(filename)

        # 4. Escribir el flujo de bytes progresivamente
        return self._write_stream_to_file(response, destination_path, max_size_bytes, url)

    def _write_stream_to_file(
        self,
        response: requests.Response,
        destination_path: Path,
        max_size_bytes: int,
        url: str
    ) -> DownloadResult:
        """
        Escribe progresivamente los fragmentos de red en el archivo físico de destino.
        """
        downloaded_bytes = 0

        try:
            with open(destination_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=DEFAULT_CHUNK_SIZE):
                    if chunk:
                        downloaded_bytes += len(chunk)

                        # Protección secundaria: controlar tamaño progresivamente
                        if downloaded_bytes > max_size_bytes:
                            response.close()
                            f.close()
                            if destination_path.exists():
                                destination_path.unlink()
                            msg = f"Archivo excede el tamaño máximo permitido de {max_size_bytes / (1024*1024):.1f} MB durante la descarga."
                            logger.error(msg)
                            return DownloadResult.failed(url, msg, response.status_code)

                        f.write(chunk)
        except Exception as write_err:
            response.close()
            if destination_path.exists():
                destination_path.unlink()
            raise write_err

        response.close()
        logger.info(
            f"Descarga exitosa de '{destination_path.name}' ({downloaded_bytes / 1024:.2f} KB)")

        return DownloadResult.success(
            url=url,
            nombre_archivo=destination_path.name,
            ruta_guardado=str(destination_path),
            tamanio_archivo=downloaded_bytes,
            codigo_http=200
        )
