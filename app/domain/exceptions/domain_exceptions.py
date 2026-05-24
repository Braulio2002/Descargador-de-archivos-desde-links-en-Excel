# app/domain/exceptions/domain_exceptions.py

class DomainException(Exception):
    """Clase base para excepciones del dominio."""
    pass


class InvalidURLError(DomainException):
    """Se lanza cuando una URL tiene formato inválido o no usa el protocolo adecuado."""
    pass


class FileTooLargeError(DomainException):
    """Se lanza cuando un archivo excede el tamaño máximo permitido."""
    pass


class BlockedDomainError(DomainException):
    """Se lanza cuando el dominio de la URL no está en la lista de permitidos."""
    pass


class ExtensionNotAllowedError(DomainException):
    """Se lanza cuando la extensión del archivo no está permitida por configuración."""
    pass


class EmptyExcelError(DomainException):
    """Se lanza cuando el archivo Excel no contiene filas procesables."""
    pass


class MissingUrlColumnError(DomainException):
    """Se lanza cuando el archivo Excel no tiene ninguna columna de URLs reconocida."""
    pass


class ReaderError(DomainException):
    """Se lanza cuando ocurre un error leyendo el archivo de Excel."""
    pass


class StorageError(DomainException):
    """Se lanza cuando ocurre un error al persistir o manipular el sistema de archivos."""
    pass
