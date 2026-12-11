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

Resumen rápido (detalle completo en la sección **4.6 Catálogo de métricas**):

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

## 4.6 Catálogo de métricas

### Métricas que sirven en todos los casos

Independientemente del tipo de modelo, conviene medir siempre estas familias:

| Familia | Métricas | Para qué |
|---------|----------|----------|
| **Comparación con baseline** | Mejora relativa frente a un modelo trivial (media, clase mayoritaria, último valor) | Saber si el modelo aporta algo |
| **Generalización** | Diferencia entre métrica en train y en validación/test; media ± desviación en validación cruzada | Detectar sobreajuste e inestabilidad |
| **Intervalos de confianza** | Bootstrap de la métrica de test | Saber si una mejora es real o ruido |
| **Por segmentos** | La métrica principal desglosada por grupo (región, tipo de cliente, edad...) | Detectar fallos en subgrupos y sesgos |
| **Calibración** | Brier score, curva de calibración, ECE | Si la probabilidad o incertidumbre que da el modelo es fiable |
| **Rendimiento técnico** | Latencia (p50, p95, p99), throughput (predicciones/s), tiempo de entrenamiento, tamaño del modelo, memoria/CPU | Saber si se puede usar en producción |
| **Datos / drift** | PSI, test de Kolmogorov-Smirnov, divergencia KL/Jensen-Shannon, % nulos, % valores fuera de rango | Vigilar que los datos de entrada no cambian |
| **Estabilidad en el tiempo** | La métrica principal calculada por ventana temporal (día, semana) | Detectar degradación |
| **Negocio** | Coste de los errores, ingresos o ahorro, tasa de conversión, KPI asociado | Traducir el modelo a impacto real |
| **Equidad** | Paridad demográfica, *equal opportunity* (igual recall entre grupos) | Si el modelo afecta a personas |

### Clasificación

Partiendo de la **matriz de confusión** (TP, FP, TN, FN):

| Métrica | Fórmula / idea | Cuándo usarla |
|---------|----------------|---------------|
| Accuracy | (TP+TN) / total | Solo con clases equilibradas |
| Precision | TP / (TP+FP) | Cuando un falso positivo es caro (spam) |
| Recall (sensibilidad) | TP / (TP+FN) | Cuando un falso negativo es caro (diagnóstico, fraude) |
| Especificidad | TN / (TN+FP) | Complemento del recall en la clase negativa |
| F1 | Media armónica de precision y recall | Equilibrio entre ambas, clases desbalanceadas |
| F-beta | Pondera recall β veces más que precision | Ajustar la prioridad |
| Balanced accuracy | Media de los recalls de cada clase | Clases desbalanceadas |
| ROC-AUC | Área bajo TPR vs FPR | Capacidad de ordenar, independiente del umbral |
| PR-AUC (average precision) | Área bajo precision vs recall | Mejor que ROC-AUC con clase positiva rara |
| Log loss | Penaliza probabilidades confiadas y erróneas | Si importan las probabilidades |
| MCC (Matthews) | Correlación entre predicción y realidad (−1 a 1) | Métrica única robusta al desbalance |
| Cohen's kappa | Acuerdo corregido por azar | Comparar con un clasificador aleatorio |

Multiclase: promedios **macro** (todas las clases pesan igual), **micro** (cada muestra pesa igual) y **weighted** (ponderado por soporte).

### Regresión

| Métrica | Idea | Nota |
|---------|------|------|
| MAE | Error absoluto medio | En las unidades del objetivo, robusta a outliers |
| MSE | Error cuadrático medio | Penaliza mucho los errores grandes |
| RMSE | Raíz del MSE | En unidades del objetivo |
| R² | Proporción de varianza explicada | 1 = perfecto, 0 = igual que la media |
| R² ajustado | R² penalizado por nº de variables | Comparar modelos con distinto nº de features |
| MAPE | Error porcentual medio | No usar si hay valores cercanos a 0 |
| sMAPE | MAPE simétrico | Alternativa más estable |
| MedAE | Mediana del error absoluto | Muy robusta a outliers |
| RMSLE | RMSE sobre log(1+y) | Objetivos con mucha escala, penaliza infraestimar |
| Análisis de residuos | Gráfico residuos vs predicción | Detectar sesgos sistemáticos |

### Series temporales / forecasting
MAE, RMSE, MAPE/sMAPE, **MASE** (error escalado frente al modelo ingenuo "último valor"), **WAPE**, sesgo del pronóstico (*forecast bias*) y cobertura de los intervalos de predicción.

### Clustering (no supervisado)
- Sin etiquetas: **Silhouette**, **Davies-Bouldin** (menor es mejor), **Calinski-Harabasz** (mayor es mejor), inercia y método del codo.
- Con etiquetas de referencia: **ARI** (Adjusted Rand Index), **NMI**, homogeneidad y completitud.

### Ranking y recomendación
Precision@k, Recall@k, **MAP**, **NDCG@k**, **MRR**, hit rate y, además, cobertura, diversidad y novedad del catálogo.

### Detección de anomalías
Precision, recall y F1 sobre la clase anómala, PR-AUC, y tasa de falsas alarmas.

### NLP y modelos generativos
- Clasificación de texto: las de clasificación.
- Traducción / resumen: BLEU, ROUGE, METEOR, BERTScore.
- Modelos de lenguaje: perplejidad.
- LLM / RAG: exactitud frente a respuestas de referencia, fidelidad al contexto (*faithfulness*), relevancia, evaluación humana o con otro LLM como juez.

### Visión por computador
Clasificación de imágenes: las de clasificación (top-1, top-5). Detección: **IoU**, **mAP**. Segmentación: IoU / Dice.

### Cómo elegir la métrica principal
1. Pregúntate **qué error es más caro** para el negocio.
2. Elige **una métrica principal** para decidir y varias **secundarias** para vigilar.
3. Compara siempre con el **baseline**.
4. Evalúa en **test solo al final**; ajusta en validación.
5. Reporta la métrica con **intervalo de confianza** y **desglosada por segmentos**.

```python
from sklearn.metrics import classification_report, roc_auc_score, average_precision_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.dummy import DummyClassifier, DummyRegressor

# Clasificación
print(classification_report(y_test, y_pred))
print("ROC-AUC:", roc_auc_score(y_test, y_proba), "PR-AUC:", average_precision_score(y_test, y_proba))

# Regresión
print("MAE:", mean_absolute_error(y_test, y_pred),
      "RMSE:", mean_squared_error(y_test, y_pred) ** 0.5,
      "R2:", r2_score(y_test, y_pred))

# Baseline
base = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
```

## 4.7 Errores típicos

- *Data leakage*: escalar o imputar con todo el dataset antes del split; usar features que no existirán en el momento de predecir.
- Evaluar en el mismo conjunto en el que se ajustan hiperparámetros.
- Preprocesado distinto en entrenamiento y producción (*training-serving skew*).
- No fijar semillas ni versiones de librerías.
- Elegir accuracy con clases desbalanceadas.
