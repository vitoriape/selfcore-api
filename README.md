# Selfcore API <img src="assets/selfcore-symbol.svg" width="48" height="48" align="right" alt="Selfcore API"/>

![Project](https://img.shields.io/badge/project-selfcore--api-475569?style=flat-square) ![Python](https://img.shields.io/badge/Python-3.12-3776ab?style=flat-square) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=flat-square) ![Render](https://img.shields.io/badge/Render-Free-475569?style=flat-square)

<details>
<summary><strong>☰ Index</strong></summary>

- [About](#about)
- [Authentication and AI clients](#authentication-and-ai-clients)
- [Local Development](#local-development)
- [Architecture](#architecture)
- [Render Deployment](#render-deployment)
- [Validation](#validation)
- [Version Control](#version-control)
- [Project Structure](#project-structure)

</details>

## About

A lightweight FastAPI service for name validation, Brazilian document checksums and API health. Its dark documentation interface includes an interactive request explorer and grouped navigation. The API UI at `/docs` is the endpoint reference.

Validation results describe syntax and check digits, not identity or registration status. Requests are processed in memory; application code does not persist submitted values. Validation REST endpoints and MCP require the intentionally public demo credential documented below.

## Authentication and AI clients

Public demo token: `selfcore_public_demo_v1`

Send `Authorization: Bearer selfcore_public_demo_v1` to validation endpoints. Health, documentation and OpenAPI remain public. This shared token is for testing stateless services; it is not a private security boundary. Use synthetic inputs.

```bash
curl -X POST https://selfcore-api.onrender.com/validations/name \
  -H 'Authorization: Bearer selfcore_public_demo_v1' \
  -H 'Content-Type: application/json' -d '{"nome":"Maria da Silva"}'
```

### MCP

Use a Streamable HTTP client with URL `https://selfcore-api.onrender.com/mcp/` and the same Authorization header. Substitute your Render service hostname if different. No OAuth flow or private credential is required.

| Tool | Arguments | Result |
| --- | --- | --- |
| `validate_name` | `name`: string, 1–128 characters | Normalized name and validation result |
| `validate_document` | `document_type`: `cpf` or `cnpj`; `value`: string, 1–128 characters | Checksum result |
| `service_health` | None | Process status and version |

Tools reuse the REST validation services and are read-only, with no database, filesystem or command access. The server uses stateless JSON Streamable HTTP in the same web process. DNS rebinding protection permits local development and the Render hostname supplied by `RENDER_EXTERNAL_HOSTNAME`. Custom domains require updating that allowlist.

## Local Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs. In Command Prompt, activate with `.venv\Scripts\activate.bat`.

## Architecture

```text
HTTP request → Pydantic models → Validation services → JSON response
                  FastAPI → OpenAPI → Documentation interface
```

The service uses FastAPI, Pydantic and Uvicorn. Static documentation assets are served by the same process; no CDN scripts, ODBC driver, Docker build or storage service is required.

## Render Deployment

Connect this repository as a Blueprint using `render.yaml`, or create a Python Web Service with these settings:

| Setting | Value |
| --- | --- |
| Plan | Free |
| Branch | main |
| Build | `pip install -r requirements.txt` |
| Start | `uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1` |
| Health check | `/health` |
| Python | 3.12.12 |

The included Blueprint preserves a single free web service with no secrets or attached services. Render Free instances sleep after 15 idle minutes; the next request can take about a minute to start. See [Render's free-service documentation](https://render.com/docs/free). The UI does not poll in the background to keep an instance awake.

For an existing Render service, connect the new repository in its settings and redeploy; confirm build/start commands and the health path. Creating the GitHub repository does not create or change a Render service.

## Validation

```powershell
python -m pytest -q
python scripts/check_version.py
```

<details>
<summary><strong>Development checks</strong></summary>

Optional desktop/mobile browser checks use an installed Microsoft Edge:

```powershell
python -m pip install playwright
# With the local API running on port 8827:
python scripts/smoke_ui.py
```

Set `SELFCORE_URL` to test another local URL. Browser screenshots are written to Git-ignored `artifacts/`. Playwright is a local verification dependency, not a production requirement.

Tests exercise real request models and validation outcomes, numeric/alphanumeric CNPJ, invalid and Unicode inputs, API health, documentation contracts and synchronized versions. Fixtures are synthetic. No production service is contacted.

Before changing a request or response, review the public contract and update tests. Document validation accepts unformatted values; names are normalized and checked against the service rules. The request field names remain `nome`, `tipo` and `valor` for integration compatibility.

</details>

## Version Control

`VERSION` is the authoritative application version. FastAPI metadata, OpenAPI, `/health` and the UI read it directly. The [changelog](CHANGELOG.md#versioning) defines semantic version increments and release naming.

Commit `VERSION`, the matching changelog entry and related implementation together. Tag releases as `v2.0.0`; the release title is `selfcore-api 2.0.0`. Release notes link to the changelog and compare view. Never replace an existing release tag.

## Project Structure

| Path | Responsibility |
| --- | --- |
| `main.py` | App, endpoints and OpenAPI metadata |
| `services/` | Pure validation logic |
| `schemas/` | Request and response models |
| `static/`, `assets/` | Dark documentation UI and project symbol |
| `tests/`, `scripts/` | Contract checks and version validation |
| `VERSION`, `CHANGELOG.md` | Application version and history |
| `render.yaml` | Free Python web-service configuration |

---

[Releases](https://github.com/vitoriape/selfcore-api/releases) · [Changelog](CHANGELOG.md) · [License](LICENSE)
