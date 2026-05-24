# app/domain/entities/download_result.py
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from app.domain.value_objects.download_status import DownloadStatus


@dataclass
class DownloadResult:
    url: str
    estado: DownloadStatus
    nombre_archivo: Optional[str] = None
    ruta_guardado: Optional[str] = None
    mensaje_error: Optional[str] = None
    codigo_http: Optional[int] = None
    tamanio_archivo: Optional[int] = None
    fecha_procesamiento: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def success(
        cls,
        url: str,
        nombre_archivo: str,
        ruta_guardado: str,
        tamanio_archivo: int,
        codigo_http: int = 200
    ) -> "DownloadResult":
        """Método de fábrica para un resultado de descarga exitosa."""
        return cls(
            url=url,
            estado=DownloadStatus.SUCCESS,
            nombre_archivo=nombre_archivo,
            ruta_guardado=ruta_guardado,
            tamanio_archivo=tamanio_archivo,
            codigo_http=codigo_http
        )

    @classmethod
    def failed(
        cls,
        url: str,
        mensaje_error: str,
        codigo_http: Optional[int] = None
    ) -> "DownloadResult":
        """Método de fábrica para un resultado de descarga fallida."""
        return cls(
            url=url,
            estado=DownloadStatus.FAILED,
            mensaje_error=mensaje_error,
            codigo_http=codigo_http
        )

    @classmethod
    def skipped(cls, url: str, razon: str) -> "DownloadResult":
        """Método de fábrica para un resultado de descarga omitida (por reglas o validaciones)."""
        return cls(
            url=url,
            estado=DownloadStatus.SKIPPED,
            mensaje_error=razon
        )
