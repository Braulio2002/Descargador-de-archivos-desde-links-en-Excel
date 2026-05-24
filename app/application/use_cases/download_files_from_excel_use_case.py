# app/application/use_cases/download_files_from_excel_use_case.py
from pathlib import Path
from typing import Any, Dict, List
from app.config.settings import Settings
from app.application.interfaces.excel_reader_interface import ExcelReaderInterface
from app.application.interfaces.file_downloader_interface import FileDownloaderInterface
from app.application.interfaces.file_storage_interface import FileStorageInterface
from app.application.interfaces.report_exporter_interface import ReportExporterInterface
from app.application.services.url_validator_service import UrlValidatorService
from app.application.services.filename_resolver_service import FilenameResolverService
from app.application.services.download_report_service import DownloadReportService
from app.domain.entities.download_result import DownloadResult
from app.domain.value_objects.file_extension import FileExtension
from app.infrastructure.filesystem.local_file_finder import LocalFileFinder
from app.shared.logger import logger
from app.shared.constants import LOG_SEPARATOR_EQUAL, LOG_SEPARATOR_DASH


class DownloadFilesFromExcelUseCase:

    def __init__(
        self,
        reader: ExcelReaderInterface,
        downloader: FileDownloaderInterface,
        storage: FileStorageInterface,
        exporter: ReportExporterInterface,
        settings: Settings
    ) -> None:
        self._reader = reader
        self._downloader = downloader
        self._storage = storage
        self._exporter = exporter
        self._settings = settings

        # Instanciar servicios internos de aplicación
        self._url_validator = UrlValidatorService(
            allowed_domains=self._settings.ALLOWED_DOMAINS)
        self._filename_resolver = FilenameResolverService()
        self._report_service = DownloadReportService()

    def execute(self) -> Dict[str, Any]:
        """
        Ejecuta el flujo completo de negocio.
        """
        logger.info(LOG_SEPARATOR_EQUAL)
        logger.info("INICIANDO PROCESADOR DE LINKS DESDE EXCEL")
        logger.info(LOG_SEPARATOR_EQUAL)

        # 1. Crear carpetas de entrada y salida si no existen
        self._storage.create_directories()

        # 2. Buscar el archivo Excel/CSV en datos_entrada/
        logger.info("Buscando archivo Excel en datos_entrada...")
        try:
            excel_path = LocalFileFinder.find_excel_file(
                self._storage.get_input_dir())
        except Exception as e:
            logger.error(f"Error al localizar el archivo de entrada: {str(e)}")
            raise e

        # 3. Leer las URLs del Excel
        logger.info(f"Leyendo URLs desde Excel: '{excel_path.name}'...")
        try:
            download_items = self._reader.read_urls(excel_path)
        except Exception as e:
            logger.error(f"Error al leer las URLs del archivo Excel: {str(e)}")
            raise e

        logger.info(
            f"URLs únicas encontradas para procesar: {len(download_items)}")

        # 4. Procesar y descargar cada URL secuencialmente
        results: List[DownloadResult] = []

        logger.info("Iniciando validación y descarga de archivos...")
        for item in download_items:
            url = item.url
            logger.info(LOG_SEPARATOR_DASH)
            logger.info(f"Procesando fila {item.fila_excel} | URL: {url}")

            # A. Validar formato, protocolo y dominio de la URL
            try:
                self._url_validator.validate(url)
            except Exception as val_err:
                msg = f"URL inválida en la fila {item.fila_excel}: {str(val_err)}"
                logger.warning(msg)
                results.append(DownloadResult.skipped(url, msg))
                continue

            # B. Validar extensión de archivo en base a las reglas configuradas
            # Extraer extensión tentativa del final de la URL antes de consultar HTTP
            tentative_name = self._filename_resolver._extract_filename_from_url(
                url)
            _, tentative_ext = tentative_name.rsplit(
                ".", 1) if "." in tentative_name else ("", "")

            if tentative_ext:
                file_ext = FileExtension(tentative_ext)
                if not file_ext.is_allowed(self._settings.ALLOWED_EXTENSIONS):
                    msg = f"Omitido: Extensión '{file_ext.value}' no permitida en configuración."
                    logger.warning(msg)
                    results.append(DownloadResult.skipped(url, msg))
                    continue

            # C. Proceder a descargar de forma segura
            try:
                # El downloader se encarga del streaming, tamaños máximos, timeout y de reintentar
                res = self._downloader.download(
                    item=item,
                    storage=self._storage,
                    filename_resolver=self._filename_resolver,
                    max_size_bytes=self._settings.max_file_size_bytes,
                    timeout=self._settings.TIMEOUT,
                    retries=self._settings.MAX_RETRIES
                )
                results.append(res)
            except Exception as dl_err:
                msg = f"Fallo catastrófico de descarga: {str(dl_err)}"
                logger.error(msg)
                results.append(DownloadResult.failed(url, msg))

        # 5. Generar reporte Excel multipestaña en datos_salida/
        logger.info(LOG_SEPARATOR_DASH)
        logger.info("Generando reporte de descargas...")

        # Resolver ruta única no colisionante para el reporte
        report_path = self._storage.get_unique_path(
            self._settings.REPORT_FILENAME)

        # El lector PandasExcelReader expone cuántos duplicados omitió en la lectura actual
        total_dups = getattr(self._reader, "total_duplicates_omitted", 0)

        try:
            final_report_path = self._exporter.export(
                results=results,
                output_path=report_path,
                total_duplicates_omitted=total_dups
            )
        except Exception as exp_err:
            logger.error(
                f"Error crítico al generar el reporte final: {str(exp_err)}")
            raise exp_err

        # 6. Calcular estadísticas finales para el resumen final
        summary_stats = self._report_service.calculate_statistics(
            results, total_dups)
        summary_stats["report_path"] = str(final_report_path)

        logger.info("Proceso finalizado con éxito.")
        logger.info(LOG_SEPARATOR_EQUAL)
        return summary_stats
