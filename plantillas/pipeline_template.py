"""
Plantilla genérica de pipeline de datos: extract -> validate -> transform -> load.

Uso:
    python pipeline_template.py --config config.yaml

Adapta cada función a tu caso. Mantén las funciones pequeñas y puras
para poder testearlas por separado.
"""
from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path

import pandas as pd
import yaml

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("pipeline")


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def cargar_config(ruta: str | Path) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def etapa(nombre: str):
    """Decorador que registra duración y nº de filas de cada etapa."""
    def deco(func):
        def wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            log.info("▶ %s: inicio", nombre)
            resultado = func(*args, **kwargs)
            filas = len(resultado) if hasattr(resultado, "__len__") else "-"
            log.info("✔ %s: %s filas en %.2fs", nombre, filas, time.perf_counter() - t0)
            return resultado
        return wrapper
    return deco


# --------------------------------------------------------------------------- #
# 1. Extract
# --------------------------------------------------------------------------- #
@etapa("extract")
def extraer(cfg: dict) -> pd.DataFrame:
    origen = cfg["origen"]
    tipo = origen["tipo"]
    if tipo == "csv":
        df = pd.read_csv(origen["ruta"])
    elif tipo == "parquet":
        df = pd.read_parquet(origen["ruta"])
    elif tipo == "sql":
        from sqlalchemy import create_engine
        engine = create_engine(origen["url"])  # la URL debe venir de variable de entorno
        df = pd.read_sql(origen["query"], engine)
    else:
        raise ValueError(f"Tipo de origen no soportado: {tipo}")

    # Guardar copia raw inmutable con fecha de ingesta
    raw_dir = Path(cfg["rutas"]["raw"])
    raw_dir.mkdir(parents=True, exist_ok=True)
    df["_ingesta_ts"] = pd.Timestamp.now('UTC')
    df.to_parquet(raw_dir / f"raw_{pd.Timestamp.now('UTC'):%Y%m%d_%H%M%S}.parquet", index=False)
    return df


# --------------------------------------------------------------------------- #
# 2. Validate
# --------------------------------------------------------------------------- #
@etapa("validate")
def validar(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    reglas = cfg.get("validacion", {})

    faltan = set(reglas.get("columnas_obligatorias", [])) - set(df.columns)
    if faltan:
        raise ValueError(f"Faltan columnas obligatorias: {faltan}")

    for col in reglas.get("no_nulos", []):
        n = df[col].isna().sum()
        if n:
            log.warning("%s: %d nulos", col, n)

    for col in reglas.get("unicos", []):
        n = df[col].duplicated().sum()
        if n:
            log.warning("%s: %d duplicados", col, n)

    # Filas inválidas a cuarentena en lugar de perderlas
    mascara_ok = df[reglas.get("no_nulos", [])].notna().all(axis=1) if reglas.get("no_nulos") else pd.Series(True, index=df.index)
    invalidas = df[~mascara_ok]
    if not invalidas.empty:
        q = Path(cfg["rutas"]["cuarentena"])
        q.mkdir(parents=True, exist_ok=True)
        invalidas.to_parquet(q / "cuarentena.parquet", index=False)
        log.warning("%d filas enviadas a cuarentena", len(invalidas))
    return df[mascara_ok]


# --------------------------------------------------------------------------- #
# 3. Transform
# --------------------------------------------------------------------------- #
def normalizar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    return df


def eliminar_duplicados(df: pd.DataFrame, claves: list[str]) -> pd.DataFrame:
    return df.drop_duplicates(subset=claves or None)


def tipar_fechas(df: pd.DataFrame, columnas: list[str]) -> pd.DataFrame:
    df = df.copy()
    for c in columnas:
        df[c] = pd.to_datetime(df[c], errors="coerce", utc=True)
    return df


@etapa("transform")
def transformar(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    t = cfg.get("transformacion", {})
    df = normalizar_columnas(df)
    df = eliminar_duplicados(df, t.get("claves_unicas", []))
    df = tipar_fechas(df, t.get("columnas_fecha", []))
    # Añade aquí reglas de negocio, joins, agregaciones, columnas derivadas...
    return df


# --------------------------------------------------------------------------- #
# 4. Load
# --------------------------------------------------------------------------- #
@etapa("load")
def cargar(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    destino = cfg["destino"]
    if destino["tipo"] == "parquet":
        ruta = Path(destino["ruta"])
        ruta.parent.mkdir(parents=True, exist_ok=True)
        # overwrite completo = idempotente
        tmp = ruta.with_suffix(".tmp")
        df.to_parquet(tmp, index=False)
        tmp.replace(ruta)  # escritura atómica
    elif destino["tipo"] == "sql":
        from sqlalchemy import create_engine
        engine = create_engine(destino["url"])
        df.to_sql(destino["tabla"], engine, if_exists=destino.get("modo", "replace"), index=False)
    else:
        raise ValueError(f"Tipo de destino no soportado: {destino['tipo']}")
    return df


# --------------------------------------------------------------------------- #
# Orquestación
# --------------------------------------------------------------------------- #
def ejecutar(cfg: dict) -> None:
    df = extraer(cfg)
    df = validar(df, cfg)
    df = transformar(df, cfg)
    cargar(df, cfg)
    log.info("Pipeline completado")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    ejecutar(cargar_config(args.config))
