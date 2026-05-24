# tests/unit/test_filename_resolver.py
from app.application.services.filename_resolver_service import FilenameResolverService

def test_resolve_from_content_disposition() -> None:
    resolver = FilenameResolverService()
    
    # 1. Cabecera estándar con comillas
    name = resolver.resolve(
        url="https://example.com/download?id=10",
        fila_excel=2,
        content_disposition='attachment; filename="reporte_ventas.xlsx"'
    )
    assert name == "reporte_ventas.xlsx"

    # 2. Cabecera UTF-8 codificada (RFC 5987)
    name_utf8 = resolver.resolve(
        url="https://example.com/download?id=11",
        fila_excel=3,
        content_disposition="attachment; filename*=utf-8''cotizaci%C3%B3n_limpia.pdf"
    )
    assert name_utf8 == "cotización_limpia.pdf"

def test_resolve_from_url_path() -> None:
    resolver = FilenameResolverService()
    
    # Nombre extraído del path
    name = resolver.resolve(
        url="https://example.com/documentos/imagen_paisaje.png",
        fila_excel=5
    )
    assert name == "imagen_paisaje.png"

def test_resolve_with_suggested_name() -> None:
    resolver = FilenameResolverService()
    
    # Usar nombre sugerido del Excel si la URL no lo tiene
    name = resolver.resolve(
        url="https://example.com/download?id=99",
        fila_excel=8,
        nombre_sugerido="Curriculum_Vitae"
    )
    # Debe adivinar la extensión de la URL si no está en el nombre sugerido
    assert name == "Curriculum_Vitae"

def test_resolve_sanitization() -> None:
    resolver = FilenameResolverService()
    
    # Limpieza de caracteres prohibidos en Windows/Linux: / \ : * ? " < > |
    name = resolver.resolve(
        url="https://example.com/download?id=1",
        fila_excel=10,
        content_disposition='attachment; filename="factura:2024*marzo?.pdf"'
    )
    assert name == "factura_2024_marzo_.pdf"

def test_resolve_extension_guessing() -> None:
    resolver = FilenameResolverService()
    
    # URL sin extensión en el path, adivinar mediante Content-Type
    name = resolver.resolve(
        url="https://example.com/download?id=50",
        fila_excel=12,
        content_type="application/pdf"
    )
    assert name == "archivo_fila_12.pdf"
