# Relatório — MathLab — semana 6

## Viabilidade

- Grupo: Dupla 11
- Integrante: Eliseu Anacleto
- Repositório: https://github.com/Eliseufera/mathlab
- README: https://github.com/Eliseufera/mathlab/blob/main/README.md
- Exemplo: https://github.com/Eliseufera/mathlab/commit/6509f91
- Veredito: Atende

O relato separa fundação e recorte. CA-01 a CA-12 seguem não implementados. CA-13 e CA-14 ficam parciais: 404 genérico e autoescape/CSRF, sem rota de questão nem SQL de negócio. `python -m pytest -q` no clone limpo do commit `6509f91` deu 15 testes verdes. O checklist manual marca os 404 de Questões e Histórico como limitação, não como sucesso. O teste a partir só da URL pública instalou a venv, subiu o Flask e recebeu 200 em `GET /`.

## SWOT

### Forças

O README descreve clone, venv, `requirements.txt`, `SECRET_KEY`, `MATHLAB_DATABASE`, SQLite sem serviço externo, execução e o resultado esperado dos testes. O texto não promete cadastro, correção nem histórico. D-16 continua sem ratificação, como na semana 5.

### Fraquezas

Os 15 testes cobrem fábrica, configuração, 404, CSRF e autoescape. Nenhum cobre o recorte da semana 3, porque as rotas ainda não existem. Eu não repeti o Pytest neste parecer; os números estão no relato.

### Oportunidades

Schema, CRUD e histórico (`T012` em diante) são o que falta para o mesmo README passar a demonstrar o fluxo principal.

### Ameaças

Marcar o recorte como validado porque a fundação está verde. O próprio texto recusa essa leitura; apagá-la no README desfaz a transparência desta semana.

## Stack técnica

**Parecer: Sem mudança.** Python, Flask, SQLite da biblioteca padrão e Pytest continuam. CSRF segue token manual, sem Flask-WTF.

## Recomendação

**Mantenham o README descrevendo só a fundação até existirem schema, CRUD, correção e histórico.**

Quem clonar hoje consegue instalar, abrir a página inicial e rodar os 15 testes. O banco de questões continua pendente, e o relato diz isso.
