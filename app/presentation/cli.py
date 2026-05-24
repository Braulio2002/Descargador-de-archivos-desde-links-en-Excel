# app/presentation/cli.py
import sys
from app.config.settings import settings
from app.application.use_cases.download_files_from_excel_use_case import DownloadFilesFromExcelUseCase
from app.infrastructure.readers.pandas_excel_reader import PandasExcelReader
from app.infrastructure.downloaders.requests_file_downloader import RequestsFileDownloader
from app.infrastructure.filesystem.local_file_storage import LocalFileStorage
from app.infrastructure.exporters.excel_report_exporter import ExcelReportExporter
from app.domain.exceptions.domain_exceptions import DomainException, ReaderError, EmptyExcelError, MissingUrlColumnError
from app.shared.logger import logger


class CLI:

    @staticmethod
    def show_banner() -> None:
        """Muestra un banner profesional en la terminal."""
        banner = """
======================================================================
  DESCARGADOR DE ARCHIVOS DESDE EXCEL - CAPA LIMPIA v1.0
======================================================================
  * Arquitectura Limpia & SOLID
  * Control de seguridad de tamaño y extensiones
  * Gestión inteligente de nombres y duplicados
  * Reportes consolidados multipestaña
======================================================================
"""
        print(banner)

    def run(self) -> None:
        """Punto de ejecución de la interfaz de consola."""
        self.show_banner()

        # 1. Inicializar e inyectar implementaciones concretas de infraestructura
        reader = PandasExcelReader()
        downloader = RequestsFileDownloader()
        storage = LocalFileStorage(
            input_dir_name=str(settings.INPUT_DIR),
            output_dir_name=str(settings.OUTPUT_DIR)
        )
        exporter = ExcelReportExporter()

        # 2. Construir caso de uso con inyección de dependencias
        use_case = DownloadFilesFromExcelUseCase(
            reader=reader,
            downloader=downloader,
            storage=storage,
            exporter=exporter,
            settings=settings
        )

        # 3. Ejecutar y controlar posibles excepciones controladas del dominio
        try:
            stats = use_case.execute()

            # Mostrar resumen detallado en la terminal
            print("\n" + "=" * 54)
            print("                RESUMEN DE PROCESAMIENTO                ")
            print("=" * 54)
            print(
                f"  Total URLs encontradas:        {stats['total_urls_encontradas']}")
            print(
                f"  Total URLs válidas:            {stats['total_urls_validas']}")
            print(
                f"  Total URLs inválidas/bloqueadas: {stats['total_urls_invalidas']}")
            print(
                f"  Descargas exitosas:            {stats['total_descargas_exitosas']}")
            print(
                f"  Descargas fallidas:            {stats['total_descargas_fallidas']}")
            print(
                f"  Duplicados lógicos omitidos:   {stats['total_duplicados_omitidos']}")
            print("-" * 54)
            print("  Reporte final generado en:")
            print(f"  --> {stats['report_path']}")
            print("=" * 54 + "\n")

            logger.info(
                "El script finalizó su procesamiento de forma correcta.")

        except ReaderError as r_err:
            logger.error(f"Error de Lectura: {str(r_err)}")
            print(f"\n❌ [ERROR DE ENTRADA]: {str(r_err)}\n", file=sys.stderr)
            sys.exit(1)
        except MissingUrlColumnError as mc_err:
            logger.error(f"Error de Cabeceras: {str(mc_err)}")
            print(f"\n❌ [ERROR DE FORMATO]: {str(mc_err)}\n", file=sys.stderr)
            sys.exit(1)
        except EmptyExcelError as ee_err:
            logger.error(f"Archivo Vacío: {str(ee_err)}")
            print(f"\n⚠️  [ADVERTENCIA]: {str(ee_err)}\n", file=sys.stderr)
            sys.exit(0)
        except DomainException as d_err:
            logger.error(f"Error del Dominio de Negocio: {str(d_err)}")
            print(f"\n❌ [ERROR DE OPERACIÓN]: {str(d_err)}\n", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            logger.critical(
                f"Excepción fatal no controlada: {str(e)}", exc_info=True)
            print(f"\n❌ [ERROR FATAL INESPERADO]: {str(e)}\n", file=sys.stderr)
            sys.exit(1)
