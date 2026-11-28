# MathLab

Aplicação web local para cadastrar, organizar e responder questões de matemática de múltipla escolha, com correção automática e histórico de desempenho.

> **Estado atual:** MVP funcional e validado de ponta a ponta — cadastro, edição e exclusão de questões, filtro por assunto e dificuldade, resposta com correção imediata e histórico com métricas. **119 testes automatizados** passando. As decisões de design em aberto e o que ficou fora do recorte estão em [Decisões e limites](#decisões-e-limites).

## Funcionalidades

- **Banco de questões**: cadastrar, visualizar, editar e excluir questões de múltipla escolha (2 a 6 alternativas, exatamente uma correta).
- **Classificação**: cada questão tem um assunto (Álgebra, Aritmética, Funções, Geometria, Probabilidade e Estatística, Trigonometria) e um nível de dificuldade (fácil, médio, difícil).
- **Filtro**: listar questões por assunto e/ou dificuldade, com contagem de resultados.
- **Prática com feedback imediato**: responder uma questão, ver se acertou na hora, qual era a resposta correta e o gabarito.
- **Histórico**: acertos, erros, aproveitamento, desempenho por assunto e últimas tentativas, com filtros por assunto, dificuldade e período.
- **Página inicial**: visão geral do banco (questões cadastradas, tentativas, acertos e aproveitamento).
- **Interface responsiva**: funciona no desktop e no celular, com layout próprio, sem JavaScript obrigatório.

## Requisitos

- Python 3.10 ou superior (testado em **Python 3.14.6**)
- Git
- Nenhum serviço externo, banco de dados servidor ou credencial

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
| `SECRET_KEY` | Não em dev | Valor de desenvolvimento embutido | Assinatura da sessão e token CSRF. Defina uma chave própria fora de desenvolvimento. |
| `MATHLAB_DATABASE` | Não | `instance/mathlab.sqlite` | Caminho do arquivo SQLite. Aceita caminho absoluto ou relativo ao diretório de execução. |

> O projeto **não carrega `.env` automaticamente**. Defina as variáveis no shell antes de iniciar a aplicação. O arquivo `.env` está no `.gitignore`; nenhuma chave ou credencial é versionada.

### 5. Inicializar o banco

Na primeira execução o banco é criado automaticamente ao subir a aplicação (schema + assuntos padrão). Para criar ou reaplicar o schema de forma explícita:

```bash
python -m flask --app app init-db
```

O comando é idempotente: cria as tabelas que faltarem e insere os assuntos padrão sem duplicar.

### 6. Executar a aplicação

```bash
python -m flask --app app run
```

Abra <http://127.0.0.1:5000> no navegador. Para encerrar, use `Ctrl+C`.

O servidor embutido do Flask é apenas para desenvolvimento. O modo `--debug` é opcional:

```bash
python -m flask --app app run --debug
```

### 7. Executar os testes

```bash
python -m pytest -q
```

Resultado esperado nesta etapa:

```text
119 passed
```

## Como usar

1. Abra a aplicação e clique em **Nova questão**.
2. Preencha o enunciado, escolha o assunto e a dificuldade e cadastre as alternativas marcando a correta.
3. Em **Questões**, filtre por assunto ou dificuldade e clique em **Responder**.
4. Escolha uma alternativa e confirme; a correção aparece na hora, com o gabarito.
5. Em **Histórico**, acompanhe acertos, erros, aproveitamento e o desempenho por assunto.

## Rotas

| Método | Rota | Função |
|---|---|---|
| GET | `/` | Página inicial com visão geral |
| GET | `/questions` | Lista questões (filtros `?subject=` e `?difficulty=`) |
| POST | `/questions` | Cria questão |
| GET | `/questions/new` | Formulário de nova questão |
| GET | `/questions/<id>` | Detalhe da questão |
| POST | `/questions/<id>` | Atualiza questão |
| GET | `/questions/<id>/edit` | Formulário de edição |
| POST | `/questions/<id>/delete` | Exclui questão sem tentativas |
| GET/POST | `/questions/<id>/answer` | Exibe e processa a resposta |
| GET | `/questions/<id>/result` | Resultado da tentativa (`?attempt=`) |
| GET | `/history` | Histórico com filtros e métricas |

## Banco de dados

- O banco é **SQLite em arquivo**, usando `sqlite3` da biblioteca padrão; não há servidor, usuário ou senha.
- O caminho padrão é `instance/mathlab.sqlite`. O diretório `instance/` é criado automaticamente e os arquivos `*.sqlite` são ignorados pelo Git.
- Quatro tabelas: `subject`, `question`, `alternative` e `attempt`.
- Garantias no banco: chaves estrangeiras ativas (`PRAGMA foreign_keys = ON`), `CHECK` de dificuldade e de alternativa correta, índice único parcial garantindo **uma única alternativa correta por questão** e exclusão em cascata das alternativas.
- Excluir uma questão com tentativas registradas é **bloqueado** (resposta 409), preservando o histórico.
- Os assuntos padrão são inseridos de forma idempotente na inicialização.
- Os testes usam um arquivo SQLite temporário por execução, criado pelas fixtures de `tests/conftest.py`.

## Estrutura do projeto

```text
app/
  __init__.py            # create_app(), registro de blueprints e CLI init-db
  config.py              # configuração por ambiente
  db.py                  # conexão SQLite + PRAGMA foreign_keys
  errors.py              # handlers 400/404/409/500
  security.py            # CSRF manual (sessão + hmac)
  validators.py          # validação do formulário de questão
  blueprints/            # main, questions, attempts, history
  services/              # question, grading, attempt, history
  repositories/          # question, alternative, attempt, subject
  templates/             # base, home, questions, history, erro
  static/css/            # estilo responsivo
  static/js/             # confirmação, contador e validação de apoio
tests/
  conftest.py            # app, client, db, csrf e fábrica de questões
  test_*.py              # 119 testes (unitários, serviços, repositórios, rotas)
specs/001-question-bank/ # spec, plan, tasks e evidências de teste (SDD)
.specify/memory/         # Constitution v1.0.0
docs/                    # relatórios semanais e validação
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

O SQLite é o banco embutido da biblioteca padrão do Python: não exige servidor nem configuração, guarda os dados em um único arquivo e suporta chaves estrangeiras e transações — suficiente para um MVP local e monousuário, além de sustentar o uso offline. HTML, CSS e JavaScript puro, renderizados no servidor, evitam a complexidade de uma SPA e mantêm o fluxo funcional mesmo sem JavaScript, com interface responsiva e acessível.

Git e GitHub completam a combinação porque o projeto é conduzido com Spec-Driven Development: Constitution, especificação, plano e tarefas são versionados, e cada mudança permanece rastreável de requisito a commit. Pytest entra como rede de segurança desde o início. O custo de infraestrutura é praticamente zero: a aplicação roda na máquina do usuário, sem serviços externos.

## Decisões e limites

- **Decisões em aberto**: as decisões de design D-02 a D-17 e os gaps G1–G6 estão registrados em [tasks.md](specs/001-question-bank/tasks.md). A D-16 (CSRF manual × Flask-WTF) foi implementada com CSRF manual da biblioteca padrão e segue aguardando ratificação formal da dupla. O comportamento está validado; a ratificação é uma etapa de governança, não de código.
- **Aprovação humana da interface**: a revisão final de UI (T046) é uma etapa humana e está pendente.
- **Fora do MVP**: contas, autenticação e múltiplos usuários; banco de dados servidor; deploy em nuvem. A aplicação é local e monousuário por decisão de escopo.
- **Correção é imediata**, com o gabarito exibido após a resposta. Não há modo "prova" com correção apenas no fim.

## Validação

- Evidência de testes e matriz de critérios de aceitação (CA-01 a CA-14): [specs/001-question-bank/evidencias-testes.md](specs/001-question-bank/evidencias-testes.md).
- Teste do terceiro (clone limpo, venv nova, instalação pelo `requirements.txt`, testes e execução): registrado em [docs/relatorio-semana-6.md](docs/relatorio-semana-6.md).
- Suíte atual: **119 passed**.

## Documentação SDD

- [Constitution](.specify/memory/constitution.md)
- [Especificação](specs/001-question-bank/spec.md)
- [Plano](specs/001-question-bank/plan.md)
- [Tarefas](specs/001-question-bank/tasks.md)
- [Evidências de teste](specs/001-question-bank/evidencias-testes.md)