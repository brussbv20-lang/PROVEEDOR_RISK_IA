"""Limitador de intentos de login en memoria por proceso.
En despliegues con varias réplicas, sustituir por Redis o limitación en el proxy.
"""
from collections import defaultdict,deque
from time import monotonic
from threading import Lock
from app.core.config import LOGIN_RATE_LIMIT_ATTEMPTS,LOGIN_RATE_LIMIT_WINDOW_SECONDS
_attempts=defaultdict(deque); _lock=Lock()
def check_login_limit(client_key:str)->tuple[bool,int]:
    now=monotonic()
    with _lock:
        bucket=_attempts[client_key]
        while bucket and now-bucket[0]>=LOGIN_RATE_LIMIT_WINDOW_SECONDS: bucket.popleft()
        if len(bucket)>=LOGIN_RATE_LIMIT_ATTEMPTS: return False,max(1,int(LOGIN_RATE_LIMIT_WINDOW_SECONDS-(now-bucket[0])))
        bucket.append(now); return True,0
def reset_login_limit(client_key:str)->None:
    with _lock: _attempts.pop(client_key,None)
def clear_login_limits()->None:
    with _lock: _attempts.clear()
