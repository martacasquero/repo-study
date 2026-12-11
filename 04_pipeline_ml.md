# 4. Pipeline de Machine Learning

## 4.1 Visión general

```
Datos ─► Validación ─► Features ─► Split ─► Entrenamiento ─► Evaluación ─► Registro ─► Despliegue ─► Monitorización
                                                                                                        │
                                  ◄──────────────────── Reentrenamiento ◄──────────────────────────────┘
```

## 4.2 Etapas

### 1. Datos y validación
Reutiliza el pipeline de datos (capítulos 2 y 3). El modelo consume normalmente la capa *gold* o una tabla de features.

### 2. Ingeniería de features
- Numéricas: imputación, escalado (`StandardScaler`, `MinMaxScaler`), transformaciones (log).
- Categóricas: one-hot, ordinal, target encoding.
- Fechas: día de la semana, mes, festivo, diferencias de tiempo.
- Texto: TF-IDF, embeddings.
- **Ajustar los transformadores solo con train** y aplicarlos a validación/test para evitar *data leakage*.

### 3. División de datos
- Train / validación / test (p. ej., 70/15/15) o validación cruzada.
- **Estratificar** en clasificación desbalanceada.
- **Series temporales**: dividir por tiempo, nunca aleatoriamente (`TimeSeriesSplit`).
- Agrupar por entidad (`GroupKFold`) si hay varias filas por usuario/paciente.

### 4. Entrenamiento
- Empezar con un **baseline** sencillo (media, regresión logística).
- Búsqueda de hiperparámetros: grid, random, bayesiana (Optuna).
- Fijar semillas para reproducibilidad.

### 5. Evaluación

| Problema | Métricas |
|----------|----------|
| Clasificación | accuracy, precision, recall, F1, ROC-AUC, PR-AUC, matriz de confusión |
| Regresión | MAE, RMSE, R², MAPE |
| Ranking | NDCG, MAP |

Elegir la métrica según el coste del error para el negocio (p. ej., recall alto si un falso negativo es grave).

### 6. Registro y versionado
- **Experimentos**: registrar parámetros, métricas y artefactos (MLflow, Weights & Biases).
- **Modelo**: registry con versiones y estados (Staging, Production).
- **Datos**: versionar datasets (DVC, Delta time travel) para poder reproducir un entrenamiento.
- **Código**: Git, y guardar el *commit* con cada experimento.

### 7. Despliegue
- **Batch**: predicciones programadas que se escriben en una tabla.
- **Online**: API REST (FastAPI, Flask) en contenedor Docker.
- **Streaming**: predicción sobre eventos en cola.
- Empaquetar preprocesado + modelo juntos (`sklearn.Pipeline`) para que entrenamiento y servicio usen la misma lógica.

### 8. Monitorización y reentrenamiento
- **Data drift**: cambia la distribución de las features (PSI, test KS).
- **Concept drift**: cambia la relación entre features y objetivo.
- Monitorizar rendimiento real cuando llegan las etiquetas.
- Reentrenar por calendario o por disparador (drift o caída de métricas).

## 4.3 Pipeline de scikit-learn

```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier

num = ["edad", "importe"]
cat = ["pais", "canal"]

preprocesado = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("esc", StandardScaler())]), num),
    ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                      ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat),
])

modelo = Pipeline([("prep", preprocesado),
                   ("clf", RandomForestClassifier(random_state=42))])
modelo.fit(X_train, y_train)
```

## 4.4 Registro con MLflow

```python
import mlflow
mlflow.set_experiment("mi_experimento")
with mlflow.start_run():
    mlflow.log_params({"n_estimators": 200})
    modelo.fit(X_train, y_train)
    mlflow.log_metric("f1", f1_score(y_test, modelo.predict(X_test)))
    mlflow.sklearn.log_model(modelo, "modelo", registered_model_name="mi_modelo")
```

## 4.5 Errores típicos

- *Data leakage*: escalar o imputar con todo el dataset antes del split; usar features que no existirán en el momento de predecir.
- Evaluar en el mismo conjunto en el que se ajustan hiperparámetros.
- Preprocesado distinto en entrenamiento y producción (*training-serving skew*).
- No fijar semillas ni versiones de librerías.
- Elegir accuracy con clases desbalanceadas.
