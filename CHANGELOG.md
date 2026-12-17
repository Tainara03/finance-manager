## [0.14.2] - 2026-12-16

- Fix installment checkbox and label alignment in the transaction form.
- Group installment fields in a dedicated responsive row and keep form actions together.

## [0.14.1] - 2026-12-16

- Standardize movement type labels across the interface without changing stored values.
- Expand the README with a practical usage guide and updated movement sorting and refund documentation.

## [0.14.0] - 2026-12-16

- Add refunds as a movement type that offsets expenses without increasing income.
- Suggest the first recorded card invoice from the purchase date and initial installment.
- Move and rename the first invoice field.
- Apply BRL input formatting to portfolio movements and goals, preserving negative balance adjustments.
- Scroll to and focus transaction, card, portfolio and planning forms when opening or editing; scroll to filtered movements from dashboard drill-downs.

## [0.13.2] - 2026-12-16

- Sort movements by descending charge date, then purchase date, then ID before pagination.

## [0.13.1] - 2026-12-16

- Allow overlapping planning categories with a non-blocking notice; show monthly cash flow, allocated income percentages and goal utilization.

## v0.13.0

- Add browser theme preference, filtered movement totals, client-side pagination and necessity drill-down.
- Keep installment selection independent of quantity input and show estimated installment amount.
- Refine dashboard colors, selected-mode planning totals and move upcoming commitments to the end.

## v0.12.2

- Use reference months exclusively in budget views and transaction filters. Sort transactions by descending date and ID, and keep the reference month selected after editing or saving.

- Use the invoice month as the reference month for card expenses and preserve the configured due day, including weekends. Hide the redundant reference field for registered cards.

## v0.12.1

- Move newly generated recurring income on weekends to the preceding Friday, preserving the scheduled reference month and recurrence anchor. Existing generated transactions remain unchanged.

## v0.12.0

- Align transaction and recurrence amounts and actions in responsive rows.
- Use explicit End and Delete recurrence actions with a confirmation modal.

- List recurrence rules independently of generated transactions and filter by lifecycle status.
- End future commitments or delete entire series through a two-option modal.
- Remove completed active orphan rules when listing recurrences or deleting parameters.
- Duplicate transactions, recurrence configurations, remaining installment groups, planning destinations and goals.
- Track manual recurrence end dates (migration 0009); classify completion using the scheduled end and remaining commitments. Preserve historical transactions and legacy rules.

## v0.11.3

- Allow deletion of unused cards and report blocking references.
- Identify cards and active recurrences blocking responsible-person deletion.
- Display expense necessity in transaction list and clarify starting installment label.

## v0.11.2

- Restrict payment methods to expenses and clear non-expense payment values.
- Remove implicit responsible person defaults from planning and portfolio.
- Allow deletion of responsible people referenced only by empty planning placeholders.
- Preserve actual historical references.
- Add database migration 0008.

## [0.11.1] - 2026-12-16

### Fixed
- Make responsible-person parameters optional and editable, including Outros.
- Remove personal default names and preserve existing records.
- Populate responsible-person selectors without synthetic defaults.

## [0.11.0] - 2026-12-16

### Added
- Portfolio overview with contributions, opening balances, withdrawals, adjustments, transfers and category goals.
- Portfolio history and responsible-person filter.
- Migration 0007 for portfolio events and goals.

## [0.10.1] - 2026-12-16

### Fixed
- Populate responsible-person filters from active parameters while preserving historical transaction owners.

## [0.10.0] - 2026-12-16

### Added
- Unified financial overview with monthly, accumulated and projection tabs.
- Budget targets, deterministic alerts, payment breakdown and future commitments.
- Responsible-person filtering and monthly category/payment drill-down.

### Fixed
- Align accumulated and projection date filters with compact month navigation and responsive grid layout.

## [0.9.1] - 2026-12-15

### Fixed
- Center transaction and series deletion in a reusable native modal dialog.
- Prevent background scrolling and duplicate deletion requests.

## [0.9.0] - 2026-12-15

### Added
- Installments for any expense payment method.
- Individual, future and full-series deletion.

## [0.8.0] - 2026-12-15

### Added
- Credit card settings and installment transactions with invoice month selection.
- Consolidated payment filters and dashboard breakdown.
- Local Windows startup script.

## [0.7.2]

- Compact transaction date navigation and remove redundant current-day shortcuts from the form.
- Simplify reference month selection and default new transactions to the current local date.

## [0.7.1]

- Add reusable date and month navigation with external arrows and current-period shortcuts.
- Refresh report filters when the selected period changes.

## [0.7.0]

- Add open-ended, count-based and date-based recurrence rules.
- Manage and end future recurring entries.
- Add cancellation controls for editing.
- Add migration 0005.

## [0.6.1]

- Improve currency formatting and form alignment.

## 0.6.0

- Separate transaction date from budget reference month.
- Apply reference month offsets to recurring entries.
- Use reference month in planning and dashboard; allow actual date in reports.
- Reuse existing month column without schema migration.

## [0.5.0]

- Simplified navigation and optional transaction fields.
- Flexible planning destinations with percentage, fixed amount or remaining income.
- Legacy budget rules retained in storage.
- No database schema changes.

## [0.4.0]

- Planejamento conjunto ou individual, com vigência mensal.
- Percentuais e faixas de renda configuráveis, distribuição por categoria e simulação.
- Comparação de metas e lançamentos realizados.
- Migração 0004 para persistência dos planos.

