# Flask CRUD + Docker + GHCR

API Flask simples com CRUD de itens, persistência em SQLite e empacotamento com
Docker, pronta para publicação no [GitHub Container Registry (GHCR)](https://ghcr.io).

## Endpoints

| Método | Rota          | Descrição                                      |
| ------ | ------------- | ---------------------------------------------- |
| GET    | `/`           | Mensagem de boas-vindas e versão do serviço    |
| GET    | `/health`     | Health check (`{"status":"ok"}`)               |
| GET    | `/items`      | Lista todos os itens                           |
| POST   | `/items`      | Cria um novo item                              |
| GET    | `/items/<id>` | Retorna um item pelo ID                        |
| PUT    | `/items/<id>` | Atualiza um item (parcial: `name` e/ou `description`) |
| DELETE | `/items/<id>` | Remove um item                                 |

### Formato do item

```json
{
  "id": 1,
  "name": "Meu item",
  "description": "Descrição opcional",
  "created_at": "2026-01-01T12:00:00Z",
  "updated_at": "2026-01-01T12:00:00Z"
}
```

## Estrutura

```
.
├── .github/workflows/docker-publish.yml  # CI: build + push no GHCR
├── src/app/
│   ├── __init__.py                      # criação da aplicação e ponto de entrada
│   ├── db.py                            # conexão SQLite, criação da tabela e helpers
│   └── routes.py                        # rotas/endpoints da API (CRUD)
├── Dockerfile                            # build multi-stage com uv
├── docker-compose.yml                    # execução local com volume persistente
├── pyproject.toml                        # dependências e metadados
└── uv.lock                               # lockfile reproduzível
```

## Rodando localmente (Python 3.15 + uv)

```bash
uv sync
uv run flask --app app run --port 8000 --debug
```

Ou usando o script definido no `pyproject.toml`:

```bash
uv run app
```

O banco SQLite é criado automaticamente no arquivo `data.db` (ou no caminho
definido pela variável de ambiente `DATABASE_PATH`).

## Exemplos de uso (curl)

```bash
# Criar
curl -s -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Primeiro item","description":"exemplo"}'

# Listar
curl -s http://localhost:8000/items

# Buscar por ID
curl -s http://localhost:8000/items/1

# Atualizar
curl -s -X PUT http://localhost:8000/items/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Item atualizado"}'

# Remover
curl -s -X DELETE http://localhost:8000/items/1
```

## Rodando com Docker

```bash
docker compose up --build
```

Ou sem o Compose:

```bash
docker build -t app:local .
docker run --rm -p 8000:8000 -v app_data:/app/data \
  -e DATABASE_PATH=/app/data/data.db app:local
```

A imagem final roda com usuário não-root, `gunicorn` e health check embutido.

## Publicando no GHCR

### Opção 1 — GitHub Actions (recomendado)

O workflow `.github/workflows/docker-publish.yml` já está pronto. Ele usa o
`GITHUB_TOKEN` (sem precisar criar secrets) e tem permissão `packages: write`.

1. Crie um repositório vazio no GitHub.
2. Envie o projeto:

   ```bash
   git branch -M main
   git remote add origin git@github.com:SEU_USUARIO/SEU_REPO.git
   git push -u origin main
   ```

3. Acompanhe a execução em **Actions → Build e publicação no GHCR**.

A cada push no branch padrão a imagem é publicada como
`ghcr.io/SEU_USUARIO/SEU_REPO:latest` (além de `master` e `sha-<commit>`).
Tags no formato `v1.0.0` também geram as tags `1.0.0` e `1.0`.

O pacote começa **privado**. Para deixá-lo público: **Package settings → Change
visibility → Public**.

### Opção 2 — push manual

Crie um token (classic) com o escopo `write:packages` ou um fine-grained token
com permissão de escrita em packages, depois:

```bash
export CR_PAT=seu_token_aqui
echo "$CR_PAT" | docker login ghcr.io -u SEU_USUARIO --password-stdin

docker build -t ghcr.io/SEU_USUARIO/SEU_REPO:latest .
docker push ghcr.io/SEU_USUARIO/SEU_REPO:latest
```

> O nome da imagem no GHCR precisa ser todo minúsculo. O workflow já converte
> `GITHUB_REPOSITORY` automaticamente.

## Usando a imagem publicada

```bash
docker pull ghcr.io/SEU_USUARIO/SEU_REPO:latest
docker run --rm -p 8000:8000 -v app_data:/app/data \
  -e DATABASE_PATH=/app/data/data.db \
  ghcr.io/SEU_USUARIO/SEU_REPO:latest
```
