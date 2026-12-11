# 5. Checklist para arrancar un proyecto

## Fase 0 · Entender el problema
- [ ] ¿Qué pregunta de negocio se responde o qué decisión se apoya?
- [ ] ¿Quién consume el resultado y en qué formato (dashboard, API, tabla, modelo)?
- [ ] ¿Con qué frecuencia y latencia se necesita (diario, horario, tiempo real)?
- [ ] ¿Qué fuentes de datos hay, cuánto volumen y en qué formato?

## Fase 1 · Modelo de datos
- [ ] Modelo conceptual: entidades y relaciones principales.
- [ ] Modelo lógico: atributos, PKs, FKs, cardinalidades.
- [ ] OLTP → normalizar a 3FN. Analítico → modelo dimensional.
- [ ] Declarar la **granularidad** de cada tabla de hechos.
- [ ] Decidir cómo tratar cambios históricos (SCD 1 / 2).
- [ ] Modelo físico: tipos, restricciones, índices, particiones.
- [ ] Diagrama ER + diccionario de datos.

## Fase 2 · Pipeline
- [ ] Estructura del repo (`src/`, `config/`, `tests/`, `data/` en `.gitignore`).
- [ ] Configuración y secretos fuera del código (`config.yaml`, `.env`).
- [ ] Extract: guardar raw inmutable con fecha de ingesta.
- [ ] Validate: esquema + reglas de calidad; definir qué hacer con errores.
- [ ] Transform: funciones puras y pequeñas.
- [ ] Load: estrategia (`append` / `overwrite` / `merge`) e **idempotencia**.
- [ ] Carga incremental si el volumen lo justifica.
- [ ] Logging en cada etapa (filas, duración).
- [ ] Orquestación / schedule.

## Fase 3 · Calidad y tests
- [ ] Tests unitarios de transformaciones (`pytest`).
- [ ] Tests de datos (unicidad, nulos, rangos, integridad referencial).
- [ ] CI que ejecute tests en cada push.

## Fase 4 · (Si hay ML)
- [ ] Baseline.
- [ ] Split sin fugas (temporal / estratificado / por grupos).
- [ ] Preprocesado dentro de un `Pipeline`.
- [ ] Tracking de experimentos (MLflow).
- [ ] Versionado de datos y modelo.
- [ ] Plan de despliegue y monitorización de drift.

## Fase 5 · Entrega
- [ ] README: cómo instalar, configurar y ejecutar.
- [ ] `requirements.txt` con versiones fijadas / Dockerfile.
- [ ] Documentación del modelo de datos y de las decisiones tomadas.
