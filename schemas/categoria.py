from typing import List

from pydantic import BaseModel


class CategoriaSchema(BaseModel):
    id: int = 1
    nome: str = "Alimentos"
    icone: str = "🥫"
    total_disponiveis: int = 0


class ListaCategoriasSchema(BaseModel):
    categorias: List[CategoriaSchema]


def apresenta_categoria(categoria) -> dict:
    disponiveis = sum(1 for d in categoria.doacoes if d.status == "disponivel" and not d.expirada)
    return {"id": categoria.id, "nome": categoria.nome,
            "icone": categoria.icone, "total_disponiveis": disponiveis}
