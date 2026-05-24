# tests/unit/test_download_report_service.py
from app.application.services.download_report_service import DownloadReportService
from app.domain.entities.download_result import DownloadResult

def test_calculate_statistics_correctly() -> None:
    service = DownloadReportService()
    
    # Simular una serie de resultados
    results = [
        # Exitosos
        DownloadResult.success("https://ex1.com/a.pdf", "a.pdf", "datos_salida/a.pdf", 5000),
        DownloadResult.success("https://ex2.com/b.xlsx", "b.xlsx", "datos_salida/b.xlsx", 10000),
        
        # Fallidos por red
        DownloadResult.failed("https://ex3.com/c.zip", "Error de timeout"),
        
        # Omitido por extensión no permitida
        DownloadResult.skipped("https://ex4.com/d.exe", "Omitido: Extensión '.exe' no permitida"),
        
        # Invalidada por dominio bloqueado
        DownloadResult.skipped("https://blocked.site/img.jpg", "El dominio 'blocked.site' no está en la lista"),
    ]

    stats = service.calculate_statistics(results, total_duplicates_omitted=2)

    # Validar resultados numéricos
    assert stats["total_urls_encontradas"] == 7  # 5 resultados + 2 duplicados
    assert stats["total_urls_validas"] == 4       # Todas menos el dominio bloqueado
    assert stats["total_urls_invalidas"] == 1     # El link con blocked.site en el dominio
    assert stats["total_descargas_exitosas"] == 2
    assert stats["total_descargas_fallidas"] == 1
    assert stats["total_duplicados_omitidos"] == 2
    assert "fecha_procesamiento" in stats
