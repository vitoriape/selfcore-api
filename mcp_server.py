"""Stateless MCP tools backed by the same services as REST."""
import os
from typing import Annotated, Literal
from pydantic import Field
from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from mcp.server.transport_security import TransportSecuritySettings
from services.namevalid import validate_name as check_name
from services.docvalid import validate_cpf, validate_cnpj

Text = Annotated[str, Field(strict=True, min_length=1, max_length=128)]

def create_mcp(version):
    server = MCPServer("Selfcore API", version=version, instructions="Validate personal names and Brazilian document check digits. Results do not establish identity or registration. Use synthetic examples when testing.")
    annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

    @server.tool(annotations=annotations)
    def validate_name(name: Text) -> dict:
        """Validate and normalize a personal name."""
        return check_name(name)

    @server.tool(annotations=annotations)
    def validate_document(document_type: Literal["cpf", "cnpj"], value: Text) -> dict:
        """Validate an unformatted CPF or numeric/alphanumeric CNPJ checksum."""
        valid, status, notes = (validate_cpf if document_type == "cpf" else validate_cnpj)(value)
        return {"valid_doc": valid, "status": status, "notes": notes}

    @server.tool(annotations=annotations)
    def service_health() -> dict:
        """Return API process health and version."""
        return {"status": "ok", "version": version}

    hosts = ["localhost:*", "127.0.0.1:*", "testserver", "selfcore-api.onrender.com"]
    hostname = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
    if hostname:
        hosts.append(hostname)
    transport = server.streamable_http_app(streamable_http_path="/", stateless_http=True, json_response=True, max_request_body_size=65536, transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True, allowed_hosts=hosts, allowed_origins=["http://localhost:*", "http://127.0.0.1:*", "https://selfcore-api.onrender.com"] + ([f"https://{hostname}"] if hostname else [])))
    return server, transport
