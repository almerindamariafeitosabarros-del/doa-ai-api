# Doa Aí — API

API REST do **Doa Aí**, uma rede de doações entre vizinhos. Ela guarda as doações, as categorias e os pedidos de quem quer receber, controla o andamento de cada doação (*disponível → reservada → entregue*) e calcula indicadores de impacto da comunidade.

Feita em **Python + Flask**, com banco **SQLite** (via SQLAlchemy), validação com **Pydantic** e documentação **Swagger (OpenAPI)** gerada pelo `flask-openapi3`.

> A interface (front-end) fica em outro repositório: **doa-ai-front**.

## Banco de dados

Três tabelas relacionadas:

- **categoria** — 8 categorias criadas automaticamente na primeira execução (Alimentos, Roupas, Móveis…)
- **doacao** — o item doado; pertence a uma categoria e tem data limite opcional
- **interesse** — pedido de alguém para receber uma doação; é apagado junto com a doação (cascata)

## Rotas

| Método | Rota | O que faz | Códigos |
|---|---|---|---|
| GET | `/categorias` | Lista categorias com o número de doações disponíveis | 200 |
| POST | `/doacao` | Cadastra uma doação | 201, 400, 404, 422 |
| GET | `/doacoes` | Lista doações com filtros `categoria_id`, `status`, `bairro`, `termo` | 200 |
| GET | `/doacao?id=` | Busca uma doação com a lista de interessados | 200, 404 |
| PUT | `/doacao/status` | Muda o status (uma doação entregue não pode ser reaberta) | 200, 400, 404 |
| DELETE | `/doacao?id=` | Remove a doação e seus interesses | 200, 404 |
| POST | `/interesse` | Registra interesse (só em doações disponíveis e não expiradas; sem contato repetido) | 201, 400, 404, 422 |
| GET | `/estatisticas` | Indicadores: por status, itens entregues, expiradas, bairros ativos | 200 |

Regras de negócio além do CRUD:

- A data limite (`disponivel_ate`) não pode estar no passado; depois dela a doação é marcada como **expirada** e para de aceitar pedidos.
- O mesmo contato não pode pedir a mesma doação duas vezes.
- Erros sempre voltam no formato `{"erro": "mensagem"}`; dados inválidos voltam com 422 e o detalhe do campo.

A descrição completa de cada rota, com os modelos de requisição e resposta, está no Swagger.

## Como executar

Pré-requisito: **Python 3.10 ou mais novo**.

1. Clone o repositório e entre na pasta:
   ```bash
   git clone https://github.com/almerindamariafeitosabarros-del/doa-ai-api.git
   cd doa-ai-api
   ```
2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv env
   ```
   - Windows: `env\Scripts\activate`
   - Linux/macOS: `source env/bin/activate`
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Inicie a API:
   ```bash
   flask run --host 0.0.0.0 --port 5000
   ```
   (ou `python app.py`)
5. Abra **http://127.0.0.1:5000** no navegador: você será levado ao **Swagger** (`/openapi/swagger`), onde pode testar todas as rotas.

O arquivo do banco (`database/doa_ai.sqlite3`) é criado sozinho na primeira execução.

## Estrutura

```
doa-ai-api/
├── app.py            # Rotas da API
├── model/            # Tabelas (SQLAlchemy) e conexão com o SQLite
├── schemas/          # Modelos de entrada e saída (Pydantic) usados pelo Swagger
├── database/         # Arquivo SQLite (gerado em tempo de execução)
└── requirements.txt
```
