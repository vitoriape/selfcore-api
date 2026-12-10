# Changelog

## [2.0.0] - 2026-12-10

- Add dark ReDoc reference with an interactive request tester.
- Require the documented public demo bearer token on validation endpoints.
- Add authenticated, stateless Streamable HTTP MCP validation tools at `/mcp/`.
- Keep validation request and response fields compatible with version 1.

## [1.0.0] - 2026-12-10

- Name and CPF/CNPJ validation services with stable request and response fields.
- Service health endpoint and generated OpenAPI contract.
- Minimal dark API documentation with request explorer and mobile navigation.
- Render Free web-service configuration with a single worker.
- Shared semantic version for API metadata, documentation and health results.

## Versioning

Use `MAJOR.MINOR.PATCH`: breaking contracts increase MAJOR; compatible operations increase MINOR; fixes and documentation improvements increase PATCH. Update `VERSION` and this changelog in the same commit. Tag releases as `vMAJOR.MINOR.PATCH`, titled `selfcore-api MAJOR.MINOR.PATCH`, with changelog and compare links.
