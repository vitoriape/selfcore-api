from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from main import app, VERSION

client = TestClient(app, headers={"Authorization": "Bearer selfcore_public_demo_v1"})

@pytest.mark.parametrize("tipo,valor", [("cpf", "52998224725"), ("cpf", "12345678909"), ("cnpj", "11222333000181"), ("cnpj", "12ABC34501DE35"), ("cnpj", "12abc34501de35")])
def test_valid_documents(tipo, valor):
    r = client.post("/validations/document", json={"tipo":tipo,"valor":valor})
    assert r.status_code == 200
    assert r.json() == {"valid_doc": True, "status": tipo.upper()+"_VALID", "notes":None}

@pytest.mark.parametrize("tipo,valor", [("cpf","11111111111"),("cpf","52998224724"),("cpf","５２９９８２２４７２５"),("cpf","529.982.247-25"),("cnpj","11222333000180"),("cnpj","AAAAAAAAAAAA00"),("cnpj","12ABC34501DE３５"),("cnpj","12.ABC.345/01DE-35")])
def test_invalid_documents(tipo, valor):
    r=client.post("/validations/document", json={"tipo":tipo,"valor":valor})
    assert r.status_code==200
    assert r.json()["valid_doc"] is False

@pytest.mark.parametrize("nome",["Maria da Silva","Ana Silvia","João dos Santos","Jean-Luc","O'Connor"])
def test_names(nome):
    r=client.post("/validations/name",json={"nome":nome})
    assert r.status_code==200
    assert r.json()["nome_valido"] is True

def test_name_normalization():
    r=client.post("/validations/name",json={"nome":"  maria   DA silva "}).json()
    assert r["nome_tratado"]=="Maria da Silva"
    assert r["status_nome"]=="VALID_NAME"

@pytest.mark.parametrize("nome",["A","123","Ana <script>","-Ana","Ana--Maria","quero um boleto","ana@example.com"])
def test_invalid_names(nome):
    assert client.post("/validations/name",json={"nome":nome}).json()["nome_valido"] is False

@pytest.mark.parametrize("path,body",[("name",{"nome":123}),("name",{"nome":None}),("name",{"nome":"x"*129}),("name",{"nome":"Ana","extra":True}),("document",{"tipo":"passport","valor":"123"}),("document",{"tipo":"cpf","valor":123}),("document",{})])
def test_strict_requests(path,body):
    assert client.post("/validations/"+path,json=body).status_code==422

def test_health_and_schema():
    assert client.get("/health").json()=={"status":"ok","version":VERSION}
    schema=client.get("/openapi.json").json()
    assert schema["info"]["title"] == "Selfcore API"
    assert schema["info"]["version"] == VERSION
    assert "selfcore_public_demo_v1" in schema["tags"][0]["description"]
    assert set(schema["paths"])=={"/health","/validations/name","/validations/document"}
    assert schema["x-tagGroups"]==[{"name":"Home", "tags":["About"]},{"name":"General","tags":["Validations"]},{"name":"Health","tags":["Server"]}]
    assert schema["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
    assert client.get("/health/db").status_code==404

def test_documentation_assets_and_scope():
    assert client.get("/").url.path=="/docs"
    for path in ["/docs","/static/style.css","/static/docs.js","/assets/selfcore-symbol.svg"]:
        assert client.get(path).status_code==200
    html=client.get("/docs").text
    assert "Selfcore API" in html
    assert not any(s in html.lower() for s in ["database","sql server","cecilia","personal-api","deployment"])
    assert "cdn" not in html

def test_single_version_source_and_free_plan():
    root=Path(__file__).resolve().parents[1]
    assert (root/"VERSION").read_text().strip()==VERSION
    assert f"## [{VERSION}] - " in (root/"CHANGELOG.md").read_text()
    config=(root/"render.yaml").read_text()
    assert "plan: free" in config and "--port $PORT --workers 1" in config
    assert "databases:" not in config

@pytest.mark.parametrize("token", [None, "wrong", "Bearer wrong", "Basic selfcore_public_demo_v1", "Bearer \u2603"])
def test_authentication(token):
    anonymous = TestClient(app)
    headers = {} if token is None else {"Authorization": token.encode("utf-8")}
    for path in ["/validations/name", "/validations/document", "/mcp/"]:
        response = anonymous.post(path, json={}, headers=headers)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"
    assert anonymous.get("/health").status_code == 200
    assert anonymous.get("/openapi.json").status_code == 200
