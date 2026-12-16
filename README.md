# Finance Manager — versão 0.4

Base local de orçamento familiar. **Sem autenticação nesta versão: não exponha à rede, nem ao Tailscale, nem use dados reais antes de implementar segurança.** A porta Docker está limitada ao loopback.

## Windows + VS Code
Instale Git, Python 3.13 e Node.js 22. Abra esta pasta no VS Code.

Terminal PowerShell 1:
```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Terminal 2:
```powershell
cd frontend
npm.cmd install
npm.cmd start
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

## Planejamento financeiro
Selecione o mês e o modelo conjunto ou individual. Configure a faixa inicial zero e, opcionalmente, faixas adicionais. A maior faixa cujo limite não excede a renda é aplicada ao total da renda. Os percentuais internos são relativos à meta de cada destino. Salve a vigência desejada. A simulação não cria lançamentos. Os planos são armazenados no SQLite local. A classificação realizado/previsto continua baseada na data do lançamento.

### Mês de referência
Em informações adicionais, escolha o mês do orçamento. O deslocamento é mantido nas recorrências. O histórico de lançamentos usa a data real; planejamento e início usam a referência. Relatórios permitem escolher. Não há nova migração.

## Version 0.8

Back up `backend/data` before updating. Run `start.bat` after installing dependencies; it applies migrations and starts both services on localhost. Close both service windows to stop. Credit card purchases use the invoice due date for budgeting, retaining the original purchase date. For existing installment purchases, enter the original total and the first remaining installment number. The invoice month can be overridden.

## Version 0.10

The Visão geral screen combines monthly management indicators, accumulated reports and projections. No database migration or new dependencies are required. Actual status continues to be inferred from transaction dates.

## Patrimônio

A aba Patrimônio usa a data real dos aportes de cofrinho e investimento. O saldo inicial deve excluir aportes já cadastrados. Resgates, ajustes e transferências patrimoniais não alteram o orçamento; registre separadamente entradas ou saídas do orçamento quando necessário. Metas são familiares por categoria. Faça backup do banco antes de executar a migração 0007.
