# app/infrastructure/readers/pandas_excel_reader.py
import pandas as pd
from pathlib import Path
from typing import List, Set, Tuple, Optional
from app.application.interfaces.excel_reader_interface import ExcelReaderInterface
from app.domain.entities.download_item import DownloadItem
from app.domain.exceptions.domain_exceptions import ReaderError, MissingUrlColumnError, EmptyExcelError
from app.shared.constants import EXPECTED_URL_COLUMNS
from app.shared.logger import logger

class PandasExcelReader(ExcelReaderInterface):

    def __init__(self) -> None:
        # Hacemos público el total de duplicados omitidos en la última lectura para consulta del Caso de Uso
        self.total_duplicates_omitted = 0

    def read_urls(self, file_path: Path) -> List[DownloadItem]:
        """
        Lee un archivo Excel (.xlsx, .xls) o CSV y retorna una lista de DownloadItem.
        """
        self.total_duplicates_omitted = 0

        # 1. Cargar el DataFrame (desacoplado)
        df = self._load_dataframe(file_path)

        # 2. Detectar columnas dinámicamente (desacoplado)
        url_col, suggested_col = self._detect_columns(df)

        logger.info(f"Columna de URLs detectada: '{url_col}'")
        if suggested_col:
            logger.info(f"Columna de nombres sugeridos detectada: '{suggested_col}'")

        # 3. Parsear filas e identificar duplicados (desacoplado)
        download_items = self._parse_rows(df, url_col, suggested_col, file_path.name)

        if not download_items:
            raise EmptyExcelError("No se encontraron filas con URLs válidas para descargar.")

        logger.info(
            f"Lectura del Excel completada. "
            f"URLs únicas encontradas: {len(download_items)}. "
            f"Duplicados omitidos: {self.total_duplicates_omitted}."
        )
        return download_items

    def _load_dataframe(self, file_path: Path) -> pd.DataFrame:
        """
        Verifica y carga el archivo Excel o CSV usando la librería pandas.
        """
        if not file_path.exists():
            raise ReaderError(f"El archivo especificado no existe: {file_path}")

        ext = file_path.suffix.lower()
        try:
            if ext == ".csv":
                df = pd.read_csv(file_path)
            elif ext in {".xlsx", ".xls"}:
                df = pd.read_excel(file_path)
            else:
                raise ReaderError(f"Formato de archivo no soportado: {ext}")
        except Exception as e:
            raise ReaderError(f"Error al leer el archivo Excel/CSV: {str(e)}")

        if df.empty:
            raise EmptyExcelError(f"El archivo Excel/CSV está vacío: {file_path.name}")
            
        return df

    def _detect_columns(self, df: pd.DataFrame) -> Tuple[str, Optional[str]]:
        """
        Detecta dinámicamente las columnas de URL y nombre sugerido.
        """
        # Normalizar los nombres de columnas a minúsculas y quitar espacios para detección dinámica
        normalized_cols = {str(col).strip().lower(): col for col in df.columns}
        
        # Encontrar la columna de URLs
        url_col_orig = None
        for col_name in EXPECTED_URL_COLUMNS:
            if col_name in normalized_cols:
                url_col_orig = normalized_cols[col_name]
                break

        if not url_col_orig:
            raise MissingUrlColumnError(
                f"No se encontró ninguna columna de URLs válida en el Excel.\n"
                f"Las columnas esperadas son: {', '.join(EXPECTED_URL_COLUMNS)}\n"
                f"Columnas encontradas en el archivo: {', '.join(df.columns)}"
            )

        # Encontrar opcionalmente una columna de nombres sugeridos de archivo
        suggested_name_col_orig = None
        suggested_keywords = ["nombre", "filename", "nombre_archivo", "sugerido", "archivo"]
        for kw in suggested_keywords:
            if kw in normalized_cols and normalized_cols[kw] != url_col_orig:
                suggested_name_col_orig = normalized_cols[kw]
                break

        return url_col_orig, suggested_name_col_orig

    def _parse_rows(
        self,
        df: pd.DataFrame,
        url_col: str,
        suggested_col: Optional[str],
        file_name: str
    ) -> List[DownloadItem]:
        """
        Procesa y extrae la lista de entidades DownloadItem del DataFrame.
        """
        download_items: List[DownloadItem] = []
        seen_urls: Set[str] = set()

        for index, row in df.iterrows():
            fila_excel = int(index) + 2  # Convertir a 1-indexed y sumar la fila de cabecera
            raw_url = row[url_col]

            # Omitir filas vacías
            if pd.isna(raw_url) or not str(raw_url).strip():
                continue

            url = str(raw_url).strip()

            # Manejar duplicados lógicos
            if url in seen_urls:
                self.total_duplicates_omitted += 1
                continue

            seen_urls.add(url)
            nombre_sugerido = self._extract_suggested_name(row, suggested_col)

            item = DownloadItem(
                url=url,
                fila_excel=fila_excel,
                nombre_sugerido=nombre_sugerido,
                archivo_origen_excel=file_name
            )
            download_items.append(item)

        return download_items

    def _extract_suggested_name(self, row: pd.Series, suggested_col: Optional[str]) -> Optional[str]:
        """Extrae de forma segura el valor de la celda de nombre sugerido."""
        if not suggested_col:
            return None
            
        raw_suggested = row[suggested_col]
        if pd.isna(raw_suggested) or not str(raw_suggested).strip():
            return None
            
        return str(raw_suggested).strip()
