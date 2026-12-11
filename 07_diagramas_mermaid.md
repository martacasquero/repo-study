# 7. Diagramas de pipeline en Mermaid (plantillas editables)

Copia el bloque que necesites y cámbialo. Puedes verlo y editarlo en:
- **GitHub**: renderiza Mermaid automáticamente en los `.md`.
- **https://mermaid.live**: editor online con vista previa al instante.
- **VS Code**: extensión *Markdown Preview Mermaid Support*.

## Cómo modificarlos rápido

| Quiero... | Cómo |
|-----------|------|
| Cambiar un texto | Edita lo que hay entre corchetes: `A[Texto]` |
| Añadir un paso | Nueva línea `X[Nuevo paso]` y conéctalo: `B --> X --> C` |
| Quitar un paso | Borra su nodo y une los de antes y después |
| Poner texto en una flecha | `A -->|texto| B` |
| Flecha discontinua (opcional / async) | `A -.-> B` |
| Flecha gruesa (camino principal) | `A ==> B` |
| Cambiar la dirección | `flowchart LR` (izquierda→derecha) o `flowchart TB` (arriba→abajo) |
| Agrupar pasos | `subgraph Nombre ... end` |
| Decisión (rombo) | `D{¿Válido?}` |
| Base de datos (cilindro) | `DB[(PostgreSQL)]` |
| Cola / evento (estadio) | `K([Kafka])` |
| Proceso (rectángulo redondeado) | `P(Transformar)` |
| Cambiar colores | Edita las líneas `classDef` y asigna con `class Nodo nombreClase` |

> Si un texto lleva paréntesis, tildes raras o símbolos, ponlo entre comillas: `A["Limpieza (nulos, duplicados)"]`.

---

## 7.1 Pipeline general de punta a punta (plantilla principal)

```mermaid
flowchart LR
    %% ===== FUENTES =====
    subgraph FUENTES["1 · Fuentes"]
        S1[API REST]
        S2[(Base de datos)]
        S3[Ficheros CSV / JSON]
        S4([Eventos / Kafka])
    end

    %% ===== INGESTA =====
    subgraph INGESTA["2 · Ingesta"]
        I1["Extracción batch / incremental"]
        I2["Consumo streaming"]
    end

    %% ===== ALMACENAMIENTO POR CAPAS =====
    subgraph LAKE["3 · Almacenamiento por capas"]
        B[("Bronze · datos en bruto")]
        SV[("Silver · limpios y validados")]
        G[("Gold · modelo de datos")]
    end

    %% ===== PROCESAMIENTO =====
    subgraph PROC["4 · Procesamiento"]
        V{"¿Pasa validación?"}
        Q[("Cuarentena")]
        T["Transformación: limpieza, joins, reglas de negocio"]
        M["Modelado: hechos y dimensiones"]
    end

    %% ===== CONSUMO =====
    subgraph CONSUMO["5 · Consumo"]
        C1[Dashboards BI]
        C2[Modelo de ML]
        C3[API / Aplicación]
    end

    %% ===== TRANSVERSAL =====
    subgraph OPS["Transversal"]
        O1["Orquestación: Airflow"]
        O2["Monitorización y alertas"]
        O3["Tests de calidad"]
    end

    S1 --> I1
    S2 --> I1
    S3 --> I1
    S4 --> I2
    I1 --> B
    I2 --> B
    B --> V
    V -->|sí| T
    V -->|no| Q
    T --> SV
    SV --> M
    M --> G
    G --> C1
    G --> C2
    G --> C3

    O1 -.-> INGESTA
    O1 -.-> PROC
    O3 -.-> V
    O2 -.-> LAKE

    classDef fuente fill:#E3F2FD,stroke:#1E88E5,color:#0D47A1
    classDef capa fill:#FFF8E1,stroke:#F9A825,color:#5D4037
    classDef proceso fill:#E8F5E9,stroke:#43A047,color:#1B5E20
    classDef consumo fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    classDef error fill:#FFEBEE,stroke:#E53935,color:#B71C1C
    class S1,S2,S3,S4 fuente
    class B,SV,G capa
    class I1,I2,T,M,V proceso
    class C1,C2,C3 consumo
    class Q error
```

---

## 7.2 Pipeline ETL simple (batch)

```mermaid
flowchart LR
    A[(Origen)] --> B[Extraer]
    B --> C{"¿Esquema OK?"}
    C -->|sí| D[Transformar]
    C -->|no| E[Log de error + alerta]
    D --> F[Cargar]
    F --> G[(Destino)]
    G --> H[Informe / dashboard]
```

## 7.3 Pipeline ELT con warehouse y dbt

