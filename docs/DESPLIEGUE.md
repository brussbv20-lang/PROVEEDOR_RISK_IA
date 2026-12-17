# Despliegue objetivo

## Servicios
- GitHub: repositorio del código.
- Supabase: PostgreSQL.
- Render: API FastAPI.
- Vercel: frontend React/Vite.

## Render
Usar el Blueprint render.yaml. Configurar DATABASE_URL con la cadena de conexión PostgreSQL de Supabase y CORS_ORIGINS con el dominio HTTPS del frontend. JWT_SECRET_KEY debe ser un secreto aleatorio y privado.

## Vercel
Configurar el directorio raíz como frontend, framework Vite y variable VITE_API_URL con el origen HTTPS de Render, sin /api/v1 ni barra final.

## Seguridad
No subir archivos .env. No copiar credenciales al código ni a los logs. Mantener los CSV originales GORELL fuera del repositorio público.
