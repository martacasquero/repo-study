# 2. Pipelines de datos

## 2.1 Definición

Un pipeline es una secuencia **automatizada y repetible** de pasos que mueve datos desde las fuentes hasta un destino donde se consumen, transformándolos por el camino.

## 2.2 ETL vs ELT

| | ETL | ELT |
|---|---|---|
| Orden | Extraer → Transformar → Cargar | Extraer → Cargar → Transformar |
| Dónde se transforma | Fuera del destino (Python, Spark) | Dentro del warehouse (SQL, dbt) |
| Cuándo usarlo | Datos sensibles que hay que limpiar antes, destino con poca capacidad | Warehouses modernos, flexibilidad para retransformar |

## 2.3 Batch vs streaming

| | Batch | Streaming |
|---|---|---|
| Latencia | Minutos / horas / días | Segundos / milisegundos |
| Complejidad | Baja | Alta |
| Herramientas | Python, Spark, dbt, Airflow | Kafka, Flink, Spark Structured Streaming |
| Ejemplo | Informe diario de ventas | Detección de fraude en tiempo real |

Por defecto, **batch** salvo que el caso de uso exija baja latencia. *Micro-batch* es un punto intermedio.

## 2.4 Etapas de un pipeline

1. **Ingesta / extracción**
   - Fuentes: APIs, bases de datos, ficheros (CSV, JSON, Parquet), colas, scraping.
   - Modos: carga completa (*full load*) o incremental (por fecha, ID o CDC — *Change Data Capture*).
   - Guardar los datos **en bruto e inmutables** antes de tocarlos.
2. **Validación**
   - Esquema (columnas, tipos), nulos, rangos, unicidad, integridad referencial.
   - Decidir qué hacer con los errores: fallar, descartar o mandar a cuarentena.
3. **Transformación / limpieza**
   - Tipado, normalización de formatos (fechas, mayúsculas, unidades).
   - Deduplicación, tratamiento de nulos, joins, agregaciones.
   - Cálculo de columnas derivadas y reglas de negocio.
4. **Carga**
   - Al warehouse, lake, base de datos o feature store.
   - Estrategias: `append`, `overwrite`, `upsert/merge`.
5. **Consumo**
   - Dashboards, informes, APIs, modelos de ML.

## 2.5 Arquitectura medallón (lakehouse)

| Capa | También llamada | Contenido |
|------|-----------------|-----------|
| **Bronze** | raw / landing | Datos tal cual llegan, inmutables, con metadatos de ingesta |
| **Silver** | staging / clean | Limpios, tipados, deduplicados, validados |
| **Gold** | marts / serving | Modelados para el negocio (hechos y dimensiones, agregados, features) |

Equivalente en dbt: `staging` → `intermediate` → `marts`.

## 2.6 Principios de diseño

- **Idempotencia**: ejecutar el pipeline dos veces con la misma entrada produce el mismo resultado (sin duplicados). Se consigue con `MERGE`/`upsert`, sobrescribiendo particiones o con claves únicas.
- **Determinismo**: mismas entradas → mismas salidas; fijar semillas y versiones.
- **Atomicidad**: o se escribe todo o nada (transacciones, escribir en tabla temporal y renombrar).
- **Modularidad**: funciones pequeñas con una sola responsabilidad, fáciles de testear.
- **Configuración fuera del código**: rutas, credenciales y parámetros en YAML / variables de entorno. **Nunca** credenciales en el repo.
- **Reprocesable (backfill)**: poder relanzar para un rango de fechas pasado.
- **Observable**: logs, métricas y alertas en cada etapa.
- **Inmutabilidad del raw**: nunca modificar los datos de origen; siempre se puede reconstruir desde bronze.

## 2.7 Cargas incrementales

```sql
-- Patrón "high-water mark"
SELECT *
FROM origen
WHERE updated_at > (SELECT COALESCE(MAX(updated_at), '1900-01-01') FROM destino);
```

```sql
-- Upsert / MERGE
MERGE INTO destino d
USING staging s ON d.id = s.id
WHEN MATCHED THEN UPDATE SET valor = s.valor, updated_at = s.updated_at
WHEN NOT MATCHED THEN INSERT (id, valor, updated_at) VALUES (s.id, s.valor, s.updated_at);
```

## 2.8 Particionado y formatos

- Formatos columnares (**Parquet**, ORC) para analítica: compresión y lectura selectiva de columnas.
- Formatos de tabla con transacciones: **Delta Lake**, **Apache Iceberg**, Hudi.
- Particionar por columnas con las que se filtra a menudo (normalmente la fecha): `data/ventas/fecha=2026-12-11/`.
- Evitar demasiadas particiones pequeñas (*small files problem*).

## 2.9 Orquestación

El orquestador decide **qué** se ejecuta, **cuándo** y **en qué orden**, y gestiona reintentos y fallos.

- Conceptos: **DAG** (grafo de tareas sin ciclos), dependencias, *schedule* (cron), reintentos, *backfill*, sensores.
- Herramientas: **Airflow**, **Prefect**, **Dagster**, **Luigi**, GitHub Actions (para casos simples), Kubeflow/ZenML (ML).

```
extraer_api ─┐
             ├─► validar ─► transformar ─► cargar ─► notificar
extraer_db ──┘
```

## 2.10 Estructura de proyecto sugerida

```
proyecto/
├── config/
│   └── config.yaml
├── data/                 # en .gitignore
│   ├── raw/
│   ├── processed/
│   └── output/
├── src/
│   ├── extract.py
│   ├── validate.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py       # orquesta las etapas
├── sql/                  # DDL y transformaciones
├── tests/
├── notebooks/            # solo exploración
├── requirements.txt
├── Makefile / Dockerfile
└── README.md
```

## 2.11 Herramientas habituales por capa

| Capa | Herramientas |
|------|--------------|
| Ingesta | Python (requests, SQLAlchemy), Airbyte, Fivetran, Kafka |
| Almacenamiento | S3/GCS/ADLS, PostgreSQL, BigQuery, Snowflake, DuckDB |
| Procesamiento | pandas, Polars, Spark, SQL |
| Transformación SQL | dbt |
| Calidad | Great Expectations, Pandera, Pydantic, dbt tests, Soda |
| Orquestación | Airflow, Prefect, Dagster |
| Contenedores / CI | Docker, GitHub Actions |
