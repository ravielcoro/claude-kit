---
name: kit-router
description: Escolhe o comando ECC certo para a tarefa de código que o usuário acabou de pedir (feature, bug, teste, refatoração, revisão, segurança, docs, entrega) e o executa. Use no início de qualquer tarefa de programação que não seja trivial. Não use para configurar o projeto; isso é a skill kit-setup.
---

# kit-router — cada tarefa com o comando certo

1. **Classifique o pedido** usando a tabela abaixo. Se o projeto tiver
   `.claude/kit.md`, leia-o: ele lista os comandos e scripts reais deste projeto.
2. **Diga em uma linha** qual comando vai usar e por quê
   (ex.: "Vou usar `ecc:tdd-workflow`: é um bug, então começo por um teste que o reproduz.").
3. **Execute** o comando pelo Skill tool (nome sem barra, ex. `ecc:plan`).
4. Ao terminar código não trivial, passe por `ecc:code-review` antes de declarar pronto.

| Tarefa | Comando ECC | Observação |
|---|---|---|
| Funcionalidade nova / mudança grande | `ecc:plan` → `ecc:feature-dev` | Planejar e confirmar com o usuário antes de codar |
| Bug | `ecc:tdd-workflow` | Teste que falha primeiro, depois a correção |
| Erro de build, tipos ou dependências | `ecc:build-fix` | Ou `ecc:<linguagem>-build` |
| Testes / cobertura | `ecc:tdd-workflow`, `ecc:test-coverage` | E2E: `ecc:e2e-testing` |
| Refatorar / limpar | `ecc:refactor-clean` | Sem mudar comportamento |
| Revisar antes de commit | `ecc:code-review` | + `ecc:<linguagem>-review` |
| Revisar um PR | `ecc:review-pr` | |
| Segurança | `ecc:security-review`, `ecc:security-scan` | Auth, segredos, entradas externas |
| Documentação | `ecc:update-docs` | |
| Entregar | `ecc:quality-gate` → `ecc:pr` | |
| Não sei qual usar | `ecc:ecc-guide` | |
| Trivial (pergunta, ajuste de 1 linha) | nenhum | Faça direto |

Revisores e builds por linguagem disponíveis no ECC: `react-*`, `vue-review`,
`python-review`, `fastapi-review`, `go-*`, `rust-*`, `kotlin-*`, `cpp-*`,
`flutter-*`, `gradle-build` (`*` = `review`, `test`, `build`).

## Regras

- Se as instruções do próprio projeto (`CLAUDE.md`, `AGENTS.md`) mandam um fluxo
  diferente, o do projeto vence; use o ECC só onde não houver conflito.
- Se os comandos `ecc:*` não estiverem carregados, siga o mesmo fluxo à mão e
  avise uma vez que o ECC não está ativo (a skill `kit-setup` resolve).
- Não encadeie comandos que o usuário não precisa: o objetivo é eficiência.
