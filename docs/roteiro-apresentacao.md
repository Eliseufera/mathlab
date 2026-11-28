# Roteiro de apresentação — MathLab

**Duração sugerida:** 8 a 10 minutos

**Apresentador:** Eliseu Anacleto

**Repositório:** https://github.com/Eliseufera/mathlab

## Preparação rápida (2 minutos)

1. Abra o repositório no GitHub em `main`.
2. Abra a pasta `specs/001-question-bank` e deixe `spec.md` pronto.
3. Abra o MathLab em `http://127.0.0.1:5000/auth/login`.
4. Deixe o terminal na raiz do projeto para mostrar `pytest -q` no final.
5. Conta da demonstração: usuário `eliseu`; use a senha local criada por você, que não fica versionada. Se necessário, execute `flask --app app set-password eliseu` antes da apresentação.

## 1. Abertura e especificação — 0:00 a 2:00

**Mostre primeiro o GitHub, não os slides.**

Diga:

> “O MathLab é um banco local de questões de matemática com correção automática e histórico. O projeto foi conduzido com Spec-Driven Development: antes de implementar, eu defini requisitos, regras de negócio, critérios de aceite, arquitetura e tarefas.”

Abra:

- [Pasta de especificações](https://github.com/Eliseufera/mathlab/tree/main/specs/001-question-bank)
- [Especificação original](https://github.com/Eliseufera/mathlab/blob/main/specs/001-question-bank/spec.md)
- [Emenda de escopo com login e melhorias](https://github.com/Eliseufera/mathlab/blob/main/specs/001-question-bank/ampliacao-2026-11-28.md)

Mostre rapidamente:

- RF-001 a RF-010: cadastro, edição, filtros, correção, tentativas e histórico.
- CA-01 a CA-14: critérios verificáveis.
- AMP-01 a AMP-09: login, melhorias e conteúdo de cálculo.

Frase de fechamento desta etapa:

> “Esses documentos ficam versionados junto do código, então cada entrega pode ser rastreada até um requisito e um teste.”

## 2. Problema e solução — 2:00 a 3:00

Diga:

> “Questões espalhadas em papel ou planilhas não oferecem filtro, correção imediata nem histórico. O MathLab reúne esse ciclo: cadastrar, praticar, corrigir e acompanhar.”

Mostre a página inicial já autenticada. Aponte:

- 18 questões no banco de demonstração.
- Tentativas, acertos, erros e aproveitamento.
- Acesso rápido para responder e revisar erros.

## 3. Login e proteção — 3:00 a 3:45

Saia da conta e mostre a tela de login. Depois entre novamente.

Diga:

> “A aplicação agora exige conta local. A senha é armazenada com hash, a sessão usa cookie protegido e todos os formulários POST têm CSRF. A conta é criada por comando, então não existe cadastro público.”

Se perguntarem como criar uma conta:

```bash
flask --app app create-user eliseu
flask --app app set-password eliseu
```

Não mostre a senha em uma apresentação pública; use a credencial apenas na demonstração local.

## 4. Banco de questões e cálculo — 3:45 a 5:15

Abra **Questões**.

Diga:

> “O banco tem busca por enunciado ou alternativa, filtros por assunto e dificuldade, ordenação e paginação. Eu adicionei 12 questões de cálculo, então a aplicação já abre com conteúdo real para demonstrar.”

Mostre:

1. Filtro de assunto **Cálculo**.
2. Uma questão de limites, uma de derivadas e uma de integrais.
3. O indicador **Com comentário**.
4. A paginação “Página 1 de 2”.

Abra o formulário **Nova questão** apenas para mostrar:

- enunciado e contador;
- assunto e dificuldade;
- alternativas com uma única correta;
- comentário do gabarito;
- prévia ao vivo.

Não cadastre uma questão descartável durante a apresentação, a menos que queira demonstrar o fluxo completo.

## 5. Prática e correção — 5:15 a 6:30

Abra uma questão fácil de cálculo e responda.

Diga:

> “A correção é imediata. Cada resposta gera exatamente uma tentativa, e o comentário do gabarito aparece depois da escolha. O resultado fica preservado no histórico mesmo se o gabarito for editado depois.”

Mostre:

- banner de acerto ou erro;
- alternativa escolhida;
- resposta correta quando houver erro;
- comentário do gabarito;
- botões para tentar novamente e revisar erros.

## 6. Histórico e evolução — 6:30 a 7:45

Abra **Histórico**.

Diga:

> “As métricas vêm exclusivamente das tentativas registradas. Além do total e do percentual, há evolução diária, desempenho por assunto, meta configurável e exportação CSV.”

Mostre:

- filtros por assunto, dificuldade e período;
- gráfico de evolução;
- meta de aproveitamento;
- revisão de erros;
- botão de exportação CSV.

Se houver erro no banco, abra **Revisar erros** e mostre a alternativa correta e o comentário.

## 7. Arquitetura e testes — 7:45 a 9:00

Abra [plan.md](https://github.com/Eliseufera/mathlab/blob/main/specs/001-question-bank/plan.md) ou a estrutura no README.

Diga:

> “O Flask organiza as rotas em blueprints. As regras ficam em services, o acesso SQL em repositories e a interface em templates. O SQLite usa chaves estrangeiras e consultas parametrizadas. Essa separação permite testar as regras sem depender do navegador.”

No terminal, execute:

```bash
.venv\Scripts\python.exe -m pytest -q
```

Diga o número final de testes aprovados. Não repita o número antigo de 119 testes.

Se quiser mostrar rastreabilidade, abra:

- [Tarefas](https://github.com/Eliseufera/mathlab/blob/main/specs/001-question-bank/tasks.md)
- [Evidências de teste](https://github.com/Eliseufera/mathlab/blob/main/specs/001-question-bank/evidencias-testes.md)

## 8. Fechamento — 9:00 a 10:00

Diga:

> “O MathLab já entrega o ciclo completo: conta local, banco organizado, prática com correção e histórico. O projeto roda offline, tem migração segura do banco, interface responsiva e testes automatizados. O próximo passo natural seria ampliar a taxonomia de assuntos e preparar um deploy, mas isso não foi inventado fora do escopo.”

Feche mostrando:

> https://github.com/Eliseufera/mathlab

> “Projeto MathLab, feito por Eliseu Anacleto.”

## Plano B se a internet falhar

- Abra a pasta `specs/001-question-bank` localmente.
- Use o MathLab já aberto em `http://127.0.0.1:5000`.
- Mostre o terminal com os testes locais.
- Abra `README.md` para instalação e rotas.

## Frases que não devem mais ser usadas

- “O projeto ainda não tem login.”
- “A aplicação está sem autenticação.”
- “São 119 testes.”
- “`/questions` e `/history` ainda respondem 404.”
- “Login é fora do escopo.”

Essas informações correspondiam a etapas anteriores do projeto e não representam a versão atual.
