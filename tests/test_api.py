import re

import pytest
from fastapi.testclient import TestClient

import db


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "teste.db"))
    from crud_filmes_e_series import app

    db.init_db()
    with TestClient(app) as test_client:
        yield test_client


def test_crud_completo_de_midia(client):
    criado = client.post(
        "/midias",
        json={
            "titulo": "Duna",
            "tipo": "filme",
            "genero": "ficção científica",
            "ano": 2021,
        },
    )
    assert criado.status_code == 201
    midia_id = criado.json()["id"]

    listado = client.get("/midias?titulo=Duna")
    assert listado.status_code == 200
    assert listado.json()[0]["titulo"] == "Duna"

    atualizado = client.put(
        f"/midias/{midia_id}",
        json={"titulo": "Duna: Parte Um"},
    )
    assert atualizado.status_code == 200

    buscado = client.get(f"/midias/{midia_id}")
    assert buscado.json()["titulo"] == "Duna: Parte Um"

    removido = client.delete(f"/midias/{midia_id}")
    assert removido.status_code == 200
    assert client.get(f"/midias/{midia_id}").status_code == 404


def test_geracao_de_credenciais(client):
    resposta = client.post("/credenciais/gerar")

    assert resposta.status_code == 201
    credencial = resposta.json()
    senha = credencial["senha"]
    assert re.fullmatch(r"cineuser\d{6}", credencial["username"])
    assert len(senha) == 12
    assert any(caractere.islower() for caractere in senha)
    assert any(caractere.isupper() for caractere in senha)
    assert any(caractere.isdigit() for caractere in senha)

    usuarios = client.get("/credenciais")
    assert usuarios.status_code == 200
    assert usuarios.json()[0]["username"] == credencial["username"]
    assert "senha" not in usuarios.json()[0]
    assert "senha_hash" not in usuarios.json()[0]


def test_validacao_rejeita_tipo_invalido(client):
    resposta = client.post(
        "/midias", json={"titulo": "Exemplo", "tipo": "documentário"}
    )

    assert resposta.status_code == 422


def test_cria_ultimato_depois_de_credencial_e_midia(client):
    assert client.post("/credenciais/gerar").status_code == 201
    assert client.post(
        "/midias", json={"titulo": "Interestelar", "tipo": "filme"}
    ).status_code == 201

    filmes = client.get("/midias?titulo=Vingadores").json()
    assert len(filmes) == 1
    assert filmes[0]["titulo"] == "Vingadores: Ultimato"
    assert filmes[0]["tipo"] == "filme"
    assert filmes[0]["imagem_url"] == db.ULTIMATO_IMAGE_URL


def test_ultimato_nao_e_duplicado(client):
    client.post("/credenciais/gerar")
    client.post("/midias", json={"titulo": "Matrix", "tipo": "filme"})
    client.post("/midias", json={"titulo": "Avatar", "tipo": "filme"})

    filmes = client.get("/midias?titulo=Vingadores").json()
    assert len(filmes) == 1

def test_interface_independe_da_pasta_de_trabalho(client, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "CRUD de Filmes e Séries" in resposta.text


def test_imagem_ultimato_antigo_e_preenchida_sem_duplicar(client):
    midia_id = db.create_midia({"titulo": "Vingadores: Ultimato", "tipo": "filme"})
    db.init_db()
    db.init_db()
    filmes = client.get("/midias?titulo=Vingadores").json()
    assert len(filmes) == 1
    assert filmes[0]["id"] == midia_id
    assert filmes[0]["imagem_url"] == db.ULTIMATO_IMAGE_URL


def test_imagem_personalizada_ultimato_e_preservada(client):
    url = "https://example.com/capa-escolhida.jpg"
    midia_id = db.create_midia({"titulo": "Vingadores: Ultimato", "tipo": "filme", "imagem_url": url})
    db.init_db()
    assert db.get_midia(midia_id)["imagem_url"] == url


def test_filtros_e_paginacao_sao_aplicados(client):
    for titulo, genero, tipo in [
        ("Duna", "Ficção científica", "filme"),
        ("Duna: Parte Dois", "Ficção científica", "filme"),
        ("Fundação", "Ficção científica", "série"),
        ("O Poderoso Chefão", "Drama", "filme"),
    ]:
        resposta = client.post(
            "/midias",
            json={"titulo": titulo, "genero": genero, "tipo": tipo},
        )
        assert resposta.status_code == 201

    filtradas = client.get(
        "/midias?titulo=Duna&genero=Ficção&tipo=filme&limit=1&offset=1"
    )
    assert filtradas.status_code == 200
    assert [midia["titulo"] for midia in filtradas.json()] == ["Duna: Parte Dois"]


def test_consulta_e_exclusao_de_id_inexistente_retorna_404(client):
    assert client.get("/midias/999").status_code == 404
    assert client.delete("/midias/999").status_code == 404


def test_atualizacao_sem_campos_retorna_400(client):
    criada = client.post("/midias", json={"titulo": "Duna", "tipo": "filme"})
    resposta = client.put(f"/midias/{criada.json()['id']}", json={})
    assert resposta.status_code == 400


@pytest.mark.parametrize(
    "dados",
    [
        {"titulo": "", "tipo": "filme"},
        {"titulo": "Duna", "tipo": "documentário"},
        {"titulo": "Duna", "tipo": "filme", "ano": 1899},
        {"titulo": "Duna", "tipo": "filme", "ano": 2101},
        {"tipo": "filme"},
    ],
)
def test_criacao_rejeita_campos_invalidos(client, dados):
    assert client.post("/midias", json=dados).status_code == 422


def test_atualizacao_rejeita_ano_invalido(client):
    criada = client.post("/midias", json={"titulo": "Duna", "tipo": "filme"})
    resposta = client.put(
        f"/midias/{criada.json()['id']}", json={"ano": 1899}
    )
    assert resposta.status_code == 422


def test_midia_criada_permanece_no_banco_apos_nova_sessao(client):
    criada = client.post(
        "/midias",
        json={"titulo": "Persistente", "tipo": "série", "ano": 2024},
    )
    midia_id = criada.json()["id"]

    # Uma nova sessão de banco consulta o arquivo temporário isolado pelo fixture.
    assert db.get_midia(midia_id)["titulo"] == "Persistente"


def test_rota_publica_de_ia_nao_chama_adapter_mesmo_com_requisicao_direta(
    client, monkeypatch
):
    import crud_filmes_e_series as api

    class AdaptadorPagoFalso:
        def __init__(self):
            self.chamadas = 0

        def gerar(self, **_kwargs):
            self.chamadas += 1
            raise AssertionError("O adapter não deve ser chamado na versão pública")

    adapter = AdaptadorPagoFalso()
    monkeypatch.setattr(api, "image_generation_adapter", adapter, raising=False)

    resposta = client.post(
        "/midias/1/capa-ia",
        json={"prompt": "chamada direta para tentar gerar imagem"},
    )

    assert resposta.status_code == 503
    assert "indisponível" in resposta.json()["detail"]
    assert adapter.chamadas == 0


def test_interface_online_mostra_botao_de_ia_desabilitado_e_aviso(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert 'disabled title="Indisponível na versão online"' in resposta.text
    assert "Indisponível na versão online por restrição de orçamento" in resposta.text
