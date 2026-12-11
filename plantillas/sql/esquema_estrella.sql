-- Plantilla genérica de esquema en estrella (sintaxis PostgreSQL).
-- Granularidad de fact_ventas: una línea de venta (producto) por ticket.

-- Dimensión fecha
CREATE TABLE dim_fecha (
    fecha_id      INTEGER PRIMARY KEY,          -- formato YYYYMMDD
    fecha         DATE    NOT NULL UNIQUE,
    anio          SMALLINT NOT NULL,
    trimestre     SMALLINT NOT NULL,
    mes           SMALLINT NOT NULL,
    dia           SMALLINT NOT NULL,
    dia_semana    SMALLINT NOT NULL,
    es_fin_semana BOOLEAN NOT NULL
);

-- Dimensión cliente con SCD tipo 2
CREATE TABLE dim_cliente (
    cliente_sk    BIGSERIAL PRIMARY KEY,         -- clave subrogada
    cliente_id    VARCHAR(50) NOT NULL,          -- clave natural
    nombre        VARCHAR(200),
    ciudad        VARCHAR(100),
    segmento      VARCHAR(50),
    valido_desde  TIMESTAMP NOT NULL,
    valido_hasta  TIMESTAMP,
    es_actual     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX ix_dim_cliente_natural ON dim_cliente (cliente_id, es_actual);

-- Dimensión producto
CREATE TABLE dim_producto (
    producto_sk   BIGSERIAL PRIMARY KEY,
    producto_id   VARCHAR(50) NOT NULL UNIQUE,
    nombre        VARCHAR(200) NOT NULL,
    categoria     VARCHAR(100),
    marca         VARCHAR(100)
);

-- Tabla de hechos
CREATE TABLE fact_ventas (
    venta_id      BIGSERIAL PRIMARY KEY,
    fecha_id      INTEGER NOT NULL REFERENCES dim_fecha (fecha_id),
    cliente_sk    BIGINT  NOT NULL REFERENCES dim_cliente (cliente_sk),
    producto_sk   BIGINT  NOT NULL REFERENCES dim_producto (producto_sk),
    ticket_id     VARCHAR(50) NOT NULL,          -- dimensión degenerada
    cantidad      INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unit   DECIMAL(12, 2) NOT NULL CHECK (precio_unit >= 0),
    importe_total DECIMAL(14, 2) NOT NULL,
    UNIQUE (ticket_id, producto_sk)              -- garantiza idempotencia en recargas
);
CREATE INDEX ix_fact_ventas_fecha ON fact_ventas (fecha_id);

-- Consulta típica
-- SELECT f.anio, f.mes, p.categoria, SUM(v.importe_total) AS ventas
-- FROM fact_ventas v
-- JOIN dim_fecha f    ON v.fecha_id = f.fecha_id
-- JOIN dim_producto p ON v.producto_sk = p.producto_sk
-- GROUP BY f.anio, f.mes, p.categoria;
