"""Configuração do banco SQLite e carga inicial de categorias."""
import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from model.base import Base
from model.categoria import Categoria
from model.doacao import Doacao
from model.interesse import Interesse

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
os.makedirs(DB_DIR, exist_ok=True)
DB_URL = f"sqlite:///{os.path.join(DB_DIR, 'doa_ai.sqlite3')}"

engine = create_engine(DB_URL, echo=False)


@event.listens_for(engine, "connect")
def _ativa_chaves_estrangeiras(conexao, _):
    """O SQLite só respeita ON DELETE CASCADE com foreign_keys ligado."""
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


Session = sessionmaker(bind=engine)

CATEGORIAS_PADRAO = [
    ("Alimentos", "🥫"), ("Roupas", "👕"), ("Móveis", "🪑"),
    ("Eletrônicos", "💻"), ("Livros", "📚"), ("Brinquedos", "🧸"),
    ("Higiene", "🧴"), ("Outros", "📦"),
]


def iniciar_banco():
    Base.metadata.create_all(engine)
    with Session() as sessao:
        if sessao.query(Categoria).count() == 0:
            sessao.add_all(Categoria(nome=n, icone=i) for n, i in CATEGORIAS_PADRAO)
            sessao.commit()
