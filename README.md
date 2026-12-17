# Finance Manager

Aplicação web local para controle financeiro pessoal e familiar. O objetivo é reunir receitas, despesas, planejamento e patrimônio em uma visão consolidada, facilitando decisões financeiras e o acompanhamento de objetivos ao longo do tempo.

O sistema não depende de integração bancária. Os lançamentos são cadastrados pelo usuário e armazenados em um banco de dados local. A interface está em português e os valores são apresentados em reais (BRL).

## Conceitos financeiros

| Tipo | Finalidade |
| --- | --- |
| Receita | Entradas, como salário, férias, 13º e renda extra. |
| Despesa | Gastos e compromissos financeiros. |
| Cofrinho | Valores destinados a reservas e objetivos financeiros. |
| Investimento | Valores destinados à formação de patrimônio investido. |

Cofrinhos e investimentos reduzem o valor disponível no orçamento, mas não são classificados como despesas de consumo. O disponível no orçamento não corresponde ao saldo de uma conta bancária.

O controle pode ser conjunto ou individual. O responsável identifica a origem ou responsabilidade de cada lançamento, sem exigir a separação das finanças familiares.

## Funcionalidades

### Visão geral

- **Mensal:** receitas, despesas, destinações, disponível no orçamento, indicadores, distribuição dos gastos e acompanhamento do planejamento.
- **Acumulado:** evolução financeira e análise de indicadores em um intervalo de meses.
- **Projeções:** receitas e compromissos futuros, incluindo recorrências e parcelas.
- **Patrimônio:** acompanhamento de cofrinhos e investimentos, distribuição por categoria, evolução e metas patrimoniais.

### Lançamentos

Cadastro, edição, duplicação e exclusão de movimentações, com classificação por tipo, categoria, subcategoria e responsável. Despesas também podem ser classificadas por necessidade e forma de pagamento.

A data da movimentação representa a data efetiva ou prevista do evento financeiro. O mês de referência indica o orçamento ao qual o valor pertence. Por exemplo, um salário recebido em novembro pode financiar o orçamento de dezembro.

As consultas do orçamento utilizam exclusivamente o mês de referência. As movimentações são ordenadas por data decrescente e, em caso de empate, pelo identificador mais recente. As datas da compra e do pagamento permanecem disponíveis nos detalhes.

A classificação entre previsto e realizado é baseada na data do lançamento; não representa confirmação bancária de pagamento ou recebimento.

### Recorrências

As movimentações podem ser repetidas mensalmente ou anualmente, por quantidade de ocorrências, até uma data determinada ou sem data de término.

Recorrências sem término são geradas antecipadamente até dezembro do segundo ano seguinte ao atual. A geração é ampliada sob demanda nas consultas, inclusive para períodos posteriores de projeção. Não é necessário manter um processo agendado em execução.

- **Ativa:** recorrência em andamento.
- **Concluída:** recorrência que atingiu seu término programado.
- **Encerrada:** recorrência interrompida manualmente.

Encerrar cancela compromissos futuros e preserva o histórico e a regra para consulta ou duplicação. Excluir a série inteira remove a regra e os lançamentos vinculados, inclusive históricos. A duplicação permite revisar os dados antes de criar uma nova série.

Desde a versão 0.12.1, novas ocorrências de receitas programadas para sábado ou domingo são antecipadas para sexta-feira, mantendo a data-base da recorrência e o mês de referência. Feriados não são considerados. Ocorrências já geradas não são alteradas automaticamente.

### Cartões e parcelamentos

Os cartões são cadastrados em Configurações, com titular e dias de fechamento e vencimento. Não é necessário informar número do cartão ou dados de segurança.

As compras no crédito integram os lançamentos e o orçamento pelo mês da primeira fatura e dos meses seguintes. O dia de vencimento cadastrado no cartão é mantido, inclusive em fins de semana e feriados. Em meses mais curtos, utiliza-se o último dia do mês. Parcelamentos também podem ser cadastrados em outras formas de pagamento, informando a quantidade total e, quando necessário, a parcela inicial de uma compra em andamento.

O pagamento da fatura não deve ser lançado novamente como despesa se suas compras já estiverem registradas.

### Planejamento

Distribuição da renda por destinos configuráveis, no modelo conjunto ou individual. Cada destino pode representar um limite de despesas ou uma meta de aporte, associado a um tipo e, opcionalmente, a uma categoria.

As regras podem usar percentual da renda, valor fixo ou valor restante. É possível selecionar movimentações previstas, realizadas ou totais, simular renda adicional e definir a vigência do planejamento. A simulação não cria movimentações. O resumo mensal distingue o disponível no orçamento do valor ainda não distribuído. Categorias podem ser compartilhadas entre metas; o acompanhamento pode se sobrepor, mas os totais financeiros não duplicam lançamentos.

