from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

from schemas.interesse import InteresseViewSchema, apresenta_interesse

Status = Literal["disponivel", "reservada", "entregue"]


class DoacaoBodySchema(BaseModel):
    """Dados para cadastrar uma nova doação."""
    titulo: str = Field(..., min_length=3, max_length=80, examples=["Cesta básica"])
    descricao: str = Field("", max_length=400, examples=["Arroz, feijão, óleo e macarrão"])
    quantidade: int = Field(1, ge=1, le=999)
    bairro: str = Field(..., min_length=2, max_length=60, examples=["Gávea"])
    doador: str = Field(..., min_length=2, max_length=60, examples=["Maria"])
    contato: str = Field(..., min_length=5, max_length=60, examples=["(21) 99999-0000"])
    categoria_id: int = Field(..., ge=1, description="Id da categoria")
    disponivel_ate: Optional[date] = Field(None, description="Data limite (AAAA-MM-DD)")


class DoacaoBuscaSchema(BaseModel):
    """Identifica uma doação pelo id."""
    id: int = Field(..., ge=1, description="Id da doação")


class DoacaoFiltroSchema(BaseModel):
    """Filtros opcionais da listagem."""
    categoria_id: Optional[int] = None
    status: Optional[Status] = None
    bairro: Optional[str] = None
    termo: Optional[str] = Field(None, description="Busca no título e na descrição")


class DoacaoStatusSchema(BaseModel):
    """Altera o andamento de uma doação."""
    id: int = Field(..., ge=1)
    status: Status


class DoacaoViewSchema(BaseModel):
    id: int
    titulo: str
    descricao: str
    quantidade: int
    bairro: str
    doador: str
    contato: str
    status: Status
    expirada: bool
    disponivel_ate: Optional[date]
    data_cadastro: str
    categoria_id: int
    categoria: str
    icone: str
    total_interessados: int


class DoacaoDetalheSchema(DoacaoViewSchema):
    interesses: List[InteresseViewSchema]


class ListaDoacoesSchema(BaseModel):
    total: int
    doacoes: List[DoacaoViewSchema]


def apresenta_doacao(d) -> dict:
    return {
        "id": d.id, "titulo": d.titulo, "descricao": d.descricao or "",
        "quantidade": d.quantidade, "bairro": d.bairro, "doador": d.doador,
        "contato": d.contato, "status": d.status, "expirada": d.expirada,
        "disponivel_ate": d.disponivel_ate.isoformat() if d.disponivel_ate else None,
        "data_cadastro": d.data_cadastro.strftime("%d/%m/%Y %H:%M"),
        "categoria_id": d.categoria_id, "categoria": d.categoria.nome,
        "icone": d.categoria.icone, "total_interessados": len(d.interesses),
    }


def apresenta_doacao_detalhe(d) -> dict:
    dados = apresenta_doacao(d)
    dados["interesses"] = [apresenta_interesse(i) for i in d.interesses]
    return dados
