# 6. Tecnologías clave del ecosistema de datos

Resumen de las herramientas más usadas: qué son, para qué sirven y cuándo elegirlas.

## 6.1 Mapa general

```
 FUENTES        INGESTA / MENSAJERÍA     PROCESAMIENTO         ALMACENAMIENTO          CONSUMO
 APIs, BBDD ──► Kafka, Airbyte, NiFi ──► Spark, Flink, dbt ──► Lake / Warehouse ──► BI, ML, APIs
                         ▲                                                            │
                         └──────── Orquestación (Airflow) + Contenedores (Docker/K8s) ┘
```

## 6.2 Mensajería y streaming

### Apache Kafka
Plataforma distribuida de **streaming de eventos**: un log de mensajes persistente, particionado y replicado.

| Concepto | Qué es |
|----------|--------|
| **Topic** | Categoría o canal de mensajes (p. ej. `pedidos`) |
| **Partición** | Trozo de un topic; permite paralelismo. El orden solo se garantiza dentro de una partición |
| **Offset** | Posición de un mensaje dentro de la partición |
| **Producer** | Escribe mensajes en un topic |
| **Consumer** | Lee mensajes de un topic |
| **Consumer group** | Varios consumers que se reparten las particiones; cada mensaje lo procesa uno del grupo |
| **Broker** | Servidor de Kafka; un **cluster** tiene varios |
| **Replicación** | Copias de cada partición en varios brokers para tolerar fallos |
| **Retención** | Los mensajes se guardan un tiempo configurable, aunque ya se hayan leído (se pueden releer) |

- Garantías de entrega: *at-most-once*, *at-least-once* (por defecto) y *exactly-once* (con transacciones e idempotencia).
- Ecosistema: **Kafka Connect** (conectores a BBDD/ficheros), **Kafka Streams** / **ksqlDB** (procesar en el propio Kafka), **Schema Registry** (esquemas Avro/Protobuf/JSON).
- Cuándo usarlo: eventos en tiempo real, desacoplar sistemas, CDC, logs, IoT.

```python
# pip install kafka-python
from kafka import KafkaProducer, KafkaConsumer
import json

producer = KafkaProducer(bootstrap_servers="localhost:9092",
                         value_serializer=lambda v: json.dumps(v).encode())
producer.send("pedidos", {"id": 1, "importe": 120.5})

consumer = KafkaConsumer("pedidos", bootstrap_servers="localhost:9092",
                         group_id="grupo_etl", auto_offset_reset="earliest",
                         value_deserializer=lambda m: json.loads(m))
for msg in consumer:
    print(msg.partition, msg.offset, msg.value)
```

### Alternativas
- **RabbitMQ**: cola de mensajes clásica; los mensajes se borran al consumirse. Ideal para tareas/colas de trabajo.
- **Apache Pulsar**: similar a Kafka, separa almacenamiento y cómputo.
- Gestionados en la nube: **AWS Kinesis**, **Google Pub/Sub**, **Azure Event Hubs**.

## 6.3 Procesamiento

### Apache Spark
Motor de procesamiento **distribuido en memoria** para grandes volúmenes.
- APIs: DataFrames / Spark SQL, PySpark, MLlib (ML), Structured Streaming.
- Conceptos: *driver* y *executors*, **transformaciones perezosas** (*lazy*) que solo se ejecutan con una **acción** (`count`, `write`), particiones, *shuffle* (costoso).
- Cuándo: datos que no caben en una máquina, ETL masivo.

```python
from pyspark.sql import SparkSession, functions as F
spark = SparkSession.builder.appName("etl").getOrCreate()
df = spark.read.parquet("s3://bucket/ventas/")
(df.filter(F.col("importe") > 0)
   .groupBy("fecha").agg(F.sum("importe").alias("total"))
   .write.mode("overwrite").partitionBy("fecha").parquet("s3://bucket/gold/ventas_dia/"))
```

### Apache Flink
Procesamiento de **streaming nativo** con estado, baja latencia y semántica *exactly-once*. Se suele combinar con Kafka.

### Otros
- **pandas**: datos que caben en memoria; análisis y prototipos.
- **Polars**: como pandas pero mucho más rápido (Rust, multihilo, lazy).
- **DuckDB**: base de datos analítica embebida; SQL rápido sobre Parquet/CSV en local.
- **Dask / Ray**: paralelizar Python en varias máquinas.

## 6.4 Transformación SQL

