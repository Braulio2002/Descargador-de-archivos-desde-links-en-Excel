# app/infrastructure/exporters/excel_report_exporter.py
import pandas as pd
from pathlib import Path
from typing import List, Tuple
from openpyxl.utils import get_column_letter
from app.application.interfaces.report_exporter_interface import ReportExporterInterface
from app.application.services.download_report_service import DownloadReportService
from app.domain.entities.download_result import DownloadResult
from app.domain.value_objects.download_status import DownloadStatus
from app.shared.logger import logger


class ExcelReportExporter(ReportExporterInterface):

    def __init__(self) -> None:
        self._report_service = DownloadReportService()

    def export(
        self,
        results: List[DownloadResult],
        output_path: Path,
        total_duplicates_omitted: int = 0
    ) -> Path:
        """
        Exporta los resultados de descarga a un archivo Excel multi-pestaña con formato premium.
        """
        # 1. Preparar dataframes (desacoplado para reducir complejidad)
        df_all, df_success, df_failed, df_summary = self._prepare_data_frames(
            results, total_duplicates_omitted
        )

        logger.info(f"Generando hojas de reporte Excel en: {output_path}")

        # 2. Escribir y formatear el libro de trabajo (desacoplado)
        self._write_and_format_excel(
            df_all, df_success, df_failed, df_summary, output_path)

        logger.info(
            f"Reporte de descargas generado correctamente en: '{output_path.name}'")
        return output_path

    def _prepare_data_frames(
        self,
        results: List[DownloadResult],
        total_duplicates_omitted: int
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Divide la lista de resultados en 4 DataFrames estructurados.
        """
        data_all = []
        data_success = []
        data_failed = []

        for r in results:
            data_all.append(self._build_all_row(r, r.estado.value))

            if r.estado == DownloadStatus.SUCCESS:
                data_success.append(self._build_success_row(r))
            elif r.estado == DownloadStatus.FAILED:
                data_failed.append(self._build_failed_row(r))

        # Generar los DataFrames finales mediante el constructor limpio
        df_all = self._build_df(data_all, [
            "url", "estado", "nombre_archivo", "ruta_guardado",
            "codigo_http", "tamanio_archivo_bytes", "mensaje_error", "fecha_procesamiento"
        ])

        df_success = self._build_df(data_success, [
            "url", "nombre_archivo", "ruta_guardado", "tamanio_archivo_bytes", "fecha_procesamiento"
        ])

        df_failed = self._build_df(data_failed, [
            "url", "codigo_http", "mensaje_error", "fecha_procesamiento"
        ])

        # Generar DataFrame del resumen
        stats = self._report_service.calculate_statistics(
            results, total_duplicates_omitted)
        df_summary = pd.DataFrame([stats])[[
            "total_urls_encontradas", "total_urls_validas", "total_urls_invalidas",
            "total_descargas_exitosas", "total_descargas_fallidas", "total_duplicados_omitidos",
            "fecha_procesamiento"
        ]]

        return df_all, df_success, df_failed, df_summary

    def _build_all_row(self, r: DownloadResult, estado_txt: str) -> dict:
        """Construye la fila para la hoja general de todas las descargas."""
        codigo_http = r.codigo_http if r.codigo_http is not None else ""
        tamanio = r.tamanio_archivo if r.tamanio_archivo is not None else ""
        mensaje_error = r.mensaje_error or ""

        return {
            "url": r.url,
            "estado": estado_txt,
            "nombre_archivo": r.nombre_archivo or "",
            "ruta_guardado": r.ruta_guardado or "",
            "codigo_http": codigo_http,
            "tamanio_archivo_bytes": tamanio,
            "mensaje_error": mensaje_error,
            "fecha_procesamiento": r.fecha_procesamiento.strftime("%Y-%m-%d %H:%M:%S")
        }

    def _build_success_row(self, r: DownloadResult) -> dict:
        """Construye la fila para la hoja de descargas exitosas."""
        tamanio = r.tamanio_archivo if r.tamanio_archivo is not None else 0
        return {
            "url": r.url,
            "nombre_archivo": r.nombre_archivo or "",
            "ruta_guardado": r.ruta_guardado or "",
            "tamanio_archivo_bytes": tamanio,
            "fecha_procesamiento": r.fecha_procesamiento.strftime("%Y-%m-%d %H:%M:%S")
        }

    def _build_failed_row(self, r: DownloadResult) -> dict:
        """Construye la fila para la hoja de descargas fallidas."""
        codigo_http = r.codigo_http if r.codigo_http is not None else ""
        return {
            "url": r.url,
            "codigo_http": codigo_http,
            "mensaje_error": r.mensaje_error or "",
            "fecha_procesamiento": r.fecha_procesamiento.strftime("%Y-%m-%d %H:%M:%S")
        }

    def _build_df(self, data: List[dict], columns: List[str]) -> pd.DataFrame:
        """
        Construye un DataFrame de Pandas a partir de una lista de diccionarios,
        garantizando que se utilicen columnas específicas y estructuradas.
        """
        df = pd.DataFrame(data)
        if not df.empty:
            return df[columns]
        return pd.DataFrame(columns=columns)

    def _write_and_format_excel(
        self,
        df_all: pd.DataFrame,
        df_success: pd.DataFrame,
        df_failed: pd.DataFrame,
        df_summary: pd.DataFrame,
        output_path: Path
    ) -> None:
        """
        Escribe los DataFrames en el archivo Excel multipestaña y aplica auto-formateo.
        """
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            df_all.to_excel(writer, sheet_name="Descargas", index=False)
            df_success.to_excel(writer, sheet_name="Exitosas", index=False)
            df_failed.to_excel(writer, sheet_name="Fallidas", index=False)
            df_summary.to_excel(writer, sheet_name="Resumen", index=False)

            # Auto-ajustar ancho de columnas para legibilidad en todas las hojas
            for sheet_name in writer.sheets:
                self._auto_fit_columns(writer.sheets[sheet_name])

    def _auto_fit_columns(self, worksheet) -> None:
        """
        Ajusta de forma automática y dinámica el ancho de las columnas de una hoja de trabajo.
        """
        for col in worksheet.columns:
            max_len = 0
            for cell in col:
                if cell.value is not None:
                    max_len = max(max_len, len(str(cell.value)))
            col_letter = get_column_letter(col[0].column)
            # Añadir padding para evitar corte de texto
            worksheet.column_dimensions[col_letter].width = max(
                max_len + 3, 12)
