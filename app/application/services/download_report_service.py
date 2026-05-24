# app/application/services/download_report_service.py
from datetime import datetime, timezone
from typing import List, Dict, Any
from app.domain.entities.download_result import DownloadResult
from app.domain.value_objects.download_status import DownloadStatus


class DownloadReportService:

    def calculate_statistics(
        self,
        results: List[DownloadResult],
        total_duplicates_omitted: int
    ) -> Dict[str, Any]:
        """
        Calcula estadísticas agregadas a partir de la lista de resultados y duplicados.
        """
        total_results = len(results)

        exitosas = sum(1 for r in results if r.estado ==
                       DownloadStatus.SUCCESS)
        fallidas = sum(1 for r in results if r.estado == DownloadStatus.FAILED)

        # Las urls válidas para descarga son las procesadas (exitosas + fallidas + algunas omitidas)
        # En base a los requerimientos:
        # total_urls_encontradas: Total leído del Excel incluyendo duplicados y malas.
        # total_urls_validas: Las que pasaron validación y se intentó descargar.
        # total_urls_invalidas: Las que no pasaron validación de formato/protocolo/dominio.
        # total_duplicados_omitidos: Las omitidas por ser duplicadas en el excel.

        invalidas = 0
        validas = 0

        for r in results:
            # Determinamos si fue invalidada en la fase de validación de URL
            # Los errores de validación de URL se registran con SKIPPED o FAILED y mensajes descriptivos.
            # En nuestro UseCase, si la URL no es válida de origen, se registra como SKIPPED (o FAILED) indicando error de validación.
            if r.estado == DownloadStatus.SKIPPED and any(
                keyword in (r.mensaje_error or "").lower()
                for keyword in ["url", "protocolo", "dominio", "esquema"]
            ):
                invalidas += 1
            elif r.estado == DownloadStatus.FAILED and any(
                keyword in (r.mensaje_error or "").lower()
                for keyword in ["url", "protocolo", "dominio", "esquema"]
            ):
                invalidas += 1
            else:
                validas += 1

        # El total de URLs encontradas = resultados procesados + duplicados omitidos en la lectura
        total_urls_encontradas = total_results + total_duplicates_omitted

        return {
            "total_urls_encontradas": total_urls_encontradas,
            "total_urls_validas": validas,
            "total_urls_invalidas": invalidas,
            "total_descargas_exitosas": exitosas,
            "total_descargas_fallidas": fallidas,
            "total_duplicados_omitidos": total_duplicates_omitted,
            "fecha_procesamiento": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        }
