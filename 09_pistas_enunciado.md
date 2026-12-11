# 9. Qué frase del enunciado activa cada bloque del diagrama

Usa esta tabla al leer el caso: si aparece la pista, **pon el bloque** en el diagrama (plantilla 7.1 y demás).

## 1 · Fuentes

| Bloque | Pistas en el enunciado | Qué pones |
|--------|------------------------|-----------|
| API REST | "servicio externo", "API", "proveedor web", "endpoint", "datos de terceros", "tiempo meteorológico", "redes sociales" | `S[API ...]` |
| Base de datos | "CRM", "ERP", "sistema de gestión", "base de datos de clientes/pedidos", "aplicación interna", "PostgreSQL/MySQL" | `S[(BBDD ...)]` |
| Ficheros | "CSV", "Excel", "JSON", "fichero diario/mensual", "exportación", "logs en fichero", "SFTP" | `S[Fichero ...]` |
| Eventos / Kafka | "tiempo real", "eventos", "sensores", "IoT", "clics", "transacciones al momento", "telemetría", "torniquetes", "GPS" | `S([Eventos ...])` |
| Imágenes / texto / audio | "fotos", "documentos", "PDF", "reseñas", "correos", "grabaciones" | Fuente no estructurada → al lake |

## 2 · Ingesta

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Extracción batch | "diario", "cada noche", "semanal", "mensual", "informe", "histórico" | `Extracción batch` |
| Incremental / CDC | "millones de registros", "solo los cambios", "se actualiza constantemente", "no se puede recargar todo" | `Extracción incremental` o `CDC Debezium` |
| Streaming (Kafka) | "tiempo real", "inmediato", "en segundos", "alertas al instante", "flujo continuo", "alta frecuencia" | `Kafka` → `Consumo streaming` |
| Conectores (Airbyte/Fivetran) | "muchas fuentes SaaS", "Salesforce/Google Analytics", "integrar rápido sin código" | `Airbyte / Fivetran` |

## 3 · Almacenamiento

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Bronze (raw) | "guardar los datos originales", "auditoría", "trazabilidad", "poder reprocesar", "datos sin modificar" | `(Bronze)` — ponlo casi siempre |
| Silver (limpio) | "datos sucios", "duplicados", "nulos", "formatos distintos", "unificar fuentes" | `(Silver)` |
| Gold (modelo) | "informes", "KPIs", "dashboard", "análisis", "features para el modelo" | `(Gold)` |
| Data Warehouse | "analistas con SQL", "BI", "datos estructurados", "Snowflake/BigQuery/Redshift" | `(Warehouse)` |
| Data Lake / Lakehouse | "grandes volúmenes", "datos variados", "imágenes/logs", "barato", "Delta/Iceberg", "Databricks" | `(Lake / Lakehouse)` |
| Redis / caché | "respuesta inmediata", "consulta en milisegundos", "estado actual", "features online" | `(Redis)` |
| BBDD vectorial | "búsqueda semántica", "chatbot sobre documentos", "RAG", "embeddings" | `(Vector DB)` |

## 4 · Procesamiento

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Validación | "calidad de datos", "datos erróneos", "fiabilidad", "errores en origen", "garantizar" | `{¿Pasa validación?}` |
| Cuarentena | "no perder datos", "revisar errores", "registros inválidos" | `(Cuarentena)` |
| Transformación / limpieza | "limpiar", "normalizar", "unir", "cruzar fuentes", "calcular", "reglas de negocio" | `Transformación` |
| Modelado dimensional | "análisis por fecha/región/producto", "KPIs", "cuadro de mando", "histórico de cambios" | `Hechos y dimensiones` |
| Agregados | "resumen diario", "totales por...", "métricas por tienda" | `Agregación` |
| Features | "predecir", "modelo", "variables del cliente", "comportamiento" | `Feature engineering` |
| Spark | "big data", "TB", "miles de millones", "procesamiento distribuido" | herramienta: `Spark` |
| Flink / Spark Streaming | "procesar eventos en vivo", "ventanas de tiempo", "detección inmediata" | `Flink / Spark Streaming` |
| dbt | "transformaciones SQL", "warehouse", "analytics engineering", "documentar y testear SQL" | `dbt` |
| Anonimización | "datos personales", "RGPD", "privacidad", "sanitarios", "DNI" | `Anonimizar / seudonimizar` |

