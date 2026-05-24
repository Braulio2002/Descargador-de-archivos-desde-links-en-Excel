# tests/integration/test_download_files_flow.py
import os
import shutil
from pathlib import Path
from unittest.mock import MagicMock, patch
import pandas as pd
import pytest
from app.config.settings import Settings
from app.application.use_cases.download_files_from_excel_use_case import DownloadFilesFromExcelUseCase
from app.infrastructure.readers.pandas_excel_reader import PandasExcelReader
from app.infrastructure.downloaders.requests_file_downloader import RequestsFileDownloader
from app.infrastructure.filesystem.local_file_storage import LocalFileStorage
from app.infrastructure.exporters.excel_report_exporter import ExcelReportExporter
from app.domain.value_objects.download_status import DownloadStatus

@pytest.fixture
def temp_workspace(tmp_path: Path):
    """Crea una estructura de directorios temporal para la prueba."""
    input_dir = tmp_path / "datos_entrada"
    output_dir = tmp_path / "datos_salida"
    input_dir.mkdir()
    output_dir.mkdir()
    
    yield input_dir, output_dir

def test_full_download_flow(temp_workspace) -> None:
    input_dir, output_dir = temp_workspace
    
    # 1. Crear un archivo Excel de prueba real en datos_entrada
    excel_path = input_dir / "enlaces_prueba.xlsx"
    df_data = {
        "link": [
            "https://servidor-prueba.com/documento.pdf",
            "https://servidor-prueba.com/imagen.png",
            "https://servidor-prueba.com/documento.pdf",  # Duplicado lógico
            "https://servidor-prueba.com/download?id=12"  # Sin extensión en path
        ],
        "nombre": [
            "ManualUsuario",
            "FotoPerfil",
            "ManualUsuario",
            "ReporteFinal"
        ]
    }
    df = pd.DataFrame(df_data)
    df.to_excel(excel_path, index=False)

    # 2. Configurar mocks para la descarga HTTP
    mock_response_pdf = MagicMock()
    mock_response_pdf.status_code = 200
    mock_response_pdf.headers = {
        "Content-Length": "1024",
        "Content-Type": "application/pdf"
    }
    mock_response_pdf.iter_content.return_value = [b"PDF BINARY DATA CHUNK"]

    mock_response_png = MagicMock()
    mock_response_png.status_code = 200
    mock_response_png.headers = {
        "Content-Length": "2048",
        "Content-Type": "image/png"
    }
    mock_response_png.iter_content.return_value = [b"PNG IMAGE DATA CHUNK"]

    mock_response_generic = MagicMock()
    mock_response_generic.status_code = 200
    mock_response_generic.headers = {
        "Content-Length": "512",
        "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    mock_response_generic.iter_content.return_value = [b"EXCEL BINARY DATA CHUNK"]

    def requests_get_side_effect(url, **kwargs):
        if "documento.pdf" in url:
            return mock_response_pdf
        elif "imagen.png" in url:
            return mock_response_png
        else:
            return mock_response_generic

    # 3. Configurar Settings para usar las carpetas temporales
    settings = Settings()
    settings.INPUT_DIR = input_dir
    settings.OUTPUT_DIR = output_dir

    # 4. Inyectar dependencias y ejecutar
    reader = PandasExcelReader()
    downloader = RequestsFileDownloader()
    storage = LocalFileStorage(
        input_dir_name=str(input_dir),
        output_dir_name=str(output_dir)
    )
    exporter = ExcelReportExporter()

    use_case = DownloadFilesFromExcelUseCase(
        reader=reader,
        downloader=downloader,
        storage=storage,
        exporter=exporter,
        settings=settings
    )

    # Mockear peticiones HTTP mediante patch en requests.get
    with patch("requests.get", side_effect=requests_get_side_effect) as mock_get:
        stats = use_case.execute()

        # Validar llamadas HTTP realizadas (3 únicas, 1 duplicada omitida en lectura)
        assert mock_get.call_count == 3

        # Validar estadísticas del caso de uso
        assert stats["total_urls_encontradas"] == 4
        assert stats["total_urls_validas"] == 3
        assert stats["total_urls_invalidas"] == 0
        assert stats["total_descargas_exitosas"] == 3
        assert stats["total_duplicados_omitidos"] == 1

        # Validar archivos físicos descargados en datos_salida
        # URL 1: https://servidor-prueba.com/documento.pdf
        assert (output_dir / "documento.pdf").exists()
        
        # URL 2: https://servidor-prueba.com/imagen.png
        assert (output_dir / "imagen.png").exists()
        
        # URL 4: https://servidor-prueba.com/download?id=12 (Nombre: ReporteFinal, Tipo: xlsx)
        assert (output_dir / "ReporteFinal.xlsx").exists()

        # Validar reporte final Excel
        reporte_path = Path(stats["report_path"])
        assert reporte_path.exists()
        assert reporte_path.name == "reporte_descargas.xlsx"

        # Leer reporte generado para comprobar estructura multipestaña
        with pd.ExcelFile(reporte_path) as xls:
            sheet_names = xls.sheet_names
            assert "Descargas" in sheet_names
            assert "Exitosas" in sheet_names
            assert "Fallidas" in sheet_names
            assert "Resumen" in sheet_names

            # Comprobar hoja Resumen
            df_res = pd.read_excel(xls, "Resumen")
            assert df_res.loc[0, "total_descargas_exitosas"] == 3
            assert df_res.loc[0, "total_duplicados_omitidos"] == 1

            # Comprobar hoja Exitosas
            df_ok = pd.read_excel(xls, "Exitosas")
            assert len(df_ok) == 3
            assert "documento.pdf" in df_ok["nombre_archivo"].values
            assert "imagen.png" in df_ok["nombre_archivo"].values

    # 5. Ejecución secundaria: Comprobar la no-sobrescritura y auto-incremento
    with patch("requests.get", side_effect=requests_get_side_effect):
        # Ejecutar de nuevo con las mismas URLs para forzar colisiones
        use_case.execute()
        
        # Debe haber creado versiones incrementadas
        assert (output_dir / "documento_1.pdf").exists()
        assert (output_dir / "imagen_1.png").exists()
        assert (output_dir / "ReporteFinal_1.xlsx").exists()
        # Y un nuevo reporte con sufijo incremental
        assert (output_dir / "reporte_descargas_1.xlsx").exists()
