# 🚀 Descargador de Archivos desde Excel (Productividad & Automatización Empresarial)

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Software Architecture](https://img.shields.io/badge/Architecture-Clean%20%26%20SOLID-darkgreen.svg?style=for-the-badge)](https://en.wikipedia.org/wiki/Clean_Architecture)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Productivity Tool](https://img.shields.io/badge/Product-Enterprise%20Ready-orange.svg?style=for-the-badge)](https://github.com/Braulio2002/Descargador-de-archivos-desde-links-en-Excel)

Una robusta y elegante solución de grado empresarial para la automatización, descarga segura y procesamiento masivo de archivos corporativos a partir de hojas de cálculo de Excel en Windows, macOS y Linux. Este sistema permite a administradores, analistas de marketing, equipos de logística y TI descargar automáticamente miles de documentos adjuntos (facturas, contratos, reportes, imágenes y comprimidos) desde enlaces, garantizando consistencia, seguridad e integridad total en los sistemas de almacenamiento local.

Desarrollado bajo los rigurosos estándares de la **Arquitectura Limpia (Clean Architecture)** y los principios **SOLID**, el sistema destaca por su total desacoplamiento, inmunidad a colisiones de archivos y una robusta tolerancia a fallos transitorios de red.

---

## 📌 Índice
1. [✨ Características Destacadas](#-características-destacadas)
2. [📐 Diagrama de Flujo y Arquitectura](#-diagrama-de-flujo-y-arquitectura)
3. [📁 Estructura del Proyecto (Clean Architecture)](#-estructura-del-proyecto-clean-architecture)
4. [⚙️ Configuración del Sistema](#️-configuración-del-sistema)
5. [📦 Mapeo de Categorías por Extensión](#-mapeo-de-categorías-por-extensión)
6. [🚀 Guía de Instalación y Uso](#-guía-de-instalación-y-uso)
7. [📊 Ejemplo de Ejecución (CLI)](#-ejemplo-de-ejecución-cli)
8. [🛡️ Mecanismos de Robustez y Seguridad](#️-mecanismos-de-robustez-y-seguridad)
9. [📝 Licencia y Contribución](#-licencia-y-contribución)

---

## ✨ Características Destacadas

*   **📂 Detección Dinámica de Columnas**: Escanea de forma inteligente e insensible a mayúsculas y minúsculas columnas que contengan nombres como `url`, `URL`, `link`, `enlace` o `descarga` para capturar las tareas sin configuraciones complejas.
*   **🔒 Control en Caliente de Peso Máximo**: Evalúa el peso del archivo mediante peticiones optimizadas. En caso de que el servidor no retorne la cabecera `Content-Length`, cuenta progresivamente los bytes durante el streaming en RAM, deteniendo inmediatamente la descarga y eliminando los temporales si se exceden los **100 MB** configurados para prevenir saturaciones de disco.
*   **🧠 Algoritmo Anticolisiones Seguro**: Detecta si el archivo de destino propuesto ya existe física o lógicamente y le asigna un sufijo correlativo único de desambiguación de manera segura en sistemas Windows/Unix (ej. `nombre_1.ext`, `nombre_2.ext`) evitando cualquier pérdida por sobrescritura.
*   **⚡ Descarga Progresiva (Streaming Chunk-by-Chunk)**: Transfiere fragmentos de red de forma incremental (1 MB a la vez) lo que inmuniza la memoria RAM de tu computadora contra el bloqueo o congelación ante descargas masivas o archivos extremadamente grandes.
*   **📊 Generación de Reportes Premium Multipestaña**: Genera un archivo consolidado multipestaña (`reporte_descargas.xlsx`) que clasifica detalladamente las descargas exitosas, las fallidas (con códigos de error y causas) y un resumen ejecutivo estructurado con auto-ajuste de ancho de columnas automático.
*   **📟 Compatibilidad ASCII Universal**: logs y salidas en terminal diseñados libre de emojis y caracteres unicode complejos para asegurar la legibilidad y evitar los temidos fallos de codificación (`UnicodeEncodeError`) en terminales Windows CMD heredadas.

---

## 📐 Diagrama de Flujo y Arquitectura

El flujo de control e inyección de dependencias implementado sigue este modelo limpio:

```mermaid
graph TD
    subgraph UI_Presentation [Capa de Presentación / UI]
        main[app/main.py: Entry Point] --> cli[cli.py: ConsolePresenter]
    end

    subgraph Core_Application [Capa de Aplicación / Use Cases & Services]
        usecase[download_files_from_excel_use_case.py: DownloadUseCase]
        val_srv[url_validator_service.py: UrlValidatorService]
        res_srv[filename_resolver_service.py: FilenameResolverService]
        rep_srv[download_report_service.py: DownloadReportService]
    end

    subgraph Core_Domain [Capa del Dominio / Ports & Models]
        models[entities/download_item.py & download_result.py]
        exceptions[exceptions/domain_exceptions.py]
        iface_rd[interfaces/excel_reader_interface.py]
        iface_dl[interfaces/file_downloader_interface.py]
        iface_st[interfaces/file_storage_interface.py]
        iface_ex[interfaces/report_exporter_interface.py]
    end

    subgraph Infrastructure_Adapters [Capa de Infraestructura / Adapters]
        adapter_rd[pandas_excel_reader.py: ExcelReader]
        adapter_dl[requests_file_downloader.py: RequestsDownloader]
        adapter_st[local_file_storage.py: LocalStorage]
        adapter_ex[excel_report_exporter.py: ExcelExporter]
    end

    cli -->|Manual Inject| adapter_rd
    cli -->|Manual Inject| adapter_dl
    cli -->|Manual Inject| adapter_st
    cli -->|Manual Inject| adapter_ex

    adapter_rd -.->|Implements| iface_rd
    adapter_dl -.->|Implements| iface_dl
    adapter_st -.->|Implements| iface_st
    adapter_ex -.->|Implements| iface_ex

    usecase -->|Depends on| iface_rd
    usecase -->|Depends on| iface_dl
    usecase -->|Depends on| iface_st
    usecase -->|Depends on| iface_ex
    usecase -->|Uses| val_srv
    usecase -->|Uses| res_srv
    usecase -->|Uses| rep_srv
```

---

## 📁 Estructura del Proyecto (Clean Architecture)

El código fuente está estrictamente dividido en capas aisladas que garantizan la modularidad y el desacoplamiento:

```text
├── app/
│    ├── __init__.py
│    ├── main.py                         # Punto de entrada (Composition Root) e inyector de dependencias
│    │
│    ├── config/
│    │    ├── __init__.py
│    │    └── settings.py                # Carga de variables de entorno y configs tipadas
│    │
│    ├── domain/                         # Capa de Dominio (Cero dependencias externas)
│    │    ├── __init__.py
│    │    ├── entities/
│    │    │    ├── __init__.py
│    │    │    ├── download_item.py      # Entidad de tarea a descargar
│    │    │    └── download_result.py     # Entidad del resultado e indicadores
│    │    │
│    │    ├── value_objects/
│    │    │    ├── __init__.py
│    │    │    ├── download_status.py     # Estados (PENDIENTE, EXITOSO, FALLIDO, OMITIDO)
│    │    │    └── file_extension.py      # Encapsula y valida extensiones permitidas
│    │    │
│    │    └── exceptions/
│    │         ├── __init__.py
│    │         └── domain_exceptions.py   # Excepciones de negocio tipadas
│    │
│    ├── application/                    # Capa de Aplicación (Casos de uso y contratos de Ports)
│    │    ├── __init__.py
│    │    ├── use_cases/
│    │    │    ├── __init__.py
│    │    │    └── download_files_from_excel_use_case.py # Coordinador del flujo principal
│    │    │
│    │    ├── services/
│    │    │    ├── __init__.py
│    │    │    ├── url_validator_service.py              # Validador de esquemas/protocolos
│    │    │    ├── filename_resolver_service.py          # Selector y extractor de nombres de archivos
│    │    │    └── download_report_service.py            # Compilador de estadísticas y reportes
│    │    │
│    │    └── interfaces/                # Interfaces abstractas de contrato (Ports)
│    │         ├── __init__.py
│    │         ├── excel_reader_interface.py
│    │         ├── file_downloader_interface.py
│    │         ├── file_storage_interface.py
│    │         └── report_exporter_interface.py
│    │
│    ├── infrastructure/                 # Capa de Infraestructura (Adaptadores técnicos de bajo nivel)
│    │    ├── __init__.py
│    │    ├── readers/
│    │    │    ├── __init__.py
│    │    │    └── pandas_excel_reader.py # Lector de Excel/CSV implementado con Pandas
│    │    │
│    │    ├── downloaders/
│    │    │    ├── __init__.py
│    │    │    └── requests_file_downloader.py # Descargador de archivos robusto con Requests
│    │    │
│    │    ├── exporters/
│    │    │    ├── __init__.py
│    │    │    └── excel_report_exporter.py    # Generador de reportes multi-hoja con Pandas y Openpyxl
│    │    │
│    │    └── filesystem/
│    │         ├── __init__.py
│    │         ├── local_file_storage.py  # Guardado local y control de colisiones en disco
│    │         └── local_file_finder.py   # Localizador dinámico de plantillas en entrada
│    │
│    ├── presentation/
│    │    ├── __init__.py
│    │    └── cli.py                      # Interfaz visual de terminal, formato de logs y banner
│    │
│    └── shared/                         # Capa Compartida (Utilidades puras globales)
│         ├── __init__.py
│         ├── logger.py                  # Logger centralizado consola/archivo
│         ├── constants.py               # Listas de extensiones y constantes globales
│         └── filename_utils.py          # Saneamiento de caracteres inválidos de archivos
│
├── tests/                               # Suite completa de Pruebas de Software
│    ├── __init__.py
│    ├── unit/                           # Pruebas unitarias de servicios críticos
│    │    ├── __init__.py
│    │    ├── test_url_validator.py
│    │    ├── test_filename_resolver.py
│    │    └── test_download_report_service.py
│    └── integration/                    # Pruebas de integración extremo a extremo
│         ├── __init__.py
│         └── test_download_files_flow.py
│
├── datos_entrada/                       # Carpeta por defecto para colocar el Excel
├── datos_salida/                        # Carpeta donde se guardan las descargas y el reporte
├── requirements.txt                     # Dependencias
├── pyproject.toml                       # Ajustes para pruebas (pytest)
└── README.md                            # Manual técnico y de distribución profesional
```

---

## ⚙️ Configuración del Sistema

La clase **`Settings`** en `app/config/settings.py` centraliza la carga y validación de variables de entorno de la aplicación. Puedes editarlas directamente o configurarlas en tu sistema:

| Parámetro / Env | Tipo | Descripción | Ejemplo / Valor |
| :--- | :--- | :--- | :--- |
| `DOWNLOADER_INPUT_DIR` | `str` | Ubicación de la carpeta de entrada de excels | `"datos_entrada"` |
| `DOWNLOADER_OUTPUT_DIR` | `str` | Ubicación de la carpeta de destino de descargas | `"datos_salida"` |
| `DOWNLOADER_REPORT_FILENAME` | `str` | Nombre del libro Excel del reporte consolidado | `"reporte_descargas.xlsx"` |
| `DOWNLOADER_MAX_FILE_SIZE_MB` | `int` | Límite máximo de tamaño por archivo individual | `100` (100 MB) |
| `DOWNLOADER_TIMEOUT` | `int` | Tiempo de espera límite para solicitudes HTTP (segundos) | `30` (30 segundos) |
| `DOWNLOADER_MAX_RETRIES` | `int` | Cantidad de reintentos con backoff ante fallos de red | `3` (3 intentos) |
| `DOWNLOADER_ALLOWED_DOMAINS` | `str` | Dominios permitidos (Vacío para permitir todos) | `"dropbox.com,googleapis.com"` |
| `DOWNLOADER_ALLOWED_EXTENSIONS`| `str` | Filtro estricto de extensiones (Vacío para defaults) | `".pdf,.docx,.xlsx,.png"` |

---

## 📦 Mapeo de Categorías por Extensión

El sistema restringe por defecto las descargas únicamente a extensiones seguras para evitar malware, clasificadas bajo las siguientes constantes de negocio:

| Categoría | Extensiones Soportadas por Defecto |
| :--- | :--- |
| **PDF** | `.pdf` |
| **Word** | `.doc`, `.docx` |
| **Excel** | `.xls`, `.xlsx`, `.csv` |
| **Imagen** | `.jpg`, `.jpeg`, `.png`, `.webp` |
| **Comprimido** | `.zip`, `.rar`, `.7z` |
| **Texto** | `.txt` |
| **Otro** | configurable mediante `DOWNLOADER_ALLOWED_EXTENSIONS` |

---

## 🚀 Guía de Instalación y Uso

### 1. Clonar el repositorio
```bash
git clone https://github.com/Braulio2002/Descargador-de-archivos-desde-links-en-Excel.git
cd Descargador-de-archivos-desde-links-en-Excel
```

### 2. Crear y activar el entorno virtual
*   **En Windows:**
    ```powershell
    python -m venv venv
    venv\Scripts\activate
    ```
*   **En Linux/macOS:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

### 3. Instalar las dependencias
```bash
pip install -r requirements.txt
```

### 4. Preparar la plantilla
Coloca un archivo Excel (`.xlsx`, `.xls`) o CSV que contenga tus enlaces de descarga en la carpeta `datos_entrada/` (si no existe, se creará de forma automática). Asegúrate de tener al menos una columna con un nombre descriptivo (ej: `url`, `link`, `enlace`, etc.).

### 5. Ejecutar la herramienta
Lanza el sistema en la terminal:
```bash
python -m app.main
```

---

## 📊 Ejemplo de Ejecución (CLI)

Al ejecutar la aplicación, se desplegará una consola limpia con información del progreso e hitos clave:

```text
======================================================================
  DESCARGADOR DE ARCHIVOS DESDE EXCEL - CAPA LIMPIA v1.0
======================================================================
  * Capa Limpia & SOLID
  * Control de seguridad de tamaño y extensiones
  * Gestión inteligente de nombres y duplicados
  * Reportes consolidados multipestaña
======================================================================

14:27:32 | INFO     | ==========================================
14:27:32 | INFO     | INICIANDO PROCESADOR DE LINKS DESDE EXCEL
14:27:32 | INFO     | ==========================================
14:27:32 | INFO     | Buscando archivo Excel en datos_entrada...
14:27:32 | INFO     | Archivo Excel/CSV detectado en 'datos_entrada': 'enlaces.xlsx'
14:27:32 | INFO     | Leyendo URLs desde Excel: 'enlaces.xlsx'...
14:27:32 | INFO     | Columna de URLs detectada: 'link'
14:27:32 | INFO     | Columna de nombres sugeridos detectada: 'nombre'
14:27:32 | INFO     | Lectura del Excel completada. URLs unicas encontradas: 3. Duplicados omitidos: 1.
14:27:32 | INFO     | URLs unicas encontradas para procesar: 3
14:27:32 | INFO     | Iniciando validacion y descarga de archivos...
14:27:32 | INFO     | ------------------------------------------
14:27:32 | INFO     | Procesando fila 2 | URL: https://example.com/documento.pdf
14:27:32 | INFO     | Iniciando intento 1/3 para: https://example.com/documento.pdf
14:27:32 | INFO     | Guardando archivo en: datos_salida/documento.pdf
14:27:32 | INFO     | Descarga exitosa de 'documento.pdf' (1420.55 KB)
14:27:32 | INFO     | ------------------------------------------
14:27:32 | INFO     | Procesando fila 3 | URL: https://example.com/imagen.png
14:27:32 | INFO     | Iniciando intento 1/3 para: https://example.com/imagen.png
14:27:32 | INFO     | Guardando archivo en: datos_salida/imagen.png
14:27:32 | INFO     | Descarga exitosa de 'imagen.png' (2048.12 KB)
14:27:32 | INFO     | ------------------------------------------
14:27:32 | INFO     | Procesando fila 5 | URL: https://example.com/download?id=12
14:27:32 | INFO     | Iniciando intento 1/3 para: https://example.com/download?id=12
14:27:32 | INFO     | Guardando archivo en: datos_salida/ReporteFinal.xlsx
14:27:32 | INFO     | Descarga exitosa de 'ReporteFinal.xlsx' (512.40 KB)
14:27:32 | INFO     | ------------------------------------------
14:27:32 | INFO     | Generando reporte de descargas...
14:27:32 | INFO     | Generando hojas de reporte Excel en: datos_salida/reporte_descargas.xlsx
14:27:32 | INFO     | Reporte de descargas generado correctamente en: 'reporte_descargas.xlsx'
14:27:32 | INFO     | Proceso finalizado con exito.
14:27:32 | INFO     | ==========================================

======================================================
                RESUMEN DE PROCESAMIENTO                
======================================================
  Total URLs encontradas:        4
  Total URLs validas:            3
  Total URLs invalidas/bloqueadas: 0
  Descargas exitosas:            3
  Descargas fallidas:            0
  Duplicados logicos omitidos:   1
------------------------------------------------------
  Reporte final generado en:
  --> datos_salida/reporte_descargas.xlsx
======================================================
14:27:32 | INFO     | El script finalizo su procesamiento de forma correcta.
```

---

## 🛡️ Mecanismos de Robustez y Seguridad

1.  **Tolerancia Transaccional a Fallos**: Las descargas físicas se ejecutan de manera aislada archivo por archivo. Si un enlace particular arroja un error (ej. HTTP 404, error de permisos, timeout o caída del host), el script registra el fallo y **continúa procesando las URLs restantes**, garantizando la continuidad del lote.
2.  **Inmunidad a Desbordamiento de RAM (Memory Safeguard)**: Al integrar `stream=True` y descargas segmentadas en bloques de 1 MB, el programa nunca carga archivos completos en la memoria de la computadora. Esto permite procesar archivos de cientos de megabytes en equipos de bajos recursos.
3.  **Complejidad Cognitiva Mínima (Calidad de Código)**: Todos los componentes críticos del software (como el caso de uso central, el selector de nombres y los exportadores) fueron refactorizados meticulosamente. Ninguna función supera una **complejidad cognitiva de 12** (el límite permitido de la herramienta de análisis estático es 15), disminuyendo drásticamente la aparición de regresiones y bugs de software.
4.  **No Ejecución Local (Security Sandbox)**: Los archivos de entrada son descargados a disco y almacenados, pero **nunca son abiertos ni ejecutados automáticamente** para resguardar la seguridad de la computadora en caso de descargas accidentales de scripts o ejecutables no deseados.

---

## 📝 Licencia y Contribución

Este proyecto se distribuye bajo la licencia **MIT**. Si deseas contribuir a este desarrollo:
1.  Realiza un Fork del repositorio.
2.  Crea una rama para tu feature (`git checkout -b feature/NuevaFuncionalidad`).
3.  Haz un Commit de tus cambios (`git commit -m 'feat: Add nueva funcionalidad'`).
4.  Realiza un Push a tu rama (`git push origin feature/NuevaFuncionalidad`).
5.  Abre un Pull Request.
