from typing import Dict, List

from pydantic import BaseModel


class EstatisticasSchema(BaseModel):
    """Painel de impacto da comunidade."""
    total_doacoes: int
    por_status: Dict[str, int]
    itens_entregues: int
    total_interessados: int
    expiradas: int
    bairros_ativos: List[str]
