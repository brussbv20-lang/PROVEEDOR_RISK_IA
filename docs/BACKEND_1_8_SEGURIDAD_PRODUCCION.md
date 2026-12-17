# Backend 1.8 — seguridad y producción

- Contraseñas con PBKDF2-HMAC-SHA256 y salt aleatorio.
- JWT con expiración configurada; el cierre de sesión es client-side y no revoca inmediatamente el token.
- Roles admin, analyst y viewer en endpoints protegidos.
- Límite de intentos de login en memoria por proceso; para varias réplicas, usar Redis o limitación en proxy.
- Cabeceras de seguridad y CORS explícito en producción.
- No se crea un usuario administrador predeterminado.
- No entrenar ni habilitar inferencia sin etiquetas humanas validadas y artefactos verificados.

Antes de producción, configurar secretos fuertes y revisar la configuración de hosts/CORS.
