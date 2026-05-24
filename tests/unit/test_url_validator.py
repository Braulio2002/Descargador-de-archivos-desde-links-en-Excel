# tests/unit/test_url_validator.py
import pytest
from app.application.services.url_validator_service import UrlValidatorService
from app.domain.exceptions.domain_exceptions import InvalidURLError, BlockedDomainError

def test_valid_urls() -> None:
    validator = UrlValidatorService()
    
    # URLs estándar válidas deben pasar sin lanzar excepciones
    validator.validate("https://google.com/logo.png")
    validator.validate("http://example.com/files/document.docx")
    validator.validate("https://storage.googleapis.com/bucket/file.zip")

def test_invalid_urls() -> None:
    validator = UrlValidatorService()

    # URL vacía
    with pytest.raises(InvalidURLError, match="La URL de descarga no puede estar vacía"):
        validator.validate("")

    # Protocolo inválido (ftp)
    with pytest.raises(InvalidURLError, match="Protocolo 'ftp' no soportado"):
        validator.validate("ftp://domain.com/file.zip")

    # Sin host o dominio
    with pytest.raises(InvalidURLError, match="La URL no contiene un dominio o host válido"):
        validator.validate("https:///path/to/file.pdf")

def test_allowed_domains() -> None:
    # Solo permitir descargas de google.com y dropbox.com
    validator = UrlValidatorService(allowed_domains=["google.com", "dropbox.com"])

    # Permite dominio exacto
    validator.validate("https://google.com/file.pdf")
    validator.validate("https://dropbox.com/s/123/file.zip")

    # Permite subdominios
    validator.validate("https://storage.google.com/bucket/img.jpg")
    validator.validate("https://dl.dropbox.com/u/987/doc.docx")

    # Bloquea dominios externos
    with pytest.raises(BlockedDomainError, match="El dominio 'malicious.site' no está en la lista"):
        validator.validate("https://malicious.site/malware.exe")
        
    with pytest.raises(BlockedDomainError, match="El dominio 'dropbox.com.malicious.site' no está en la lista"):
        validator.validate("https://dropbox.com.malicious.site/steal.zip")
