from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class NameInput(RequestModel):
    nome: str = Field(min_length=1, max_length=128, strict=True, examples=["Maria da Silva"])

class DocumentInput(RequestModel):
    tipo: Literal["cpf", "cnpj"]
    valor: str = Field(min_length=1, max_length=128, strict=True, examples=["52998224725"])

class NameResult(BaseModel):
    nome_original: str
    nome_tratado: str
    nome_valido: bool
    status_nome: Literal["VALID_NAME", "INVALID_NAME"]
    motivo_nome_invalido: str

class DocumentResult(BaseModel):
    valid_doc: bool
    status: str
    notes: str | None

class HealthResult(BaseModel):
    status: Literal["ok"]
    version: str
