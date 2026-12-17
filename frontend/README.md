# Frontend 1.3

React 18 + TypeScript + Vite. El panel incluye inicio de sesión, dashboard, consulta de proveedores, sanciones, estado ML, exportaciones y administración de usuarios.

## Desarrollo

1. npm install
2. Copiar .env.example a .env.local
3. npm run dev

Vite utiliza el proxy /api hacia http://localhost:8000 por defecto. Para producción, configurar VITE_API_URL con el origen HTTPS de Render, sin ruta ni query.
