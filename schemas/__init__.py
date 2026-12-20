from schemas.comum import MensagemSchema, ErroSchema
from schemas.categoria import CategoriaSchema, ListaCategoriasSchema, apresenta_categoria
from schemas.doacao import (
    DoacaoBodySchema, DoacaoBuscaSchema, DoacaoFiltroSchema, DoacaoStatusSchema,
    DoacaoViewSchema, DoacaoDetalheSchema, ListaDoacoesSchema,
    apresenta_doacao, apresenta_doacao_detalhe,
)
from schemas.interesse import InteresseBodySchema, InteresseViewSchema, apresenta_interesse
from schemas.estatistica import EstatisticasSchema
