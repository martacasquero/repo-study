# Apuntes: modelo de datos y pipelines

Apuntes generales y plantillas reutilizables para diseñar un **modelo de datos** y construir un **pipeline** (de datos y de ML) en cualquier proyecto.

## Índice

| # | Archivo | Contenido |
|---|---------|-----------|
| 1 | [01_modelado_datos.md](01_modelado_datos.md) | Niveles de modelado, entidades/relaciones, claves, normalización, modelado dimensional (hechos/dimensiones), SCD |
| 2 | [02_pipelines_datos.md](02_pipelines_datos.md) | ETL vs ELT, batch vs streaming, etapas, arquitectura medallón, idempotencia, cargas incrementales, orquestación |
| 3 | [03_calidad_y_testing.md](03_calidad_y_testing.md) | Validación de esquemas, reglas de calidad, tests, monitorización y logging |
| 4 | [04_pipeline_ml.md](04_pipeline_ml.md) | Pipeline de ML de punta a punta: features, entrenamiento, evaluación, registro, despliegue, reentrenamiento + **catálogo de métricas** (generales y por tipo de problema) |
| 5 | [05_checklist.md](05_checklist.md) | Checklist paso a paso para arrancar cualquier proyecto |
| 6 | [06_tecnologias.md](06_tecnologias.md) | Tecnologías clave: Kafka, Spark, Flink, dbt, Airflow, warehouses, lakehouse, MLOps, Docker/Kubernetes |
| 7 | [07_diagramas_mermaid.md](07_diagramas_mermaid.md) | **Diagramas Mermaid editables**: pipeline general, ETL, ELT, streaming, ML, DAG, secuencia y modelo ER |
| 8 | [08_guia_resolver_caso.md](08_guia_resolver_caso.md) | **Guía paso a paso para resolver un caso**: requisitos → modelo → arquitectura → pipeline → ML → tecnologías, con plantilla de respuesta y ejemplo |
| 9 | [09_pistas_enunciado.md](09_pistas_enunciado.md) | **Qué frase del enunciado activa cada bloque** del diagrama y del modelo de datos |
| — | [plantillas/](plantillas/) | Esqueletos de código: pipeline en Python, config YAML, esquema SQL en estrella, validación |

## Flujo de trabajo recomendado

```
Requisitos ──► Modelo conceptual ──► Modelo lógico ──► Modelo físico
                                                         │
        ┌────────────────────────────────────────────────┘
        ▼
  Ingesta ──► Validación ──► Transformación ──► Carga ──► Consumo (BI / ML)
        ▲                                                     │
        └──────────── Orquestación + Monitorización ◄─────────┘
```

## Cómo usar las plantillas

```bash
cd plantillas
pip install -r requirements.txt
python pipeline_template.py --config config.yaml
```
