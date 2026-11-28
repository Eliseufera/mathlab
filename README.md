# MathLab

Aplicação web local para cadastrar, organizar e responder questões de matemática de múltipla escolha, com correção automática e histórico de desempenho.

> **Estado atual:** aplicação funcional com login local, banco de questões, correção automática, revisão de erros e dashboard. **158 testes automatizados** passando. O banco de demonstração contém 18 questões, incluindo 12 de cálculo. As decisões e os limites ampliados estão em [Emenda de escopo](specs/001-question-bank/ampliacao-2026-11-28.md).

## Especificações e apresentação

- [Pasta de specs no GitHub](https://github.com/Eliseufera/mathlab/tree/main/specs/001-question-bank)
- [Especificação original](specs/001-question-bank/spec.md)
- [Plano técnico](specs/001-question-bank/plan.md)
- [Tarefas e rastreabilidade](specs/001-question-bank/tasks.md)
- [Emenda: login e melhorias](specs/001-question-bank/ampliacao-2026-11-28.md)
- [Roteiro de apresentação](docs/roteiro-apresentacao.md)

## Funcionalidades

- **Conta local**: login/logout por sessão, senha com hash e proteção das rotas; contas criadas por CLI, sem cadastro público.
- **Banco de questões**: cadastrar, visualizar, editar, duplicar e excluir questões de múltipla escolha (2 a 6 alternativas, exatamente uma correta).
- **Classificação**: cada questão tem um assunto (Aritmética, Álgebra, Cálculo, Funções, Geometria, Trigonometria, Probabilidade e Estatística) e um nível de dificuldade (fácil, médio, difícil).
- **Busca e filtros**: buscar no enunciado ou nas alternativas, filtrar por assunto/dificuldade, ordenar e paginar.
- **Prática com feedback imediato**: responder, ver o resultado e ler o comentário do gabarito.
- **Revisão de erros**: tentativas incorretas com resposta escolhida, alternativa correta e comentário.
- **Histórico**: acertos, erros, aproveitamento, evolução diária, meta configurável e exportação CSV.
- **Página inicial**: visão geral do banco e das tentativas, com atalho para revisão de erros.
- **Interface responsiva**: funciona no desktop e no celular, com layout próprio, sem JavaScript obrigatório.

## Requisitos

- Python 3.10 ou superior (testado em **Python 3.14.6**)
- Git
- Nenhum serviço externo, banco de dados servidor ou credencial em nuvem

## Como executar

Os comandos abaixo assumem que você está na raiz do repositório.

### 1. Clonar

```bash
git clone https://github.com/Eliseufera/mathlab.git
cd mathlab
```

### 2. Criar e ativar o ambiente virtual

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows (cmd):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

> Se a ativação for bloqueada no PowerShell, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` na sessão atual ou execute os comandos com o caminho completo (`.venv\Scripts\python`), sem ativar.

### 3. Instalar as dependências

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Dependências: **Flask 3.1** e **Pytest 9.2** (versões testadas). Não há Flask-WTF; o CSRF usa a biblioteca padrão, conforme a decisão D-16 e o Princípio III da Constitution.

### 4. Configurar variáveis de ambiente (opcional)

Nenhuma variável é obrigatória para rodar em desenvolvimento, mas recomenda-se definir uma chave própria:

Windows (PowerShell):

```powershell
$env:SECRET_KEY = "troque-por-um-valor-secreto"
```

Windows (cmd):

```bat
set SECRET_KEY=troque-por-um-valor-secreto
```

Git Bash / macOS / Linux:

```bash
export SECRET_KEY="troque-por-um-valor-secreto"
```

| Variável | Obrigatória | Padrão | Uso |
|---|---|---|---|
| `SECRET_KEY` | Não em dev | Chave aleatória persistida em `instance/.secret_key` | Assinatura da sessão. O arquivo é criado automaticamente, não é versionado e não deve ser compartilhado. |
| `MATHLAB_DATABASE` | Não | `instance/mathlab.sqlite` | Caminho do arquivo SQLite. Aceita caminho absoluto ou relativo ao diretório de execução. |

> O projeto **não carrega `.env` automaticamente**. Defina as variáveis no shell antes de iniciar a aplicação. O arquivo `.env` e a chave local `instance/.secret_key` estão no `.gitignore`; nenhuma chave ou credencial é versionada.

### 5. Inicializar o banco

Na primeira execução o banco é criado automaticamente ao subir a aplicação (schema + assuntos padrão). Para criar ou reaplicar o schema de forma explícita:

```bash
python -m flask --app app init-db
```

O comando é idempotente: cria as tabelas que faltarem, aplica migrações aditivas e insere os assuntos padrão sem duplicar. Bancos antigos preservam questões, alternativas e tentativas.

### 6. Criar a conta local

```bash
python -m flask --app app create-user eliseu
```

A senha é solicitada sem exibição e precisa ter pelo menos 8 caracteres. Para redefini-la:

```bash
python -m flask --app app set-password eliseu
```

### 7. Adicionar o conteúdo de demonstração (opcional)

```bash
python -m flask --app app seed-demo
```

Adiciona 12 questões de Cálculo — limites, derivadas, integrais e aplicações — sem duplicar enunciados.

### 8. Executar a aplicação

```bash
python -m flask --app app run
```

Abra <http://127.0.0.1:5000/auth/login> no navegador e entre com a conta criada. Para encerrar, use `Ctrl+C`.

O servidor embutido do Flask é apenas para desenvolvimento. O modo `--debug` é opcional:

```bash
python -m flask --app app run --debug
```

### 9. Executar os testes

```bash
python -m pytest -q
```

Resultado esperado nesta etapa:

```text
158 passed
```

## Como usar

1. Abra a aplicação, crie a conta por CLI se necessário e clique em **Entrar**.
2. Preencha o usuário e a senha para acessar o banco protegido.
3. Clique em **Nova questão**, preencha enunciado, assunto, dificuldade, alternativas e comentário opcional.
4. Em **Questões**, use busca, filtros, ordenação e paginação; clique em **Responder**.
5. Escolha uma alternativa e confirme; a correção e o comentário aparecem na hora.
6. Em **Histórico**, acompanhe métricas, evolução, meta, revisão de erros e exportação CSV.

## Rotas

| Método | Rota | Função |
|---|---|---|
| GET | `/auth/login` | Formulário de login |
| POST | `/auth/login` | Autenticação local e criação da sessão |
| POST | `/auth/logout` | Encerra a sessão |
| GET | `/` | Página inicial com visão geral |
| GET | `/questions` | Lista questões com `q`, `subject`, `difficulty`, `sort` e `page` |
| POST | `/questions` | Cria questão |
| GET | `/questions/new` | Formulário de nova questão |
| GET | `/questions/<id>` | Detalhe da questão |
| POST | `/questions/<id>` | Atualiza questão |
| GET | `/questions/<id>/edit` | Formulário de edição |
| POST | `/questions/<id>/duplicate` | Cria uma cópia editável |
| POST | `/questions/<id>/delete` | Exclui questão sem tentativas |
| GET/POST | `/questions/<id>/answer` | Exibe e processa a resposta |
| GET | `/questions/<id>/result` | Resultado da tentativa (`?attempt=`) |
| GET | `/history` | Histórico com filtros, métricas, meta e evolução |
| POST | `/history/goal` | Atualiza a meta de aproveitamento |
| GET | `/history/errors` | Revisão das tentativas incorretas |
| GET | `/history/export` | Exporta o histórico filtrado em CSV |

## Banco de dados

- O banco é **SQLite em arquivo**, usando `sqlite3` da biblioteca padrão; não há servidor de banco nem credencial externa.
- O caminho padrão é `instance/mathlab.sqlite`. O diretório `instance/` é criado automaticamente e os arquivos `*.sqlite` são ignorados pelo Git.
- Seis tabelas: `subject`, `question`, `alternative`, `attempt`, `app_user` e `app_setting`.
- A migração é aditiva e idempotente: adiciona `question.explanation` e os snapshots de texto da tentativa em bancos antigos sem apagar dados.
- A chave de sessão fica em `instance/.secret_key`, fora do versionamento.
- Garantias no banco: chaves estrangeiras ativas (`PRAGMA foreign_keys = ON`), `CHECK` de dificuldade e de alternativa correta, índice único parcial garantindo **uma única alternativa correta por questão** e exclusão em cascata das alternativas.
- Excluir uma questão com tentativas registradas é **bloqueado** (resposta 409), preservando o histórico.
- Os assuntos padrão são inseridos de forma idempotente na inicialização.
- Os testes usam um arquivo SQLite temporário por execução, criado pelas fixtures de `tests/conftest.py`.

## Estrutura do projeto

```text
app/
  __init__.py            # create_app(), registro de blueprints, CLI e chave local
  auth.py                # proteção global das rotas e usuário no contexto
  config.py              # configuração por ambiente
  db.py                  # conexão SQLite + PRAGMA foreign_keys + migrações
  demo_data.py           # seed idempotente das questões de cálculo
  errors.py              # handlers 400/404/409/500
  security.py            # CSRF manual (sessão + hmac)
  validators.py          # validação do formulário e inteiros seguros
  blueprints/            # auth, main, questions, attempts, history
  services/              # auth, question, grading, attempt, history
  repositories/          # question, alternative, attempt, subject, user, setting
  templates/             # base, auth, home, questions, history, erro
  static/css/            # estilo responsivo
  static/js/             # prévia, contador, confirmação e validação de apoio
tests/
  conftest.py            # app, client, db, csrf e fábrica de questões
  test_*.py              # 158 testes (unitários, serviços, repositórios, rotas)
specs/001-question-bank/ # spec, plan, tasks e evidências de teste (SDD)
.specify/memory/         # Constitution v1.0.0
docs/                    # relatórios, roteiro e validação
```

## Stack tecnológica

| Camada | Tecnologia | Papel no projeto |
|---|---|---|
| IDE | Qoder Desktop (baseada em VS Code) | Edição, execução e depuração |
| Linguagem | Python 3.14 | Back-end e scripts de apoio |
| Framework web | Flask 3.1 | Rotas, blueprints, configuração da aplicação |
| Templates | Jinja2 + HTML5 | Interface renderizada no servidor |
| Estilo e interação | CSS próprio + JavaScript puro | Layout responsivo e aprimoramento progressivo |
| Banco de dados | SQLite (biblioteca padrão `sqlite3`) | Persistência local com chaves estrangeiras |
| Testes | Pytest | Testes unitários, de integração e de rotas |
| Versionamento | Git + GitHub | Histórico e rastreabilidade das mudanças |

## Justificativa técnica

Python com Flask foi escolhido por ser a stack da disciplina e por permitir uma aplicação web completa com poucas dependências: o Flask oferece roteamento, templates Jinja2 e servidor de desenvolvimento sem exigir build de front-end. A separação em blueprints, services e repositories mantém as regras de negócio isoladas das rotas, o que torna correção, validação e histórico testáveis com Pytest e atende ao requisito de modularidade.

O SQLite é o banco embutido da biblioteca padrão do Python: não exige servidor nem configuração, guarda os dados em um único arquivo e suporta chaves estrangeiras e transações — suficiente para uma aplicação local, além de sustentar o uso offline. HTML, CSS e JavaScript puro, renderizados no servidor, evitam a complexidade de uma SPA e mantêm o fluxo funcional mesmo sem JavaScript, com interface responsiva e acessível.

Git e GitHub completam a combinação porque o projeto é conduzido com Spec-Driven Development: Constitution, especificação, plano e tarefas são versionados, e cada mudança permanece rastreável de requisito a commit. Pytest entra como rede de segurança desde o início. O custo de infraestrutura é praticamente zero: a aplicação roda na máquina do usuário, sem serviços externos.

## Decisões e limites

- **Decisões em aberto**: as decisões de design D-02 a D-17 e os gaps G1–G6 estão registrados em [tasks.md](specs/001-question-bank/tasks.md). A D-16 (CSRF manual × Flask-WTF) foi implementada com CSRF manual da biblioteca padrão e segue aguardando ratificação formal da dupla. O comportamento está validado; a ratificação é uma etapa de governança, não de código.
- **Aprovação humana da interface**: a revisão final de UI (T046) é uma etapa humana e está pendente.
- **Limites da versão atual**: o login local protege o acesso, mas o banco e o histórico continuam globais. Não há isolamento por usuário, cadastro público, recuperação por e-mail, banco servidor, nuvem ou deploy.
- **Correção é imediata**, com o gabarito exibido após a resposta. Não há modo "prova" com correção apenas no fim.

## Validação

- Evidência de testes e matriz de critérios de aceitação (CA-01 a CA-14): [specs/001-question-bank/evidencias-testes.md](specs/001-question-bank/evidencias-testes.md).
- Teste do terceiro (clone limpo, venv nova, instalação pelo `requirements.txt`, testes e execução): registrado em [docs/relatorio-semana-6.md](docs/relatorio-semana-6.md).
- Suíte atual: **158 passed**.

## Documentação SDD

- [Constitution](.specify/memory/constitution.md)
- [Especificação](specs/001-question-bank/spec.md)
- [Plano](specs/001-question-bank/plan.md)
- [Tarefas](specs/001-question-bank/tasks.md)
- [Evidências de teste](specs/001-question-bank/evidencias-testes.md)
- [Emenda de escopo — login e melhorias](specs/001-question-bank/ampliacao-2026-11-28.md)
- [Roteiro de apresentação](docs/roteiro-apresentacao.md)