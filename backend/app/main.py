from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from app.core.config import APP_NAME, API_PREFIX, ENVIRONMENT, CORS_ORIGINS, TRUSTED_HOSTS
from app.api.routes import auth, health, providers, dashboard, ml, sanctions, admin, reports
from app.services.admin_bootstrap import bootstrap_admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Optional: creates the initial admin once; never overwrites an existing account.
    bootstrap_admin()
    yield

app = FastAPI(lifespan=lifespan, title=APP_NAME, version="0.4.0", description="API para análisis histórico de sanciones GORELL. Los antecedentes describen datos históricos y no representan probabilidades de incumplimiento futuro.", docs_url=None if ENVIRONMENT == "production" else "/docs", redoc_url=None if ENVIRONMENT == "production" else "/redoc", openapi_url=None if ENVIRONMENT == "production" else "/openapi.json")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True, allow_methods=["GET","POST","PUT","PATCH","DELETE","OPTIONS"], allow_headers=["Authorization","Content-Type","Accept","X-Request-ID"], expose_headers=["Content-Disposition","X-Request-ID"])
if TRUSTED_HOSTS:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=TRUSTED_HOSTS)

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    if ENVIRONMENT == "production":
        response.headers["Content-Security-Policy"]="default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        response.headers["Strict-Transport-Security"]="max-age=31536000; includeSubDomains"
    else:
        response.headers["Content-Security-Policy"]="default-src 'self'; frame-ancestors 'none'; base-uri 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data:"
    return response

for route in [health.router,auth.router,providers.router,sanctions.router,admin.router,dashboard.router,ml.router,reports.router]:
    app.include_router(route,prefix=API_PREFIX)

@app.get("/")
def root():
    return {"name":APP_NAME,"docs":None if ENVIRONMENT=="production" else "/docs","api_prefix":API_PREFIX}
