import pandas as pd

from pipeline_template import eliminar_duplicados, normalizar_columnas, tipar_fechas


def test_normalizar_columnas():
    df = pd.DataFrame(columns=[" Importe Total ", "Cliente"])
    assert list(normalizar_columnas(df).columns) == ["importe_total", "cliente"]


def test_eliminar_duplicados():
    df = pd.DataFrame({"id": [1, 1, 2], "v": [10, 10, 20]})
    assert len(eliminar_duplicados(df, ["id"])) == 2


def test_tipar_fechas_invalidas_a_nat():
    df = pd.DataFrame({"fecha": ["2026-01-01", "no-es-fecha"]})
    out = tipar_fechas(df, ["fecha"])
    assert out["fecha"].isna().sum() == 1