## [0.3.0]

- Parameter table with search, group filters and sorting.
- Inline editing, activation and deletion of unused parameters.
- Explicit category groups and fixed transaction types.
- Expanded local database exclusions.

# Changelog — Finance Manager

Histórico de alterações do projeto. As versões 0.1.0 e 0.2.0 correspondem aos pacotes originalmente distribuídos como 0.1 e 0.2. O projeto está em desenvolvimento.

## [0.2.0] — 2026-12-15

### Adicionado
- Recorrências mensais e anuais para receitas, despesas, cofrinhos e investimentos, com quantidade definida de ocorrências (até 120).
- Edição de uma ocorrência individual ou desta e das próximas ocorrências da série, preservando as datas das demais.
- Data completa para cada lançamento, com ajuste de recorrências ao último dia de meses mais curtos.
- Tela de parâmetros: cadastro, renomeação e ativação/desativação de responsáveis, categorias por tipo de lançamento e níveis de necessidade.
- Categorias iniciais para receitas (salário, 13º, PLR, férias, renda extra), despesas, cofrinhos e investimentos.
- Visão geral acumulada com seleção de intervalo de meses.
- Gráficos de despesas por categoria e necessidade e evolução financeira mensal, incluindo resultado livre acumulado.
- Tela de projeções baseada nos lançamentos futuros cadastrados.
- Migração Alembic `0002_planning` e instruções de atualização em `ATUALIZAR.md`.

### Alterado
- Navegação organizada em Mensal, Visão geral, Projeções e Parâmetros.
- Situação determinada pela data: até hoje, realizado; após hoje, previsto. Não representa confirmação de pagamento.
- Um único valor por lançamento na interface, editável conforme a previsão se concretiza.
- Parâmetros passam a ser gerenciados pela aplicação, com persistência no SQLite. Renomeações atualizam os lançamentos vinculados.
- Gráficos implementados em CSS, sem novas dependências de gráficos.

### Removido
- Seletor global de pessoa no topo; o responsável continua registrado em cada lançamento.
- Preenchimento manual de valores separados de previsto e realizado na interface.

### Migração e compatibilidade
- Fazer backup do projeto e do banco `backend/data/financeiro.db` antes de atualizar.
- Preservar `.venv`, `node_modules` e `backend/data`.
- Executar no backend: `.\.venv\Scripts\python.exe -m alembic upgrade head`.
- Registros antigos recebem o dia 01 do mês original. A interface usa o valor realizado antigo quando diferente de zero; caso contrário, usa o previsto. Os valores originais permanecem no banco até a edição do registro.
- Conferir datas e valores após a migração.

### Validação e limitações
- Testes automatizados do backend reportados como aprovados na entrega. Compilação Angular e migração sobre o banco real do usuário não validadas.
- Recorrência sem término e edição de toda a série ainda não implementadas. A exclusão pela interface é individual.
- A data de referência é calculada no frontend e atualizada ao consultar os lançamentos; não há atualização automática garantida à meia-noite com a tela aberta.
- Projeções incluem apenas compromissos cadastrados; não estimam despesas desconhecidas.

## [0.1.0] — 2026-12-13

### Adicionado
- Estrutura inicial do repositório com frontend Angular/TypeScript, backend Python/FastAPI, SQLAlchemy, SQLite e Alembic.
- API REST e documentação Swagger.
- Migração inicial do banco `0001_initial`.
- Cadastro, consulta, edição e exclusão de lançamentos, com persistência local.
- Quatro tipos de movimentação: receita, despesa, cofrinho e investimento.
- Identificação do responsável, categoria e necessidade.
- Controle mensal de valores previstos e realizados, armazenados em centavos.
- Filtros por mês e pessoa.
- Resumo financeiro mensal e gráficos de despesas por categoria e necessidade.
- Interface responsiva com CSS puro.
- Configuração Docker Compose, Dockerfiles, `.gitignore`, documentação e roadmap.

### Validação e limitações
- Teste CRUD do backend reportado como aprovado na entrega; execução local posteriormente confirmada pelo usuário com Python 3.13 e Windows/VS Code.
- Compilação e execução via Docker não validadas na entrega.
- Cofrinhos e investimentos representam valores destinados, não saldos patrimoniais ou rentabilidade.
- Sem rastreamento de saldo por banco ou divisão de despesas entre o casal, conforme escopo do projeto.

## [Não lançado]

### Planejado
- Cartões de crédito, faturas e compras parceladas.
- Recorrências por tempo indeterminado e gerenciamento completo de séries.
- Subcategorias, formas de pagamento e demais parâmetros.
- Orçamento por categoria e análises detalhadas de despesas.
- Metas de cofrinhos, retiradas e resgates de investimentos.
- Autenticação, autorização e acesso compartilhado seguro.
- Importação de extratos, exportação e backups automatizados.
- PWA e acesso remoto privado via Tailscale.

### Segurança
Até a implementação de autenticação e autorização, manter a aplicação restrita ao computador local, utilizando dados de teste. Não expor portas à rede ou à internet nem habilitar acesso remoto.

### Complemento 0.3.0
- Categorias por tipo, subcategorias opcionais e formas de pagamento.
- Preenchimento inicial idempotente e opção Outros protegida.
- Migração 0003 preserva lançamentos existentes.

### Ajustes da v0.6.0
- Alinhamento do mês de referência e remoção da nota inline.
- Campos monetários em BRL e sinal das movimentações na listagem.