## 5 · Consumo

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Dashboard BI | "dashboard", "cuadro de mando", "informe", "visualizar", "dirección", "KPIs", "Power BI/Tableau" | `Dashboards BI` |
| Modelo de ML | "predecir", "clasificar", "recomendar", "detectar fraude/anomalías", "segmentar", "estimar demanda" | `Modelo de ML` |
| API / aplicación | "la app consulta", "integrar en la web", "servir predicciones", "otros sistemas" | `API / Aplicación` |
| Alertas | "avisar", "notificar", "alarma", "cuando ocurra X" | `Alertas` |
| Export / informes | "enviar a otro departamento", "reporte PDF", "regulador" | `Exportación` |

## 6 · Bloques del pipeline de ML (plantilla 7.5)

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Clasificación | "sí/no", "abandona o no", "fraude o no", "categoría", "detectar" | Problema de clasificación |
| Regresión | "cuánto", "precio", "demanda", "cantidad", "tiempo de entrega" | Problema de regresión |
| Series temporales | "próximos días/meses", "previsión", "forecast", "evolución" | Split temporal + forecasting |
| Clustering | "segmentar", "agrupar clientes", "perfiles", "sin etiquetas" | Clustering |
| Recomendación | "recomendar", "productos similares", "personalizar" | Ranking / recomendador |
| Anomalías | "comportamientos raros", "fallos", "averías", "intrusiones" | Detección de anomalías |
| Métrica recall | "no se puede escapar ningún caso", "grave no detectar", "enfermedad", "fraude" | Recall / PR-AUC |
| Métrica precision | "molestar al cliente", "falsas alarmas caras", "spam" | Precision |
| Registro (MLflow) | "versionar modelos", "comparar experimentos", "reproducibilidad" | `MLflow` |
| Despliegue API | "predicción en tiempo real", "la app pide la predicción" | `FastAPI + Docker` |
| Despliegue batch | "predicciones diarias", "lista semanal de clientes en riesgo" | `Batch scoring` |
| Monitorización / drift | "los datos cambian", "el modelo se degrada", "estacionalidad", "nuevos clientes" | `Drift` + `Reentrenamiento` |
| Reentrenamiento | "actualizar el modelo", "cada mes", "aprender de datos nuevos" | Flecha de vuelta a datos |

## 7 · Bloques transversales

| Bloque | Pistas | Qué pones |
|--------|--------|-----------|
| Orquestación (Airflow) | "automatizar", "programar", "cada día a las X", "dependencias", "sin intervención manual" | `Airflow` (casi siempre) |
| Monitorización y alertas | "saber si falla", "SLA", "disponibilidad", "fiabilidad" | `Monitorización` |
| Tests de calidad | "confianza en los datos", "errores detectados tarde", "auditoría" | `Great Expectations / dbt tests` |
| Docker / Kubernetes | "desplegar", "escalar", "producción", "portabilidad", "muchos usuarios" | `Docker / K8s` |
| CI/CD | "cambios frecuentes", "equipo grande", "automatizar despliegues" | `GitHub Actions` |
| Seguridad / gobierno | "RGPD", "permisos", "datos sensibles", "quién accede", "catálogo", "linaje" | `Gobierno / control de acceso` |

## 8 · Modelo de datos (plantilla 7.8)

| Elemento | Pistas | Qué pones |
|----------|--------|-----------|
| Tabla de hechos | Un **evento que se mide**: "ventas", "entradas", "lecturas", "viajes", "transacciones", "visitas" | `FACT_<evento>` |
| Métricas del hecho | Números que se suman/promedian: "importe", "cantidad", "duración", "temperatura" | Columnas numéricas del hecho |
| Dimensión fecha | "por día/mes", "evolución", "tendencia", "estacionalidad" | `DIM_FECHA` (siempre) |
| Otras dimensiones | "por cliente / producto / tienda / región / canal / máquina" (lo que va tras "por") | `DIM_<x>` |
| SCD tipo 2 | "histórico de cambios", "cuando el cliente cambia de plan/ciudad", "ver cómo era antes" | `valido_desde`, `valido_hasta`, `es_actual` |
| SCD tipo 1 | "solo importa el valor actual", "corregir errores" | Sobrescribir |
| Varias tablas de hechos | Dos eventos distintos (p. ej. "ventas" y "devoluciones" / "entradas" y "pagos") | Constelación con dimensiones compartidas |
| Tabla puente N:M | "un pedido tiene muchos productos", "un alumno en varias asignaturas" | Tabla intermedia |

## Truco final

1. Lee el enunciado y **subraya** cada pista de estas tablas.
2. Cada pista subrayada = **un bloque** en tu diagrama.
3. Si un bloque de la plantilla **no tiene pista**, puedes quitarlo, salvo **bronze, validación, orquestación y monitorización**, que conviene dejar siempre (y justificarlos en una frase).
