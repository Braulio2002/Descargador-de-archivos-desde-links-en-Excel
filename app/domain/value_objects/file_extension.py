# app/domain/value_objects/file_extension.py
from dataclasses import dataclass
from typing import Set


@dataclass(frozen=True)
class FileExtension:
    value: str

    def __post_init__(self) -> None:
        # Validar y normalizar la extensión
        if not self.value:
            object.__setattr__(self, "value", "")
            return

        normalized = self.value.strip().lower()
        if not normalized.startswith("."):
            normalized = f".{normalized}"

        object.__setattr__(self, "value", normalized)

    def is_allowed(self, allowed_set: Set[str]) -> bool:
        """
        Verifica si la extensión está dentro de un conjunto de extensiones permitidas.
        """
        if not self.value:
            return False
        return self.value in {ext.lower() for ext in allowed_set}

    def __str__(self) -> str:
        return self.value
