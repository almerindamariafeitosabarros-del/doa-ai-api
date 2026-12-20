from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from model.base import Base


class Interesse(Base):
    """Pedido de uma pessoa interessada em receber uma doação."""
    __tablename__ = "interesse"

    id = Column(Integer, primary_key=True)
    nome = Column(String(60), nullable=False)
    contato = Column(String(60), nullable=False)
    mensagem = Column(String(300), default="")
    data_pedido = Column(DateTime, nullable=False, default=datetime.now)
    doacao_id = Column(Integer, ForeignKey("doacao.id", ondelete="CASCADE"), nullable=False)

    doacao = relationship("Doacao", back_populates="interesses")
