from pydantic import BaseModel


class MensagemSchema(BaseModel):
    """Resposta simples de confirmação."""
    mensagem: str
    id: int


class ErroSchema(BaseModel):
    """Formato padrão de erro da API."""
    erro: str