```mermaid
flowchart LR
    A[Fuentes] -->|Airbyte / Fivetran| B[(Warehouse: raw)]
    B -->|dbt| C[staging]
    C -->|dbt| D[intermediate]
    D -->|dbt| E[marts: hechos y dimensiones]
    E --> F[BI / ML]
    T[dbt tests] -.-> C
    T -.-> E
```

## 7.4 Pipeline en tiempo real (streaming)

```mermaid
flowchart LR
    P1[App / sensores] -->|producer| K([Kafka topic])
    P2["CDC: Debezium"] -->|producer| K
    K -->|consumer group| F["Procesado: Flink / Spark Streaming"]
    F --> R[(Redis: tiempo real)]
    F --> L[("Lake: histórico")]
    F --> A[Alertas]
    R --> API[API / Dashboard en vivo]
    L --> BATCH[Analítica batch]
```

## 7.5 Pipeline de Machine Learning (MLOps)

```mermaid
flowchart TB
    subgraph DATOS["Datos"]
        D1[(Datos gold)] --> D2[Validación]
        D2 --> D3[Ingeniería de features]
    end

    subgraph ENTRENO["Entrenamiento"]
        E1["Split train / val / test"] --> E2[Entrenar modelo]
        E2 --> E3[Ajuste de hiperparámetros]
        E3 --> E4[Evaluar métricas]
        E4 --> E5{"¿Mejor que baseline y modelo actual?"}
    end

    subgraph DESPLIEGUE["Despliegue"]
        P1[Registrar en MLflow] --> P2["Empaquetar: Docker"]
        P2 --> P3["Servir: API / batch"]
    end

    subgraph MONITOR["Monitorización"]
        M1[Rendimiento y latencia]
        M2[Drift de datos]
    end

    D3 --> E1
    E5 -->|sí| P1
    E5 -->|no| E2
    P3 --> M1
    P3 --> M2
    M2 -->|drift detectado| D1
    M1 -->|caída de métricas| D1
```

## 7.6 DAG de orquestación (tareas y dependencias)

```mermaid
flowchart LR
    start((inicio)) --> e1[extraer_api]
    start --> e2[extraer_bbdd]
    e1 --> v[validar]
    e2 --> v
    v --> t[transformar]
    t --> l[cargar]
    l --> q[tests_calidad]
    q --> n[notificar]
    n --> fin((fin))
```

## 7.7 Secuencia de ejecución (quién llama a quién)

```mermaid
sequenceDiagram
    participant O as Orquestador
    participant E as Extract
    participant V as Validate
    participant T as Transform
    participant L as Load
    participant DB as Destino
    O->>E: ejecutar(fecha)
    E-->>O: datos raw
    O->>V: validar(datos)
    alt datos válidos
        V-->>O: OK
        O->>T: transformar
        T-->>O: datos limpios
        O->>L: cargar
        L->>DB: MERGE / upsert
        DB-->>L: filas cargadas
    else datos inválidos
        V-->>O: error
        O->>O: cuarentena + alerta
    end
```

## 7.8 Modelo de datos (diagrama entidad-relación en estrella)

```mermaid
erDiagram
    DIM_FECHA ||--o{ FACT_VENTAS : fecha_id
    DIM_CLIENTE ||--o{ FACT_VENTAS : cliente_sk
    DIM_PRODUCTO ||--o{ FACT_VENTAS : producto_sk
    DIM_TIENDA ||--o{ FACT_VENTAS : tienda_sk

    FACT_VENTAS {
        bigint venta_id PK
        int fecha_id FK
        bigint cliente_sk FK
        bigint producto_sk FK
        bigint tienda_sk FK
        int cantidad
        decimal importe_total
    }
    DIM_FECHA {
        int fecha_id PK
        date fecha
        int anio
        int mes
        boolean es_fin_semana
    }
    DIM_CLIENTE {
        bigint cliente_sk PK
        string cliente_id
        string nombre
        string ciudad
        timestamp valido_desde
        timestamp valido_hasta
        boolean es_actual
    }
    DIM_PRODUCTO {
        bigint producto_sk PK
        string producto_id
        string nombre
        string categoria
    }
    DIM_TIENDA {
        bigint tienda_sk PK
        string nombre
        string region
    }
```

---

## Ejemplo: adaptar la plantilla 7.1 a un enunciado

*Enunciado inventado:* "Datos de sensores IoT llegan por Kafka y un CSV diario de mantenimiento; hay que predecir averías."

Cambios en la plantilla principal:
1. `S1` → `[Sensores IoT]`, conectado a `S4` (Kafka); borrar `S2`.
2. `S3` → `[CSV mantenimiento diario]`.
3. `M` → `["Features por máquina y ventana temporal"]`.
4. Dejar solo `C2` → `[Modelo predicción de averías]` y `C1` → `[Dashboard de mantenimiento]`.
5. Añadir `C2 --> AL[Alerta a técnicos]`.
