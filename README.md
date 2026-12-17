# PROVEEDOR RISK IA

Sistema web para el análisis descriptivo de antecedentes sancionatorios de proveedores del Estado y clasificación de infracciones mediante Machine Learning.

## Arquitectura

- Backend: FastAPI, SQLAlchemy y Alembic.
- Frontend: React, TypeScript y Vite.
- Base de datos objetivo: PostgreSQL en Supabase.
- Despliegue objetivo: Render (API) y Vercel (frontend).

## Consideraciones metodológicas

El conjunto GORELL contiene proveedores sancionados. Los indicadores del sistema describen antecedentes históricos y no constituyen probabilidades validadas de incumplimiento futuro. Las etiquetas automáticas requieren validación humana. El entrenamiento final requiere etiquetas humanas validadas y separación de entrenamiento/prueba agrupada por RUC.

## Seguridad y datos

No se publican CSV originales, bases de datos locales, credenciales ni secretos. Configura las variables de entorno en cada plataforma de despliegue. Nunca subas archivos `.env`.

## Estado

Desarrollo en progreso. La preparación local y las pruebas reportadas no sustituyen una compilación y despliegue integrales en los servicios de producción.
