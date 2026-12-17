# Estado de PROVEEDOR RISK AI

## Repositorio
- URL: https://github.com/brussbv20-lang/PROVEEDOR_RISK_IA
- Rama: main
- Visibilidad: pública
- Árbol verificado: 117 rutas.

## Sincronización realizada
- Backend 1.8: API FastAPI, autenticación JWT, roles, modelos SQLAlchemy, servicios de proveedores/sanciones, dashboard, importador GORELL, reportes CSV/XLSX/PDF, integración ML con registro y huella SHA-256, migraciones Alembic, script de bootstrap del administrador, pipeline de entrenamiento offline y pruebas.
- Frontend 1.3: React + TypeScript + Vite, login, dashboard, proveedores, sanciones, módulo ML, reportes, usuarios, cliente API con JWT, estilos responsive y configuración Vercel.
- Configuración: Render Blueprint, Docker Compose, variables de entorno de ejemplo, documentación de despliegue y reglas de exclusión.

## Protección del repositorio público
Se revisó el árbol GitHub y no se encontraron rutas de CSV GORELL, archivos .env, bases de datos SQLite ni artefactos serializados de modelos. Los directorios data y ml_artifacts contienen solo placeholders y ejemplos seguros. Los datos originales y procesados deben permanecer en almacenamiento privado autorizado.

## Validaciones disponibles
- El paquete original Backend 1.8 fue ejecutado en entorno local completo: 28 pruebas aprobadas.
- El árbol de archivos del repositorio se verificó mediante la API de GitHub.
- No se ha podido ejecutar npm install/build del frontend en este entorno debido a timeout de instalación de dependencias.
- No se ha realizado despliegue real en Render, Supabase ni Vercel.

## Pendiente antes de producción
1. Clonar el repositorio y ejecutar la suite de pruebas del propio checkout.
2. Ejecutar npm install y npm run build con Node.js 20 o superior.
3. Verificar migraciones sobre una instancia PostgreSQL/Supabase.
4. Configurar secretos en Render y VITE_API_URL en Vercel.
5. Importar datos GORELL desde almacenamiento privado autorizado.
6. Validar manualmente las etiquetas antes de entrenar y aprobar modelos.

## Advertencia metodológica
La fuente GORELL contiene proveedores sancionados y no aporta un grupo de proveedores no sancionados. Los indicadores son históricos/descriptivos, no probabilidades validadas de incumplimiento futuro. Las etiquetas automáticas no son verdad terreno. El entrenamiento exige etiquetas humanas validadas y partición agrupada por RUC.
