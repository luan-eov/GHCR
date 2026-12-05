# Flask + Docker + GHCR

API Flask mínima usada para demonstrar a criação de uma imagem Docker e a
publicação no [GitHub Container Registry (GHCR)](https://ghcr.io).

## Endpoints

| Método | Rota      | Descrição                         |
| ------ | --------- | --------------------------------- |
| GET    | `/`       | Mensagem de boas-vindas em JSON   |
| GET    | `/health` | Health check (`{"status":"ok"}`)  |

## Estrutura

```
.
├── .github/workflows/docker-publish.yml  # CI: build + push no GHCR
├── src/ghcr/__init__.py                  # aplicação Flask
├── Dockerfile                            # build multi-stage com uv
├── docker-compose.yml                    # execução local do container
├── pyproject.toml                        # dependências e metadados
└── uv.lock                               # lockfile reproduzível
```

## Rodando localmente (Python 3.15 + uv)

```bash
uv sync
uv run flask --app ghcr run --port 8000 --debug
```

Ou usando o script definido no `pyproject.toml`:

```bash
uv run ghcr
```

Teste:

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

## Rodando com Docker

```bash
docker compose up --build
```

Ou sem o Compose:

```bash
docker build -t ghcr-app:local .
docker run --rm -p 8000:8000 ghcr-app:local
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
docker run --rm -p 8000:8000 ghcr.io/SEU_USUARIO/SEU_REPO:latest
```
