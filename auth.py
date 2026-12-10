"""Shared public demo credential for stateless validation."""
from secrets import compare_digest
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.responses import JSONResponse

PUBLIC_TOKEN = "selfcore_public_demo_v1"
bearer = HTTPBearer(auto_error=False, description="Public demo token: selfcore_public_demo_v1")

def require_token(credentials: HTTPAuthorizationCredentials | None = Security(bearer)):
    if credentials is None or credentials.scheme.lower() != "bearer" or not compare_digest(credentials.credentials.encode(), PUBLIC_TOKEN.encode()):
        raise HTTPException(401, "A valid public demo bearer token is required", headers={"WWW-Authenticate": "Bearer"})

class MCPTokenGuard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            value = headers.get(b"authorization", b"").decode("latin-1")
            parts = value.split()
            if len(parts) != 2 or parts[0].lower() != "bearer" or not compare_digest(parts[1].encode(), PUBLIC_TOKEN.encode()):
                response = JSONResponse({"detail": "A valid public demo bearer token is required"}, status_code=401, headers={"WWW-Authenticate": "Bearer"})
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)
