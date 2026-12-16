# Finance Manager — versão 0.1

Base local de orçamento familiar. **Sem autenticação nesta versão: não exponha à rede, nem ao Tailscale, nem use dados reais antes de implementar segurança.** A porta Docker está limitada ao loopback.

## Windows + VS Code
Instale Git, Python 3.12 e Node.js 22. Abra esta pasta no VS Code.

Terminal PowerShell 1:
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Terminal 2:
```powershell
cd frontend
npm install
npm start
```
Abra http://localhost:4200. Swagger: http://127.0.0.1:8000/docs.

Alternativa com Docker Desktop: na raiz, `docker compose up --build`, depois http://localhost:8080. Não execute `docker compose down -v` se quiser preservar dados.

## Implementado
CRUD mensal persistente em SQLite, quatro tipos de lançamento, pessoa, categoria, necessidade, previsto e realizado em centavos, filtro por pessoa e gráficos de barras de despesas. Sem dados fictícios pré-carregados.

## Próximas etapas
Autenticação individual e autorização, cartões/faturas/parcelas, recorrências, metas e resgates, orçamento por categoria, importação, backups, PWA e Tailscale. Os valores de cofrinhos e investimentos nesta versão são somente destinações mensais, não saldos acumulados. Não há controle bancário. Veja docs/roadmap.md.

## Git
`git init` na raiz, `git add .`, `git commit -m "Initial finance manager"`. Não publique bancos de dados nem segredos.

Para atualizar um banco existente, execute `python -m alembic upgrade head` antes de iniciar a API.
