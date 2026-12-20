from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from model.base import Base

STATUS_VALIDOS = ("disponivel", "reservada", "entregue")


class Doacao(Base):
    __tablename__ = "doacao"

    id = Column(Integer, primary_key=True)
    titulo = Column(String(80), nullable=False)
    descricao = Column(String(400), default="")
    quantidade = Column(Integer, nullable=False, default=1)
    bairro = Column(String(60), nullable=False)
    doador = Column(String(60), nullable=False)
    contato = Column(String(60), nullable=False)
    status = Column(String(12), nullable=False, default="disponivel")
    disponivel_ate = Column(Date, nullable=True)
    data_cadastro = Column(DateTime, nullable=False, default=datetime.now)
    categoria_id = Column(Integer, ForeignKey("categoria.id"), nullable=False)

    categoria = relationship("Categoria", back_populates="doacoes")
    interesses = relationship(
        "Interesse", back_populates="doacao",
        cascade="all, delete-orphan", passive_deletes=True,
    )

    @property
    def expirada(self) -> bool:
        """Uma doação ainda não entregue expira após a data limite."""
        return (
            self.disponivel_ate is not None
            and self.disponivel_ate < date.today()
            and self.status != "entregue"
        )
