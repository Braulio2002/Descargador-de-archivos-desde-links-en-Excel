# app/application/interfaces/excel_reader_interface.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from app.domain.entities.download_item import DownloadItem


class ExcelReaderInterface(ABC):

    @abstractmethod
    def read_urls(self, file_path: Path) -> List[DownloadItem]:
        """
        Lee el archivo de Excel y extrae una lista de DownloadItem.
        Debe detectar columnas de URL de forma dinámica y omitir filas vacías.
        """
        pass
