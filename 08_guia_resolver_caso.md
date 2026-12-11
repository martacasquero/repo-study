# 8. Guía: cómo resolver un caso de principio a fin

Método general para cuando te dan un enunciado y tienes que diseñar el modelo de datos y el pipeline completo. Sigue los pasos en orden; cada uno usa el resultado del anterior.

```mermaid
flowchart LR
    P1[1 · Leer y extraer requisitos] --> P2[2 · Fuentes de datos]
    P2 --> P3[3 · Modelo de datos]
    P3 --> P4[4 · Decidir arquitectura]
    P4 --> P5[5 · Diseñar etapas]
    P5 --> P6[6 · Calidad]
    P6 --> P7{¿Hay ML?}
    P7 -->|sí| P8[7 · Pipeline de ML y métricas]
    P7 -->|no| P9[8 · Orquestación y monitorización]
    P8 --> P9
    P9 --> P10[9 · Tecnologías]
    P10 --> P11[10 · Diagrama y justificación]
```

---

## Paso 1 · Leer el enunciado y extraer los requisitos

Subraya y apunta en una tabla:

| Pregunta | Qué buscar en el texto | Ejemplo |
|----------|------------------------|---------|
| **Objetivo** | ¿Qué quieren conseguir? ¿Qué decisión se toma con los datos? | "Predecir abandono de clientes" |
| **Usuarios** | ¿Quién consume el resultado? | Analistas, app móvil, dirección |
| **Salida** | ¿Dashboard, informe, API, predicción, alerta? | Dashboard + API de scoring |
| **Frecuencia / latencia** | "Diario", "cada hora", "en tiempo real", "inmediato" | Diario → batch |
| **Volumen** | Nº de registros, GB/TB, crecimiento | 10 M filas/día |
| **Restricciones** | Coste, privacidad (RGPD), nube concreta, herramientas impuestas | Datos personales → anonimizar |

> Truco: las palabras del enunciado te dan las decisiones. "Tiempo real / eventos / sensores" → streaming. "Histórico / informes" → batch + warehouse. "Predecir / clasificar / recomendar" → ML.

## Paso 2 · Identificar las fuentes de datos

Para cada fuente, rellena:

| Fuente | Tipo | Formato | Frecuencia | Volumen | Cómo se extrae |
|--------|------|---------|------------|---------|----------------|
| Ej.: CRM | Base de datos | SQL | Cambia continuamente | Medio | Incremental por `updated_at` o CDC |
| Ej.: Web | Eventos | JSON | Tiempo real | Alto | Kafka |
| Ej.: Proveedor | Fichero | CSV | Diario | Bajo | Descarga programada |

Pregunta clave: ¿carga completa o incremental? (Incremental si el volumen es grande.)

## Paso 3 · Diseñar el modelo de datos

1. **Modelo conceptual**: lista las entidades (cliente, producto, pedido...) y sus relaciones (1:N, N:M).
2. **Elegir tipo de modelo**:
   - Sistema operativo/transaccional → normalizado (3FN).
   - Analítica / BI / ML → **dimensional (estrella)**.
3. Si es dimensional:
   1. Elegir el **proceso de negocio** (ventas, visitas, lecturas de sensor...).
   2. Declarar la **granularidad**: "una fila = ..." (lo más importante).
   3. Definir las **dimensiones** (quién, qué, dónde, cuándo). La de **fecha** casi siempre.
   4. Definir los **hechos/métricas** numéricas.
   5. Decidir el **historial** de dimensiones: SCD tipo 1 (sobrescribir) o tipo 2 (guardar historia).
4. **Modelo físico**: tipos de datos, PK/FK, claves subrogadas, índices, particionado (normalmente por fecha).
5. Dibuja el **diagrama ER** → plantilla 7.8.

## Paso 4 · Decidir la arquitectura

| Decisión | Opciones | Cómo elegir |
|----------|----------|-------------|
| Batch vs streaming | Batch / streaming / ambos (lambda) | Según la latencia del paso 1 |
| ETL vs ELT | Transformar antes o dentro del destino | ELT si hay warehouse moderno; ETL si hay que limpiar datos sensibles antes |
| Almacenamiento | Warehouse / lake / lakehouse | Estructurado + SQL → warehouse; variado y masivo → lake/lakehouse |
| Capas | Bronze → Silver → Gold | Casi siempre: justifica la trazabilidad y el reprocesado |
| Nube / on-premise | AWS, GCP, Azure, local | Lo que diga el enunciado o lo que justifiques por coste |

## Paso 5 · Diseñar cada etapa del pipeline

Para cada etapa responde **qué hace, con qué herramienta y cómo se gestionan los errores**:

1. **Ingesta**: conectar a cada fuente; guardar en bronze sin modificar, con fecha de ingesta.
2. **Validación**: esquema, nulos, duplicados, rangos, integridad referencial → filas malas a cuarentena.
3. **Transformación (silver)**: tipos, formatos, deduplicar, unir fuentes, reglas de negocio.
4. **Modelado (gold)**: construir hechos y dimensiones; agregados para BI; features para ML.
5. **Carga**: estrategia (`append`, `overwrite`, `merge/upsert`), siempre **idempotente**.
6. **Consumo/servicio**: dashboards, API, exportaciones.

Principios a mencionar: idempotencia, cargas incrementales, datos raw inmutables, configuración y secretos fuera del código, reprocesado (backfill).

## Paso 6 · Definir la calidad de datos

