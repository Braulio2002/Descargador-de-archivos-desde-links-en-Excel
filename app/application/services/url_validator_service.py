# app/application/services/url_validator_service.py
from urllib.parse import urlparse
from typing import List, Optional
from app.domain.exceptions.domain_exceptions import InvalidURLError, BlockedDomainError


class UrlValidatorService:

    def __init__(self, allowed_domains: Optional[List[str]] = None) -> None:
        """
        Inicializa el servicio de validación de URLs.
        :param allowed_domains: Lista de dominios autorizados para descarga. Si es None o vacía, se permiten todos.
        """
        self._allowed_domains = [domain.lower().strip(
        ) for domain in allowed_domains] if allowed_domains else []

    def validate(self, url: str) -> None:
        """
        Valida una URL. Si es inválida o no está autorizada, lanza una excepción de dominio.
        """
        if not url:
            raise InvalidURLError("La URL de descarga no puede estar vacía.")

        try:
            parsed = urlparse(url)
        except Exception as e:
            raise InvalidURLError(
                f"La URL no se pudo analizar correctamente: {str(e)}")

        # Validar esquema
        scheme = parsed.scheme.lower() if parsed.scheme else ""
        if scheme not in {"http", "https"}:
            raise InvalidURLError(
                f"Protocolo '{scheme}' no soportado. Únicamente se permiten enlaces HTTP o HTTPS."
            )

        # Validar que contenga un dominio válido
        domain = parsed.netloc.lower() if parsed.netloc else ""
        if not domain:
            raise InvalidURLError(
                "La URL no contiene un dominio o host válido.")

        # Validar dominios permitidos (si están configurados)
        if self._allowed_domains:
            # Comprobar si el dominio del link termina con alguno de los dominios autorizados
            # Esto maneja subdominios correctamente (ej. 'storage.empresa.com' termina con 'empresa.com')
            is_allowed = False
            for allowed in self._allowed_domains:
                if domain == allowed or domain.endswith(f".{allowed}"):
                    is_allowed = True
                    break

            if not is_allowed:
                raise BlockedDomainError(
                    f"El dominio '{domain}' no está en la lista de dominios autorizados."
                )

    def is_valid(self, url: str) -> bool:
        """
        Retorna True si la URL es válida y permitida, False en caso contrario.
        """
        try:
            self.validate(url)
            return True
        except (InvalidURLError, BlockedDomainError):
            return False