### Patrimônio

Acompanhamento dos valores acumulados em cofrinhos e investimentos, considerando os aportes realizados pela data da movimentação. Permite registrar saldos iniciais, resgates, transferências, ajustes de valor e metas por categoria.

O saldo inicial não deve incluir aportes já registrados. Movimentações exclusivamente patrimoniais não alteram automaticamente o orçamento mensal. O sistema não acompanha cotações, ativos individuais ou rentabilidade de corretoras automaticamente.

### Configurações

Gerenciamento de categorias, responsáveis, necessidades, formas de pagamento e cartões. Parâmetros utilizados no histórico podem ser desativados; a exclusão depende da ausência de vínculos que precisem ser preservados.

## Arquitetura

| Camada | Tecnologia |
| --- | --- |
| Frontend | Angular 19, TypeScript, HTML e CSS |
| Backend | Python, FastAPI e Uvicorn |
| Persistência | SQLite e SQLAlchemy |
| Migrações | Alembic |
| Testes de backend | pytest e HTTPX |
| Execução opcional em contêineres | Docker Compose e Nginx |

O frontend utiliza a API HTTP do backend. Na execução local, o proxy de desenvolvimento encaminha as requisições para a API. Os valores monetários são armazenados em centavos inteiros.

```text
frontend/       Interface Angular
backend/        API, modelos, migrações e testes
backend/data/   Banco local (gerado durante a execução)
docs/           Documentação complementar
start.bat       Inicialização local no Windows
CHANGELOG.md    Histórico de versões
```

## Instalação e execução local

Pré-requisitos: Git, Python 3.13, Node.js 22 e npm. Os comandos abaixo utilizam PowerShell no Windows.

Na raiz do projeto, prepare o backend:

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Em outro terminal, a partir da raiz, instale as dependências do frontend:

```powershell
cd frontend
npm.cmd install
```

Após a instalação, execute `start.bat` na raiz do projeto. O script aplica as migrações e inicia os dois serviços. Feche as duas janelas dos serviços para interromper a execução.

- Aplicação: http://localhost:4200
- API interativa (Swagger): http://127.0.0.1:8000/docs

### Execução manual

Backend, a partir de `backend/`:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Frontend, a partir de `frontend/`:

```powershell
npm.cmd start
```

### Docker (opcional)

Com Docker Desktop em execução, na raiz do projeto:

```bash
docker compose up --build
```

Acesse http://localhost:8080. O banco do ambiente Docker utiliza o volume `finance-data`, separado do banco da execução local. Não utilize `docker compose down -v` se desejar preservar esse volume.

## Atualização e backup

O banco da execução local fica em `backend/data/financeiro.db`, salvo configuração alternativa de `DATA_DIR`.

Antes de atualizar, interrompa os serviços e copie a pasta de dados para um local seguro fora do repositório. Preserve o banco ao substituir os arquivos do projeto. Execute `start.bat` para aplicar as migrações pendentes ou utilize o comando Alembic indicado na execução manual.

Para restaurar um backup local, interrompa os serviços, preserve uma cópia do banco atual e restaure os arquivos de dados. Verifique a compatibilidade da versão antes de reiniciar.

## Segurança e privacidade

A aplicação ainda não possui autenticação ou autorização de usuários. O banco SQLite não é criptografado pela aplicação. A execução padrão limita o acesso ao próprio computador.

Não exponha o serviço à internet, à rede local ou ao Tailscale sem implementar os controles de segurança necessários. Não publique bancos, backups, credenciais ou arquivos de ambiente no Git. O `.gitignore` exclui os caminhos e extensões usuais desses arquivos, mas não remove arquivos previamente versionados.

## Desenvolvimento

Para executar os testes do backend, a partir de `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Para compilar o frontend, a partir de `frontend/`:

```powershell
npm.cmd run build
```

O histórico de alterações está em [CHANGELOG.md](CHANGELOG.md).

## Próximas etapas

- Autenticação e autorização para acesso compartilhado seguro.
- Melhorias de usabilidade em dispositivos móveis e suporte a PWA.
- Confirmação explícita de pagamentos e recebimentos.
- Importação de movimentações e gerenciamento de backups pela interface.
- Tratamento de feriados nas recorrências, caso necessário.


### Visualização e aparência

A lista de movimentações apresenta totais dos registros filtrados e paginação local. O tema claro, escuro ou do sistema é salvo no navegador. Os demonstrativos permitem consultar despesas por categoria, necessidade e pagamento, preservando o período e o status selecionados.

### Estornos e reembolsos

Use o tipo Estorno/Reembolso para reduzir despesas, inclusive no cartão. O valor não integra a receita do planejamento. Informe a data do estorno e o mês da fatura quando necessário. Para compras parceladas, o primeiro lançamento é sugerido pela data da compra e pela parcela inicial.
