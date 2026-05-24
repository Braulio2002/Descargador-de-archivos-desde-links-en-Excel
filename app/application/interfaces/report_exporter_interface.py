# app/application/interfaces/report_exporter_interface.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from app.domain.entities.download_result import DownloadResult


class ReportExporterInterface(ABC):

    @abstractmethod
    def export(
        self,
        results: List[DownloadResult],
        output_path: Path,
        total_duplicates_omitted: int = 0
    ) -> Path:
        """
        Exporta la lista de resultados de descarga en un reporte Excel multipestaña.
        Retorna la ruta final del archivo de reporte generado.
        """
        pass
