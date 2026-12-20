"""Doa Aí — API de doações entre vizinhos.

Executar:  flask run --port 5000   (Swagger em http://127.0.0.1:5000/openapi/swagger)
"""
from datetime import date

from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag
from sqlalchemy import func, or_

from model import Categoria, Doacao, Interesse, Session, iniciar_banco
from schemas import (
    CategoriaSchema, DoacaoBodySchema, DoacaoBuscaSchema, DoacaoDetalheSchema,
    DoacaoFiltroSchema, DoacaoStatusSchema, DoacaoViewSchema, ErroSchema,
    EstatisticasSchema, InteresseBodySchema, InteresseViewSchema,
    ListaCategoriasSchema, ListaDoacoesSchema, MensagemSchema,
    apresenta_categoria, apresenta_doacao, apresenta_doacao_detalhe,
    apresenta_interesse,
)

info = Info(title="Doa Aí API", version="1.0.0",
            description="Conecta quem quer doar a quem precisa, no mesmo bairro.")
app = OpenAPI(__name__, info=info)
CORS(app)
app.json.ensure_ascii = False  # respostas com acentos legíveis
iniciar_banco()

tag_doc = Tag(name="Documentação", description="Swagger da API")
tag_cat = Tag(name="Categoria", description="Categorias de itens")
tag_doa = Tag(name="Doação", description="Cadastro, consulta, andamento e remoção de doações")
tag_int = Tag(name="Interesse", description="Pedidos de quem quer receber uma doação")
tag_est = Tag(name="Estatística", description="Indicadores de impacto")

ERRO_404 = {404: ErroSchema}
ERRO_400 = {400: ErroSchema}


def erro(mensagem: str, codigo: int):
    return {"erro": mensagem}, codigo


@app.get("/", tags=[tag_doc])
def home():
    """Redireciona para a documentação Swagger."""
    return redirect("/openapi/swagger")


# ---------------------------------------------------------------- Categorias
@app.get("/categorias", tags=[tag_cat], responses={200: ListaCategoriasSchema})
def listar_categorias():
    """Lista as categorias com a quantidade de doações disponíveis em cada uma."""
    with Session() as s:
        categorias = s.query(Categoria).order_by(Categoria.nome).all()
        return {"categorias": [apresenta_categoria(c) for c in categorias]}, 200


# ------------------------------------------------------------------ Doações
@app.post("/doacao", tags=[tag_doa],
          responses={201: DoacaoViewSchema, **ERRO_400, 404: ErroSchema})
def cadastrar_doacao(body: DoacaoBodySchema):
    """Cadastra uma nova doação. A data limite, se enviada, não pode estar no passado."""
    if body.disponivel_ate and body.disponivel_ate < date.today():
        return erro("A data limite não pode estar no passado.", 400)
    with Session() as s:
        if not s.get(Categoria, body.categoria_id):
            return erro("Categoria não encontrada.", 404)
        doacao = Doacao(**body.model_dump())
        s.add(doacao)
        s.commit()
        s.refresh(doacao)
        return apresenta_doacao(doacao), 201


@app.get("/doacoes", tags=[tag_doa], responses={200: ListaDoacoesSchema})
def listar_doacoes(query: DoacaoFiltroSchema):
    """Lista doações, das mais novas para as mais antigas, com filtros opcionais."""
    with Session() as s:
        consulta = s.query(Doacao)
        if query.categoria_id:
            consulta = consulta.filter(Doacao.categoria_id == query.categoria_id)
        if query.status:
            consulta = consulta.filter(Doacao.status == query.status)
        if query.bairro:
            consulta = consulta.filter(Doacao.bairro.ilike(f"%{query.bairro}%"))
        if query.termo:
            termo = f"%{query.termo}%"
            consulta = consulta.filter(or_(Doacao.titulo.ilike(termo), Doacao.descricao.ilike(termo)))
        doacoes = consulta.order_by(Doacao.data_cadastro.desc()).all()
        return {"total": len(doacoes), "doacoes": [apresenta_doacao(d) for d in doacoes]}, 200


@app.get("/doacao", tags=[tag_doa], responses={200: DoacaoDetalheSchema, **ERRO_404})
def buscar_doacao(query: DoacaoBuscaSchema):
    """Retorna uma doação com a lista de pessoas interessadas."""
    with Session() as s:
        doacao = s.get(Doacao, query.id)
        if not doacao:
            return erro("Doação não encontrada.", 404)
        return apresenta_doacao_detalhe(doacao), 200


@app.put("/doacao/status", tags=[tag_doa],
         responses={200: DoacaoViewSchema, **ERRO_400, **ERRO_404})
def atualizar_status(body: DoacaoStatusSchema):
    """Muda o andamento: disponivel → reservada → entregue (ou volta a disponivel)."""
    with Session() as s:
        doacao = s.get(Doacao, body.id)
        if not doacao:
            return erro("Doação não encontrada.", 404)
        if doacao.status == "entregue" and body.status != "entregue":
            return erro("Uma doação já entregue não pode ser reaberta.", 400)
        doacao.status = body.status
        s.commit()
        s.refresh(doacao)
        return apresenta_doacao(doacao), 200


@app.delete("/doacao", tags=[tag_doa], responses={200: MensagemSchema, **ERRO_404})
def deletar_doacao(query: DoacaoBuscaSchema):
    """Remove uma doação e, em cascata, os interesses ligados a ela."""
    with Session() as s:
        doacao = s.get(Doacao, query.id)
        if not doacao:
            return erro("Doação não encontrada.", 404)
        s.delete(doacao)
        s.commit()
        return {"mensagem": "Doação removida.", "id": query.id}, 200


# --------------------------------------------------------------- Interesses
@app.post("/interesse", tags=[tag_int],
          responses={201: InteresseViewSchema, **ERRO_400, **ERRO_404})
def registrar_interesse(body: InteresseBodySchema):
    """Registra o interesse de alguém. Só vale para doações disponíveis e não expiradas."""
    with Session() as s:
        doacao = s.get(Doacao, body.doacao_id)
        if not doacao:
            return erro("Doação não encontrada.", 404)
        if doacao.status != "disponivel" or doacao.expirada:
            return erro("Esta doação não está mais disponível.", 400)
        repetido = s.query(Interesse).filter(
            Interesse.doacao_id == body.doacao_id,
            func.lower(Interesse.contato) == body.contato.lower(),
        ).first()
        if repetido:
            return erro("Este contato já demonstrou interesse nesta doação.", 400)
        interesse = Interesse(**body.model_dump())
        s.add(interesse)
        s.commit()
        s.refresh(interesse)
        return apresenta_interesse(interesse), 201


# -------------------------------------------------------------- Estatísticas
@app.get("/estatisticas", tags=[tag_est], responses={200: EstatisticasSchema})
def estatisticas():
    """Números de impacto: doações por status, itens entregues e bairros ativos."""
    with Session() as s:
        doacoes = s.query(Doacao).all()
        por_status = {st: 0 for st in ("disponivel", "reservada", "entregue")}
        for d in doacoes:
            por_status[d.status] += 1
        return {
            "total_doacoes": len(doacoes),
            "por_status": por_status,
            "itens_entregues": sum(d.quantidade for d in doacoes if d.status == "entregue"),
            "total_interessados": s.query(Interesse).count(),
            "expiradas": sum(1 for d in doacoes if d.expirada),
            "bairros_ativos": sorted({d.bairro.strip().title() for d in doacoes}),
        }, 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
