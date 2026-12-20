from pydantic import BaseModel, Field


class InteresseBodySchema(BaseModel):
    """Registra o interesse de alguém em uma doação."""
    doacao_id: int = Field(..., ge=1, examples=[1])
    nome: str = Field(..., min_length=2, max_length=60, examples=["João"])
    contato: str = Field(..., min_length=5, max_length=60, examples=["joao@email.com"])
    mensagem: str = Field("", max_length=300, examples=["Tenho dois filhos pequenos."])


class InteresseViewSchema(BaseModel):
    id: int
    nome: str
    contato: str
    mensagem: str
    data_pedido: str


def apresenta_interesse(i) -> dict:
    return {"id": i.id, "nome": i.nome, "contato": i.contato,
            "mensagem": i.mensagem or "", "data_pedido": i.data_pedido.strftime("%d/%m/%Y %H:%M")}
