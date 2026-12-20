from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from model.base import Base


class Categoria(Base):
    __tablename__ = "categoria"

    id = Column(Integer, primary_key=True)
    nome = Column(String(40), unique=True, nullable=False)
    icone = Column(String(8), nullable=False, default="📦")

    doacoes = relationship("Doacao", back_populates="categoria")
