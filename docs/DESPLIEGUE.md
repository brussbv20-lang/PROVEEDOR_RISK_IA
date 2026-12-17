# Despliegue de PROVEEDOR RISK AI

## Arquitectura

- GitHub: código fuente.
- Supabase: PostgreSQL.
- Render: API FastAPI (root directory backend).
- Vercel: frontend Vite (root directory frontend).

## 1. Supabase

1. Crea un proyecto PostgreSQL.
2. Copia la cadena de conexión de PostgreSQL desde Project Settings / Database.
3. Mantén la contraseña privada. No la escribas en GitHub ni en este archivo.
4. Para Render, utiliza la cadena URI PostgreSQL con SSL requerido. La API normaliza postgresql:// a postgresql+psycopg://.

## 2. Render

1. Crea un Web Service desde el repositorio PROVEEDOR_RISK_IA o utiliza el Blueprint render.yaml.
2. Root Directory: backend.
3. Build Command: pip install -r requirements.txt.
4. Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT.
5. Health Check: /api/v1/health/ready.
6. Configura DATABASE_URL con la conexión de Supabase.
7. Configura JWT_SECRET_KEY como secreto aleatorio de al menos 32 caracteres.
8. Configura CORS_ORIGINS con el dominio Vercel exacto, por ejemplo https://tu-app.vercel.app.
9. Configura ENVIRONMENT=production y API_PREFIX=/api/v1.

No publiques secretos. En el plan gratuito de Render el servicio puede entrar en suspensión por inactividad y tardar en despertar.

## 3. Vercel

1. Importa el repositorio.
2. Root Directory: frontend.
3. Framework preset: Vite.
4. Configura VITE_API_URL con el origen HTTPS de Render, sin /api/v1 ni barra final.
5. Despliega. El cliente frontend agrega automáticamente /api/v1 a ese origen.

## 4. Migraciones y primer administrador

Antes de usar la API, aplica migraciones Alembic en el entorno backend con DATABASE_URL configurada:

alembic upgrade head

Crea el primer administrador mediante variables de entorno temporales ADMIN_EMAIL y ADMIN_PASSWORD y ejecuta:

python -m scripts.create_admin

No existe una cuenta ni contraseña predeterminada. Retira las variables temporales después de crear el usuario.

## 5. Datos GORELL

Los CSV originales y derivados se mantienen fuera de este repositorio público. Coloca los archivos autorizados en los directorios privados esperados por el importador:

- data/processed/GORELL_infracciones_detalle.csv
- data/processed/GORELL_registros_principales_limpios.csv
- data/training/GORELL_infracciones_clasificadas_propuesta.csv

No subas archivos con RUC o razón social a GitHub público. El importador requiere los archivos locales y la ruta de datos debe estar disponible para el servicio.

## 6. Verificación

- GET /api/v1/health/live comprueba que el proceso responde.
- GET /api/v1/health/ready comprueba conexión a base de datos.
- Revisa CORS, login, permisos por rol, búsquedas y exportaciones.
- Ejecuta pruebas backend y build frontend antes de habilitar tráfico real.

## Planes gratuitos

Los planes gratuitos tienen límites y condiciones que pueden cambiar. Render puede suspender servicios inactivos; Supabase puede pausar proyectos inactivos y tiene cuotas de almacenamiento/egress. Confirma las condiciones vigentes en cada proveedor antes de comprometer disponibilidad de producción.