- Elegir reglas para cada dimensión de calidad: completitud, unicidad, validez, consistencia, actualidad.
- Decidir la reacción: parar el pipeline, cuarentena o aviso.
- Tests: unitarios de las transformaciones + tests de datos (Great Expectations / dbt tests / Pandera).

## Paso 7 · (Si hay ML) Diseñar el pipeline del modelo

1. Definir el **tipo de problema**: clasificación, regresión, clustering, series temporales, ranking.
2. Definir la **variable objetivo** y cómo se obtiene la etiqueta.
3. **Features**: cuáles y cómo se calculan (y que estén disponibles en el momento de predecir → evitar leakage).
4. **Split**: aleatorio estratificado, temporal o por grupos.
5. **Baseline** + modelos candidatos.
6. **Métricas** (ver 4.6):
   - Principal según el coste del error (recall, F1, PR-AUC, MAE...).
   - Siempre: comparación con baseline, por segmentos, latencia, drift y métrica de negocio.
7. **Registro y despliegue**: MLflow + Docker + API o batch.
8. **Monitorización y reentrenamiento**: drift, caída de métricas → reentrenar (por calendario o por disparador).

Diagrama → plantilla 7.5.

## Paso 8 · Orquestación y monitorización

- Dibuja el **DAG**: qué tareas, qué dependencias, qué pueden ir en paralelo (plantilla 7.6).
- Programación: cron / `@daily` / disparado por evento.
- Reintentos, timeouts y alertas si falla.
- Métricas operativas: duración, filas procesadas, frescura, errores.
- Logs y linaje.

## Paso 9 · Elegir y justificar tecnologías

Una herramienta por cada pieza, **con una frase de por qué** (ver capítulo 6):

| Pieza | Elección | Justificación |
|-------|----------|---------------|
| Ingesta | | |
| Mensajería (si streaming) | | |
| Procesamiento | | |
| Almacenamiento | | |
| Transformación | | |
| Calidad | | |
| Orquestación | | |
| ML / MLOps | | |
| Despliegue | | |
| Monitorización | | |

## Paso 10 · Dibujar el diagrama y redactar la solución

1. Copia la plantilla **7.1** y adáptala a las fuentes, capas y consumidores del caso.
2. Añade el **7.8** con tu modelo de datos y, si hay ML, el **7.5**.
3. Redacta siguiendo la estructura de abajo.
4. Termina con **riesgos y mejoras**: escalabilidad, coste, privacidad, puntos únicos de fallo.

---

## Estructura de respuesta (plantilla para rellenar)

```markdown
# Solución: <nombre del caso>

## 1. Requisitos
- Objetivo:
- Usuarios y salida:
- Frecuencia / latencia:
- Volumen:
- Restricciones:

## 2. Fuentes de datos
| Fuente | Tipo | Formato | Frecuencia | Extracción |

## 3. Modelo de datos
- Proceso de negocio y granularidad:
- Tabla de hechos y métricas:
- Dimensiones (y SCD):
- Diagrama ER (mermaid)

## 4. Arquitectura
- Batch / streaming, ETL / ELT, almacenamiento, capas
- Diagrama del pipeline (mermaid)

## 5. Etapas del pipeline
Ingesta → Validación → Transformación → Modelado → Carga → Consumo

## 6. Calidad de datos
Reglas, reacción ante errores, tests

## 7. Modelo de ML (si aplica)
Problema, objetivo, features, split, modelos, métricas, despliegue, monitorización

## 8. Orquestación y monitorización
DAG, programación, alertas

## 9. Tecnologías y justificación

## 10. Riesgos y mejoras
```

---

## Ejemplo rápido aplicado

**Caso**: *"Una cadena de gimnasios quiere un dashboard diario de asistencia y predecir qué socios van a darse de baja. Tiene una base de datos de socios, los torniquetes envían cada entrada en tiempo real y hay un CSV mensual de pagos."*

1. **Requisitos**: dashboard diario (batch) + predicción de bajas (ML, clasificación). Las entradas llegan en tiempo real, pero el consumo es diario.
2. **Fuentes**: BBDD socios (incremental), torniquetes (eventos → Kafka), CSV pagos (mensual).
3. **Modelo**: granularidad "una entrada de un socio a un gimnasio". `fact_entradas` + `dim_socio` (SCD2: cambia de plan), `dim_gimnasio`, `dim_fecha`. Otra tabla de hechos `fact_pagos` (constelación).
4. **Arquitectura**: Kafka para ingerir los eventos y aterrizarlos en bronze; el resto batch diario; lakehouse con capas bronze/silver/gold.
5. **Etapas**: ingesta → validación (socio existe, fecha válida) → limpieza → hechos y dimensiones → features por socio (visitas últimos 30 días, días desde la última visita, impagos).
6. **Calidad**: `socio_id` no nulo y existente, sin entradas duplicadas, pagos ≥ 0.
7. **ML**: clasificación binaria "baja en los próximos 30 días"; split temporal; baseline + gradient boosting; métrica principal **recall / PR-AUC** (perder un socio es caro) + métricas generales; reentrenamiento mensual o si hay drift.
8. **Orquestación**: DAG diario en Airflow; alertas si no llegan eventos.
9. **Tecnologías**: Kafka, Spark o pandas según volumen, Delta Lake, dbt, Great Expectations, Airflow, MLflow, FastAPI + Docker, Power BI / Superset.
10. **Riesgos**: datos personales (RGPD → seudonimizar), torniquetes caídos (alertas de frescura).
