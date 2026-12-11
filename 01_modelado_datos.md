# 1. Modelado de datos

## 1.1 ¿Qué es un modelo de datos?

Una representación de **qué datos existen**, **cómo se relacionan** y **qué reglas cumplen**. Sirve de contrato entre quien produce los datos y quien los consume.

## 1.2 Los tres niveles

| Nivel | Pregunta que responde | Para quién | Contenido |
|-------|----------------------|------------|-----------|
| **Conceptual** | ¿Qué cosas importan al negocio? | Negocio / stakeholders | Entidades y relaciones, sin atributos técnicos |
| **Lógico** | ¿Qué atributos y reglas tiene cada cosa? | Analistas / diseñadores | Entidades, atributos, claves, cardinalidades, normalización |
| **Físico** | ¿Cómo se guarda en *este* motor? | Ingenieros | Tablas, tipos de datos, índices, particiones, restricciones |

Orden de trabajo: conceptual → lógico → físico. No saltar al físico sin tener claro el conceptual.

## 1.3 Elementos básicos

- **Entidad**: cosa de interés (Cliente, Pedido, Producto).
- **Atributo**: propiedad de una entidad (nombre, fecha, precio).
- **Relación**: vínculo entre entidades, con **cardinalidad**:
  - 1:1 — un usuario tiene un perfil.
  - 1:N — un cliente hace muchos pedidos.
  - N:M — un pedido tiene muchos productos y un producto está en muchos pedidos → se resuelve con **tabla puente** (`linea_pedido`).

### Claves

| Tipo | Descripción |
|------|-------------|
| **Clave primaria (PK)** | Identifica de forma única cada fila. No nula, no repetida. |
| **Clave natural** | Viene del negocio (DNI, email, código ISBN). Puede cambiar. |
| **Clave subrogada** | Generada por el sistema (entero autoincremental, UUID). Estable; recomendada como PK. |
| **Clave foránea (FK)** | Referencia a la PK de otra tabla; garantiza integridad referencial. |
| **Clave compuesta** | PK formada por varias columnas (típica en tablas puente). |

## 1.4 Normalización (modelos transaccionales / OLTP)

Objetivo: eliminar redundancia y anomalías de inserción, actualización y borrado.

| Forma normal | Regla |
|--------------|-------|
| **1FN** | Valores atómicos; sin listas ni grupos repetidos en una columna. |
| **2FN** | 1FN + todo atributo no clave depende de la PK **completa** (aplica con PK compuesta). |
| **3FN** | 2FN + ningún atributo no clave depende de otro atributo no clave (sin dependencias transitivas). |
| **FNBC** | Todo determinante es clave candidata. |

Regla práctica: *"cada atributo depende de la clave, de toda la clave y nada más que de la clave"*.

**Desnormalizar** (duplicar datos a propósito) es aceptable en sistemas analíticos para ganar velocidad de lectura.

## 1.5 OLTP vs OLAP

| | OLTP (transaccional) | OLAP (analítico) |
|---|---|---|
| Uso | Operaciones del día a día | Análisis, informes, ML |
| Operaciones | Muchas escrituras pequeñas | Lecturas grandes, agregaciones |
| Modelo | Normalizado (3FN) | Dimensional (estrella/copo) |
| Ejemplos | PostgreSQL, MySQL | BigQuery, Snowflake, Redshift, DuckDB |

## 1.6 Modelado dimensional (Kimball)

### Tabla de hechos
- Registra **eventos medibles** (ventas, clics, lecturas de sensor).
- Contiene **métricas numéricas** + **FKs a dimensiones**.
- Tipos:
  - *Transaccional*: una fila por evento.
  - *Snapshot periódico*: estado cada X tiempo (saldo diario).
  - *Snapshot acumulativo*: un proceso con hitos (pedido → envío → entrega).

### Tabla de dimensión
- Da **contexto** a los hechos: quién, qué, dónde, cuándo.
- Muchos atributos descriptivos, pocas filas comparadas con los hechos.
- La **dimensión fecha** es casi siempre obligatoria.

### Granularidad (grain)
Lo **primero** que hay que decidir: ¿qué representa exactamente una fila de la tabla de hechos? Ej.: "una línea de ticket por producto y tienda". Todo lo demás se deriva de ahí.

### Esquemas

```
          dim_fecha
              │
dim_cliente ─ fact_ventas ─ dim_producto      ← ESTRELLA
              │
          dim_tienda
```

- **Estrella**: dimensiones desnormalizadas conectadas directamente al hecho. Simple y rápido.
- **Copo de nieve**: dimensiones normalizadas en subdimensiones (producto → categoría). Menos redundancia, más joins.
- **Constelación**: varias tablas de hechos que comparten dimensiones (*dimensiones conformadas*).

### Pasos para diseñar un modelo dimensional
1. Elegir el **proceso de negocio** (ventas, inventario...).
2. Declarar la **granularidad**.
3. Identificar las **dimensiones**.
4. Identificar los **hechos/métricas**.

## 1.7 Dimensiones lentamente cambiantes (SCD)

Cómo tratar cambios en atributos de una dimensión (p. ej., un cliente cambia de ciudad).

| Tipo | Estrategia | Historia |
|------|-----------|----------|
| **0** | No se cambia nunca | Valor original |
| **1** | Sobrescribir | Se pierde |
| **2** | Nueva fila con `valido_desde`, `valido_hasta`, `es_actual` | Completa |
| **3** | Columna extra `valor_anterior` | Solo un cambio |

SCD tipo 2 es el estándar cuando se necesita análisis histórico.

## 1.8 Otros enfoques

- **Data Vault**: hubs (claves de negocio), links (relaciones), satellites (atributos con historia). Muy auditable, pensado para integrar muchas fuentes.
- **One Big Table (OBT)**: una única tabla ancha desnormalizada. Cómoda para ML y BI simple; difícil de mantener.
- **Modelos de documentos (NoSQL)**: se modela según los patrones de acceso, no según las entidades.

## 1.9 Tipos de datos: decisiones habituales

- Dinero → `DECIMAL(p, s)`, nunca `FLOAT`.
- Fechas → tipos nativos (`DATE`, `TIMESTAMP`) y en UTC.
- Identificadores → `BIGINT` o `UUID`.
- Categóricas con pocos valores → tabla de referencia o `ENUM`.
- Texto libre → `TEXT`/`VARCHAR`; limitar longitud solo si hay regla de negocio.
- Definir explícitamente `NOT NULL`, `UNIQUE`, `CHECK` y valores por defecto.

## 1.10 Documentar el modelo

- Diagrama ER (dbdiagram.io, draw.io, Mermaid).
- **Diccionario de datos**: tabla, columna, tipo, descripción, nulos permitidos, ejemplo, origen.
- Convenciones de nombres: `snake_case`, prefijos `dim_`, `fact_`, `stg_`, `int_`; PK como `<entidad>_id`.

```mermaid
erDiagram
    CLIENTE ||--o{ PEDIDO : realiza
    PEDIDO ||--|{ LINEA_PEDIDO : contiene
    PRODUCTO ||--o{ LINEA_PEDIDO : aparece_en
```
