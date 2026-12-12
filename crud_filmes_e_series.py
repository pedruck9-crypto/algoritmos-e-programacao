from typing import Optional
from enum import Enum
from pathlib import Path as FilePath
import hashlib
import secrets
import string
from fastapi import Body, FastAPI, HTTPException, Query, Path
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from db import (
    init_db, list_midias, get_midia,
    create_midia as db_create_midia,
    update_midia as db_update_midia,
    delete_midia as db_delete_midia,
    create_usuario, list_usuarios, username_exists, ensure_filme_ultimato,
)


app = FastAPI(
    title="CRUD de Filmes e Séries",
    description="API para gerenciar um catálogo de filmes e séries",
    version="1.0.0"
)

# Configurar CORS para permitir requisições do frontend HTML
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse, tags=["Home"])
def read_root():
    """Retorna a página inicial com interface de usuário."""
    with FilePath(__file__).with_name("index.html").open("r", encoding="utf-8") as f:
        return f.read()


init_db()


class MidiaCreate(BaseModel):
    titulo: str = Field(..., min_length=1, description="Título do filme ou série")
    
    class Tipo(str, Enum):
        filme = "filme"
        serie = "série"

    tipo: Tipo = Field(..., description="Tipo de mídia: filme ou série")
    genero: Optional[str] = Field(None, description="Gênero (ex: ficção, drama, ação)")
    ano: Optional[int] = Field(None, ge=1900, le=2100, description="Ano de lançamento")
    sinopse: Optional[str] = Field(None, description="Descrição breve do conteúdo")
    imagem_url: Optional[str] = Field(None, description="URL da imagem/poster do filme ou série")

    class Config:
        json_schema_extra = {
            "example": {
                "titulo": "Duna",
                "tipo": "filme",
                "genero": "ficção científica",
                "ano": 2021,
                "sinopse": "Em um futuro distante, o jovem Paul Atreides deve viajar para o planeta mais perigoso do universo para garantir o futuro de sua família e de seu povo.",
                "imagem_url": "https://example.com/duna-poster.jpg"
            }
        }


class MidiaUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, description="Título do filme ou série")
    tipo: Optional[MidiaCreate.Tipo] = Field(None, description="Tipo de mídia: filme ou série")
    genero: Optional[str] = Field(None, description="Gênero (ex: ficção, drama, ação)")
    ano: Optional[int] = Field(None, ge=1900, le=2100, description="Ano de lançamento")
    sinopse: Optional[str] = Field(None, description="Descrição breve do conteúdo")
    imagem_url: Optional[str] = Field(None, description="URL da imagem/poster do filme ou série")


def gerar_username() -> str:
    while True:
        username = f"cineuser{secrets.randbelow(900000) + 100000}"
        if not username_exists(username):
            return username


def gerar_senha(tamanho: int = 12) -> str:
    caracteres = string.ascii_letters + string.digits
    while True:
        senha = "".join(secrets.choice(caracteres) for _ in range(tamanho))
        if (any(c.islower() for c in senha)
                and any(c.isupper() for c in senha)
                and any(c.isdigit() for c in senha)):
            return senha


def hash_senha(senha: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        senha.encode("utf-8"), salt=salt, n=2**14, r=8, p=1
    )
    return f"scrypt${salt.hex()}${digest.hex()}"


@app.post("/credenciais/gerar", status_code=201, tags=["Credenciais"])
def gerar_credenciais():
    username = gerar_username()
    senha = gerar_senha()
    usuario_id = create_usuario(username, hash_senha(senha))
    ensure_filme_ultimato()
    return {
        "id": usuario_id,
        "username": username,
        "senha": senha,
        "aviso": "Guarde a senha: ela não será exibida novamente.",
    }


@app.get("/credenciais", tags=["Credenciais"])
def listar_credenciais():
    return list_usuarios()

@app.get("/midias", tags=["Mídias"])
def listar_midias(
    limit: int = Query(100, ge=1, le=1000, description="Máximo de itens a retornar"),
    offset: int = Query(0, ge=0, description="Deslocamento para paginação"),
    titulo: Optional[str] = Query(None, description="Busca parcial no título"),
    genero: Optional[str] = Query(None, description="Busca parcial no gênero"),
    tipo: Optional[str] = Query(None, description="Filtro por tipo (filme/série)")
):
    """Listar todas as mídias com suporte a paginação e filtros.
    
    Retorna uma lista de mídias ordenadas por ID.
    Use `limit` e `offset` para paginação.
    Use `titulo`, `genero` ou `tipo` para filtrar resultados.
    """
    return list_midias(limit=limit, offset=offset, titulo=titulo, genero=genero, tipo=tipo)

@app.get("/midias/{midia_id}", tags=["Mídias"])
def buscar_midia(midia_id: int = Path(..., ge=1, description="ID da mídia")):
    """Buscar uma mídia específica pelo ID."""
    row = get_midia(midia_id)
    if not row:
        raise HTTPException(status_code=404, detail=f"Mídia com ID {midia_id} não encontrada")
    return row

@app.post("/midias", status_code=201, tags=["Mídias"])
def criar_midia(midia: MidiaCreate):
    """Criar uma nova mídia (filme ou série) no banco."""
    midia_id = db_create_midia(midia.dict())
    ensure_filme_ultimato()
    return {"id": midia_id, **midia.dict()}

@app.put("/midias/{midia_id}", tags=["Mídias"])
def atualizar_midia(midia_id: int = Path(..., ge=1, description="ID da mídia"), dados: MidiaUpdate = Body(...)):
    """Atualizar campos de uma mídia existente.
    
    Envie apenas os campos que deseja alterar.
    """
    atual = get_midia(midia_id)
    if not atual:
        raise HTTPException(status_code=404, detail=f"Mídia com ID {midia_id} não encontrada")

    dados_dict = {k: v for k, v in dados.dict().items() if v is not None}
    if not dados_dict:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar fornecido")

    db_update_midia(midia_id, dados_dict)
    return {"mensagem": "Mídia atualizada com sucesso"}

@app.delete("/midias/{midia_id}", tags=["Mídias"])
def deletar_midia(midia_id: int = Path(..., ge=1, description="ID da mídia")):
    """Remover uma mídia do banco."""
    row = get_midia(midia_id)
    if not row:
        raise HTTPException(status_code=404, detail=f"Mídia com ID {midia_id} não encontrada")

    db_delete_midia(midia_id)
    return {"mensagem": f"Mídia com ID {midia_id} removida com sucesso"}


# Geração pública desativada por política de orçamento: não aceitar nem encaminhar
# chaves pessoais e não chamar nenhum provedor pago.
@app.post("/midias/{midia_id}/capa-ia", status_code=503, tags=["Mídias"])
def melhorar_capa_com_ia(midia_id: int = Path(..., ge=1, description="ID da mídia")):
    """Retornar indisponibilidade sem chamar serviço de geração de imagens."""
    raise HTTPException(
        status_code=503,
        detail="Melhoria de capa com IA indisponível na versão online.",
    )
