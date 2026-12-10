"""Selfcore API: stateless validation and process health."""
from pathlib import Path
import re
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from auth import PUBLIC_TOKEN, require_token, MCPTokenGuard
from mcp_server import create_mcp
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.utils import get_openapi
from schemas.validations import NameInput, DocumentInput, NameResult, DocumentResult, HealthResult
from services.namevalid import validate_name
from services.docvalid import validate_cpf, validate_cnpj

ROOT = Path(__file__).resolve().parent
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", VERSION):
    raise RuntimeError("VERSION must contain a stable semantic version")
mcp, mcp_transport = create_mcp(VERSION)

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

ABOUT = """
# About

Name normalization and Brazilian CPF / CNPJ checksum validation. Requests are processed in memory and are not stored by the application. A valid checksum does not establish identity or registration.

## Authentication

Use this **public demo token** to test the REST endpoints or connect an AI client:

`selfcore_public_demo_v1`

Send `Authorization: Bearer selfcore_public_demo_v1`. This shared credential is intentionally public and does not provide private access. Use synthetic examples in the tester.

## AI / MCP

Connect a Streamable HTTP client to `/mcp/` on this service, using the same Authorization header. Available tools: `validate_name`, `validate_document`, and `service_health`.

All tools are stateless and read-only. Name arguments: `name`. Document arguments: `document_type` (`cpf` or `cnpj`) and `value`. REST field names remain unchanged for compatibility.
"""
app = FastAPI(lifespan=lifespan, title="Selfcore API", version=VERSION, description="Stateless name and Brazilian document validation.", docs_url=None, redoc_url=None)
app.mount("/mcp", MCPTokenGuard(mcp_transport))
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="assets")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")

@app.get("/docs", include_in_schema=False)
def docs():
    return FileResponse(ROOT / "static/index.html")

@app.post("/validations/name", dependencies=[Depends(require_token)], response_model=NameResult, tags=["Validations"], operation_id="validarNome", summary="Validate Name", description="Validate and format a personal name. Returns the original value, normalized casing and a validation result.")
def name(body: NameInput):
    return validate_name(body.nome)

@app.post("/validations/document", dependencies=[Depends(require_token)], response_model=DocumentResult, tags=["Validations"], operation_id="validarDocumento", summary="Validate Document", description="Validate unformatted CPF or numeric/alphanumeric CNPJ check digits. This does not verify identity or registration.")
def document(body: DocumentInput):
    valid, status, notes = (validate_cpf if body.tipo == "cpf" else validate_cnpj)(body.valor)
    return {"valid_doc": valid, "status": status, "notes": notes}

@app.get("/health", response_model=HealthResult, tags=["Server"], operation_id="checkService", summary="Service Status", description="Check whether the API process is responding.")
def health():
    return {"status": "ok", "version": VERSION}

def grouped_openapi():
    if app.openapi_schema is None:
        schema = get_openapi(title=app.title, version=app.version, description=app.description, routes=app.routes)
        schema["x-tagGroups"] = [{"name":"Home", "tags":["About"]}, {"name":"General", "tags":["Validations"]}, {"name":"Health", "tags":["Server"]}]
        schema["tags"] = [{"name": "About", "description": ABOUT.replace("# About", "", 1)}, {"name": "Validations", "description": "Name normalization and document checksum services."}, {"name": "Server", "description": "Process availability."}]
        examples = {"/validations/name": {"nome": "Maria da Silva"}, "/validations/document": {"tipo": "cpf", "valor": "52998224725"}}
        for path, body in examples.items():
            import json
            operation = schema["paths"][path]["post"]
            operation["requestBody"]["content"]["application/json"]["example"] = body
            result = validate_name(body["nome"]) if "nome" in body else {"valid_doc": True, "status": "CPF_VALID", "notes": None}
            operation["responses"]["200"]["content"]["application/json"]["example"] = result
            operation["responses"]["401"] = {"description": "Missing or invalid public demo bearer token"}
            operation["x-codeSamples"] = [{"lang": "Shell", "label": "cURL", "source": f"curl -X POST '{path}' -H 'Authorization: Bearer {PUBLIC_TOKEN}' -H 'Content-Type: application/json' -d '{json.dumps(body)}'"}]
        app.openapi_schema = schema
    return app.openapi_schema
app.openapi = grouped_openapi
