"""Exercise the published Streamable HTTP transport with the official client."""
import asyncio
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
import httpx
import httpx2
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from services.namevalid import validate_name
from services.docvalid import validate_cnpj

@pytest.fixture(scope="module")
def server_url():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    process = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(port)], cwd=Path(__file__).resolve().parents[1], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            if process.poll() is not None:
                pytest.fail("API process stopped before startup")
            try:
                if httpx.get(url + "/health", timeout=1).status_code == 200:
                    break
            except httpx.TransportError:
                pass
            time.sleep(0.1)
        else:
            pytest.fail("API did not start")
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)

def test_mcp_tools_and_contracts(server_url):
    async def exercise():
        async with httpx2.AsyncClient(headers={"Authorization": "Bearer selfcore_public_demo_v1"}) as http:
            async with streamable_http_client(server_url + "/mcp/", http_client=http) as streams:
                async with ClientSession(*streams) as session:
                    initialized = await session.initialize()
                    assert initialized.server_info.name == "Selfcore API"
                    tools = (await session.list_tools()).tools
                    assert {tool.name for tool in tools} == {"validate_name", "validate_document", "service_health"}
                    assert all(tool.annotations.read_only_hint for tool in tools)
                    name = await session.call_tool("validate_name", {"name": "  maria   DA silva "})
                    assert not name.is_error
                    assert json.loads(name.content[0].text) == validate_name("  maria   DA silva ")
                    document = await session.call_tool("validate_document", {"document_type": "cnpj", "value": "12ABC34501DE35"})
                    valid, status, notes = validate_cnpj("12ABC34501DE35")
                    assert json.loads(document.content[0].text) == {"valid_doc": valid, "status": status, "notes": notes}
                    health = await session.call_tool("service_health", {})
                    assert json.loads(health.content[0].text) == httpx.get(server_url + "/health").json()
                    for tool, arguments in [("validate_name", {"name": 123}), ("validate_name", {"name": "x" * 129}), ("validate_document", {"document_type": "passport", "value": "123"}), ("missing_tool", {})]:
                        assert (await session.call_tool(tool, arguments)).is_error
    asyncio.run(exercise())

def test_mcp_auth_and_host_guard(server_url):
    for method in ["GET", "POST", "DELETE"]:
        assert httpx.request(method, server_url + "/mcp/").status_code == 401
    response = httpx.post(server_url + "/mcp/", headers={"Authorization": "Bearer selfcore_public_demo_v1", "Host": "untrusted.example", "Accept": "application/json, text/event-stream"}, json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}})
    assert response.status_code == 421
