# Emenda de escopo — Login e melhorias do MathLab

- **Data**: 28/11/2026
- **Projeto**: MathLab
- **Base**: [spec.md](./spec.md), [plan.md](./plan.md) e [tasks.md](./tasks.md)
- **Motivo**: ampliação explicitamente solicitada pelo usuário após o MVP validado.

Esta emenda registra as novas decisões sem reescrever retroativamente o documento original. Em caso de conflito, esta seção vale para a ampliação de 28/11/2026.

## 1. Decisões aprovadas

1. **Conta local**: login com usuário e senha, criado por comando, protegendo todas as telas da aplicação.
2. **Melhorias nas quatro áreas**: questões/formulário, banco/filtros, prática/correção e histórico/dashboard.
3. **Conteúdo de cálculo**: banco de demonstração com limites, derivadas, integrais e aplicações.

## 2. Requisitos adicionais

| ID | Requisito |
|---|---|
| **AMP-01** | Criar e redefinir contas locais pelos comandos `create-user` e `set-password`, sem cadastro público. |
| **AMP-02** | Proteger rotas com sessão Flask, cookie `HttpOnly`, `SameSite=Lax` e chave local persistida fora do Git. |
| **AMP-03** | Manter CSRF em todos os POST, inclusive login/logout, com rejeição segura de tokens inválidos. |
| **AMP-04** | Adicionar comentário do gabarito, busca, ordenação, paginação e duplicação de questões. |
| **AMP-05** | Exibir o comentário depois da resposta e oferecer revisão dos erros. |
| **AMP-06** | Adicionar gráfico diário, meta de aproveitamento e exportação CSV ao histórico. |
| **AMP-07** | Preservar o resultado e os textos da tentativa como snapshots, mesmo se o gabarito for editado depois. |
| **AMP-08** | Migrar bancos existentes sem apagar questões, alternativas ou tentativas. |
| **AMP-09** | Incluir o assunto Cálculo e 12 questões idempotentes de demonstração. |

## 3. Critérios de aceite da ampliação

- **AMP-CA-01**: visitante acessando rota protegida é redirecionado para `/auth/login`.
- **AMP-CA-02**: login válido cria sessão e redireciona; login inválido retorna erro sem revelar qual credencial falhou.
- **AMP-CA-03**: `next` externo, com barras ou codificado não é usado para redirecionar.
- **AMP-CA-04**: banco legado é migrado e seus registros continuam presentes.
- **AMP-CA-05**: busca, filtros, ordenação e paginação retornam somente o conjunto esperado.
- **AMP-CA-06**: tentativa incorreta exibe comentário e entra na revisão de erros.
- **AMP-CA-07**: meta e exportação CSV funcionam com os filtros selecionados.
- **AMP-CA-08**: executar `seed-demo` duas vezes não duplica questões.

## 4. Limites explícitos

- As contas locais protegem o acesso, mas o banco de questões e o histórico continuam globais. Não há isolamento de dados por usuário.
- Não há cadastro público, recuperação de senha por e-mail, nuvem ou sincronização.
- O servidor embutido do Flask é indicado para desenvolvimento e apresentação local.
- A chave de sessão é gravada em `instance/.secret_key`, ignorada pelo Git.

## 5. Evidências

- Testes automatizados em `tests/test_auth.py`, `tests/test_migrations.py`, `tests/test_question_improvements.py`, `tests/test_history_improvements.py`, `tests/test_demo_data.py` e `tests/test_security.py`.
- Evidência consolidada em [evidencias-testes.md](./evidencias-testes.md).
- Roteiro de apresentação em [docs/roteiro-apresentacao.md](../../docs/roteiro-apresentacao.md).
