# app/domain/entities/download_item.py
from dataclasses import dataclass
from typing import Optional


@dataclass
class DownloadItem:
    url: str
    fila_excel: int
    nombre_sugerido: Optional[str]
    archivo_origen_excel: str

    def __post_init__(self) -> None:
        # Sanitización inicial básica de espacios en la URL
        self.url = self.url.strip() if self.url else ""
