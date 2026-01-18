# Bedetheque Scraper 📚🔍

![Bedetheque Scraper Logo](bedetheque/resources/logo.png)

Um toolkit robusto e escalável para extração de dados do portal **Bedetheque.com**, com suporte nativo a Supabase e automação via GitHub Actions.

## ✨ Funcionalidades

- **Scraping Completo**: Extração detalhada de Autores, Séries, Álbuns e Revues.
- **Relacionamentos**: Mapeia automaticamente as conexões entre autores e suas obras.
- **Cloud-Ready**: Integrado ao **Supabase (PostgreSQL)** via SQLAlchemy Assíncrono.
- **Resiliência**: Sistema de fila de jobs para processamento incremental e tolerante a falhas.
- **Automação**: Workflows pré-configurados para GitHub Actions (Job Discovery & Workers).
- **Throttling**: Rate limiting integrado para respeitar os limites do servidor.

## 🚀 Como Começar

### 1. Pré-requisitos
- Python 3.11+
- Uma conta no [Supabase](https://supabase.com)

### 2. Instalação
```bash
pip install -r requirements.txt
```
*(Certifique-se de instalar `sqlalchemy`, `asyncpg`, `httpx`, `beautifulsoup4` e `python-dotenv`)*

### 3. Configuração
Crie um arquivo `.env` na raiz (veja o `.env.example`):
```env
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/postgres
REQUESTS_PER_SECOND=2
BATCH_SIZE=15
```

### 4. Primeiros Passos
Para testar sua conexão com o Supabase e inicializar o banco:
```bash
python scripts/test_supabase.py
```

Para descobrir novas URLs e popular a fila:
```bash
python scripts/discover_all.py
```

Para processar um lote de tarefas:
```bash
python scripts/worker.py
```

## 📁 Estrutura do Projeto

- `bedetheque/`: Core da biblioteca (Models, Parsers, Scrapers, Repositories).
- `scripts/`: Scripts de automação para Discovery e Workers.
- `scripts/examples/`: Exemplos de uso básico para cada entidade.
- `.github/workflows/`: Orquestração automática do scraping.

## 🛠️ Tecnologias
- **Sessão HTTP**: [HTTPX](https://www.python-httpx.org/)
- **Parsing**: [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
- **ORM**: [SQLAlchemy 2.0 (Async)](https://www.sqlalchemy.org/)
- **Banco de Dados**: [PostgreSQL (Supabase)](https://supabase.com/)
- **CI/CD**: GitHub Actions

---
*Desenvolvido com ❤️ para a comunidade de colecionadores de BD.*
