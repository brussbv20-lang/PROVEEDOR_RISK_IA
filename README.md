# PROVEEDOR RISK AI

Aplicación web para consultar antecedentes sancionatorios históricos de proveedores del Estado y clasificar descripciones de infracciones, desarrollada con FastAPI, React y Machine Learning.

## Arquitectura

- Backend: FastAPI, SQLAlchemy 2, Alembic, JWT y PostgreSQL.
- Frontend: React 18, TypeScript, Vite y Recharts.
- Base de datos objetivo: Supabase PostgreSQL.
- Despliegue objetivo: Render (API) y Vercel (frontend).

## Estructura

backend/app contiene api/routes, core, database, models, schemas, services, machine_learning, preprocessing, evaluation, robustness y reports. frontend/src contiene components, layouts, pages, services, hooks y types. data se reserva para datasets locales privados excluidos de Git. ml_artifacts contiene placeholders; no publicar modelos entrenados.

## Ejecución local

1. Copia .env.example a .env y configura valores locales. Nunca publiques .env.
2. Instala backend: pip install -r backend/requirements.txt.
3. Ejecuta migraciones desde backend: alembic upgrade head.
4. Inicia API desde backend: uvicorn app.main:app --reload.
5. Instala frontend: cd frontend && npm install.
6. Inicia Vite: npm run dev.

## Despliegue

Consulta docs/DESPLIEGUE.md. Render necesita DATABASE_URL, JWT_SECRET_KEY y CORS_ORIGINS. Vercel necesita VITE_API_URL con el origen HTTPS de Render. Los secretos se configuran en los paneles de cada servicio, nunca en el repositorio.

## Datos y privacidad

Este repositorio es público. Los CSV originales, los CSV procesados, las propuestas de clasificación, las bases de datos locales y los registros con RUC o razón social no se publican. Mantén los datos GORELL en almacenamiento privado autorizado. No subas archivos .env, tokens, contraseñas ni credenciales.

## Advertencias metodológicas

La fuente GORELL utilizada contiene proveedores sancionados; no incluye un grupo de proveedores no sancionados. Los indicadores son descriptivos e históricos y no constituyen probabilidades validadas de incumplimiento futuro. Las etiquetas automáticas son propuestas, no verdad terreno. El entrenamiento final exige etiquetas humanas validadas, TF-IDF ajustado solo con entrenamiento y partición agrupada por RUC para evitar fuga de información.

Los modelos obligatorios son Decision Tree, Random Forest y SVM. La inferencia permanece bloqueada hasta que el registro de modelos indique validación y aprobación explícitas, y la huella SHA-256 del artefacto coincida.

## Estado

Backend 1.8 y Frontend 1.3 sincronizados en el repositorio. La validación final de producción sigue pendiente: ejecutar la suite desde el checkout, compilar el frontend, probar migraciones en PostgreSQL y verificar el despliegue real. Consulta docs/ESTADO_PROYECTO.md.

## Documentación académica

- [Informe académico alineado con la rúbrica de Desarrollo de Aplicación ML](docs/INFORME_ACADEMICO_RUBRICA_ML.md)