### dbt (data build tool)
Transforma datos **dentro del warehouse** con SQL versionado (la "T" de ELT).
- Modelos = ficheros `.sql` con `SELECT`; dbt crea tablas/vistas.
- `ref()` para dependencias → genera el DAG automáticamente.
- Tests (`unique`, `not_null`, `relationships`, `accepted_values`), documentación y linaje.
- Materializaciones: `view`, `table`, `incremental`, `ephemeral`.

## 6.5 Orquestación

| Herramienta | Características |
|-------------|-----------------|
| **Apache Airflow** | Estándar de facto. DAGs en Python, operadores, scheduler, UI, reintentos, backfill |
| **Prefect** | Más "pythónico", flujos dinámicos, fácil de empezar |
| **Dagster** | Orientado a *assets* (datos), tipado, buen testing |
| **Kubeflow Pipelines** | Pipelines de ML sobre Kubernetes |

```python
# Airflow
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

with DAG("etl_ventas", start_date=datetime(2026, 1, 1),
         schedule="@daily", catchup=False) as dag:
    extraer = PythonOperator(task_id="extraer", python_callable=lambda: ...)
    transformar = PythonOperator(task_id="transformar", python_callable=lambda: ...)
    cargar = PythonOperator(task_id="cargar", python_callable=lambda: ...)
    extraer >> transformar >> cargar
```

## 6.6 Almacenamiento

| Tipo | Ejemplos | Uso |
|------|----------|-----|
| **Relacional (OLTP)** | PostgreSQL, MySQL, SQL Server | Aplicaciones transaccionales |
| **Data Warehouse (OLAP)** | Snowflake, BigQuery, Redshift, Synapse | Analítica SQL a escala |
| **Data Lake** | S3, GCS, ADLS, HDFS | Guardar todo en bruto y barato (ficheros) |
| **Lakehouse / formatos de tabla** | Delta Lake, Apache Iceberg, Hudi, Databricks | Lake + transacciones ACID, *time travel*, esquemas |
| **NoSQL documental** | MongoDB, Couchbase | Esquema flexible (JSON) |
| **Clave-valor / caché** | Redis, DynamoDB | Lecturas muy rápidas, sesiones, features online |
| **Columnar ancho** | Cassandra, HBase | Escrituras masivas, series temporales |
| **Búsqueda** | Elasticsearch, OpenSearch | Texto completo, logs |
| **Vectorial** | Pinecone, Weaviate, pgvector, FAISS | Embeddings, búsqueda semántica, RAG |

Formatos de fichero: **Parquet** (columnar, analítica), **Avro** (filas, con esquema, típico en Kafka), **ORC**, JSON, CSV.

## 6.7 Ingesta e integración
- **Airbyte**, **Fivetran**, **Stitch**: conectores ya hechos de fuentes (SaaS, BBDD) al warehouse.
- **Debezium**: CDC (captura de cambios) de bases de datos hacia Kafka.
- **Apache NiFi**: flujos de datos visuales.

## 6.8 Calidad y gobierno
- **Great Expectations**, **Soda**, **Pandera**, **dbt tests**: validación de datos.
- **OpenLineage / Marquez**, **DataHub**, **Amundsen**: catálogo y linaje.

## 6.9 MLOps
| Necesidad | Herramientas |
|-----------|-------------|
| Tracking de experimentos y registry | **MLflow**, Weights & Biases, Neptune |
| Versionado de datos | **DVC**, lakeFS, Delta time travel |
| Feature store | **Feast**, Tecton, Databricks Feature Store |
| Serving | **FastAPI**, BentoML, Seldon, KServe, TorchServe |
| Monitorización / drift | Evidently, WhyLabs, Prometheus + Grafana |
| Plataformas | SageMaker, Vertex AI, Azure ML, Databricks |

## 6.10 Infraestructura y DevOps
- **Docker**: empaquetar la aplicación con sus dependencias en una imagen reproducible.
- **Kubernetes**: orquestar contenedores (escalado, reinicio, despliegues).
- **CI/CD**: GitHub Actions, GitLab CI, Jenkins (tests y despliegue automáticos).
- **Infraestructura como código**: Terraform.
- **Monitorización**: Prometheus (métricas), Grafana (dashboards), ELK/Loki (logs).

## 6.11 ¿Qué elegir? Guía rápida

| Situación | Elección típica |
|-----------|----------------|
| Datos pequeños/medianos, proyecto académico | pandas/Polars + DuckDB/PostgreSQL + Prefect o cron |
| Analítica SQL en la nube | Fivetran/Airbyte → Snowflake/BigQuery → dbt → BI |
| Big data batch | Spark + Delta/Iceberg + Airflow |
| Tiempo real | Kafka + Flink / Spark Streaming |
| ML en producción | MLflow + FastAPI + Docker + monitorización de drift |
