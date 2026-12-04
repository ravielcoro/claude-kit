# Perfil do projeto: OmniRoute (claude-kit)
Analisado em: 2026-12-04
Repositório: ravielcoro/OmniRoute (fork de cheaper-inference/OmniRoute)

## Stack
- TypeScript — evidência: `tsconfig.json`, `typescript` no `package.json`
- Next.js 16 + React — evidência: `next.config.mjs`, `next`/`react` no `package.json`
- Testes: executor nativo do Node (`node:test`) + Vitest + Playwright — evidência: scripts do `package.json`, `playwright.config.ts`
- Docker — evidência: `Dockerfile`, `docker-compose*.yml`

## Comandos do projeto (os reais, do package.json)
- Dev: `npm run dev` (porta 20128)
- Build: `npm run build`
- Lint: `npm run lint`
- Tipos: `npm run typecheck:core`
- Testes: `npm run test:unit` **e** `npm run test:vitest` (os dois são obrigatórios; cobrem arquivos diferentes)
- Um arquivo de teste: `node --import tsx/esm --test tests/unit/<arquivo>.test.ts`
- E2E: `npm run test:e2e`
- Tudo: `npm run check`

## Comandos ECC para cada tarefa
- Funcionalidade nova → `ecc:plan` → `ecc:feature-dev`
- Bug → `ecc:tdd-workflow` com os testes do projeto (teste que falha primeiro; é a Regra 18 do AGENTS.md). Ignore a meta de 80% de cobertura do ECC: o projeto usa a própria catraca de cobertura.
- Erro de build/tipos → `ecc:react-build` (ou `ecc:build-fix`)
- Revisão → `ecc:code-review` + `ecc:react-review` (o agente `ecc:typescript-reviewer` também serve)
- Segurança (rotas, auth, credenciais, erros) → `ecc:security-review`
- E2E → `ecc:e2e-testing`
- Refatorar → `ecc:refactor-clean`
- Entregar → os gates do próprio projeto (`npm run lint`, `npm run typecheck:core`, `npm run test:unit`, `npm run test:vitest`). **Não** use `ecc:pr` nem `ecc:quality-gate`.

## Avisos
- O `AGENTS.md` (485 linhas, 23 Regras Rígidas) vence o ECC sempre que houver conflito. Destaques: worktree + branch dedicada por tarefa, nunca `git stash`, sem créditos de IA em commits/PRs (Regra 16), erros só via `buildErrorBody()`/`sanitizeErrorMessage()`.
- `.claude/` está no `.gitignore` do projeto de propósito: não grave arquivos de configuração do kit dentro do OmniRoute; este perfil mora no claude-kit.
- O projeto tem hooks próprios (Husky); os hooks do ECC ficam no modo `minimal`.
