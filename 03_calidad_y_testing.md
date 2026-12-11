# 3. Calidad de datos, testing y monitorización

## 3.1 Dimensiones de la calidad de datos

| Dimensión | Pregunta | Ejemplo de regla |
|-----------|----------|------------------|
| **Completitud** | ¿Faltan datos? | `email` no nulo en ≥ 99 % de filas |
| **Unicidad** | ¿Hay duplicados? | `pedido_id` único |
| **Validez** | ¿Cumple formato/rango? | `edad` entre 0 y 120; email con `@` |
| **Consistencia** | ¿Coincide entre sistemas? | Total de pedidos = suma de líneas |
| **Exactitud** | ¿Refleja la realidad? | Precio igual al del catálogo |
| **Actualidad** | ¿Está al día? | Última carga hace < 24 h |
| **Integridad referencial** | ¿Existen las FKs? | Todo `cliente_id` de pedidos existe en clientes |

## 3.2 Dónde validar

1. **Al entrar** (después de la ingesta): esquema y tipos → si falla, no se sigue.
2. **Tras transformar**: reglas de negocio, unicidad, conteos.
3. **Antes de publicar**: comparar con la ejecución anterior (variación de filas, de medias...).

## 3.3 Estrategias ante errores

- **Fail fast**: parar el pipeline (errores críticos de esquema).
- **Cuarentena**: separar filas inválidas en una tabla aparte y continuar.
- **Avisar y seguir**: registrar *warning* cuando la regla es blanda.

## 3.4 Validación de esquema en Python

Con **Pandera**:

```python
import pandera as pa
from pandera import Column, Check

schema = pa.DataFrameSchema({
    "id":     Column(int, unique=True, nullable=False),
    "precio": Column(float, Check.ge(0)),
    "fecha":  Column("datetime64[ns]"),
    "estado": Column(str, Check.isin(["pendiente", "enviado", "entregado"])),
})
df = schema.validate(df, lazy=True)  # lazy=True reúne todos los errores
```

Con **Pydantic** (registro a registro, útil para APIs/JSON):

```python
from pydantic import BaseModel, Field
class Pedido(BaseModel):
    id: int
    precio: float = Field(ge=0)
    estado: str
```

## 3.5 Tipos de tests

| Tipo | Qué prueba | Ejemplo |
|------|-----------|---------|
| **Unitario** | Una función de transformación aislada | `limpiar_fechas()` con un DataFrame pequeño |
| **Integración** | Varias etapas juntas | extract → transform con datos de ejemplo |
| **De datos** | Los datos reales cumplen reglas | `pedido_id` único en producción |
| **De contrato** | El esquema de salida no cambia sin avisar | columnas y tipos esperados |
| **End-to-end** | Todo el pipeline | Ejecutar con un fixture y comparar salida |

```python
# tests/test_transform.py
import pandas as pd
from src.transform import eliminar_duplicados

def test_eliminar_duplicados():
    df = pd.DataFrame({"id": [1, 1, 2]})
    assert len(eliminar_duplicados(df, ["id"])) == 2
```

Ejecutar con `pytest` y automatizar en CI (GitHub Actions) en cada push.

## 3.6 Logging y monitorización

- Usar el módulo `logging`, no `print`.
- Registrar por etapa: inicio/fin, duración, filas de entrada/salida, filas descartadas.
- Métricas a vigilar: duración, volumen, % nulos, frescura, número de errores.
- Alertas: email/Slack cuando falla una tarea o una métrica sale de rango.
- **Linaje**: saber de qué fuentes viene cada tabla y qué se rompe si una cambia.

```python
import logging
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log = logging.getLogger("pipeline")
log.info("transform: %d filas entrada, %d salida", n_in, n_out)
```
