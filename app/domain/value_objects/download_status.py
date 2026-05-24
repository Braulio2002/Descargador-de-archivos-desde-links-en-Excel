# app/domain/value_objects/download_status.py
from enum import Enum


class DownloadStatus(Enum):
    PENDING = "PENDIENTE"
    SUCCESS = "EXITOSO"
    FAILED = "FALLIDO"
    SKIPPED = "OMITIDO"
