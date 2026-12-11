---
name: kit-setup
description: Analisa o projeto atual (stack, scripts de build/teste/lint, instruções já existentes) e propõe o que ativar do ECC, depois grava a configuração do projeto em .claude/settings.json e o perfil em .claude/kit.md. Use quando o claude-kit avisar que o projeto ainda não foi analisado, quando o usuário disser "configura este projeto", "analisa o projeto", "ativa o ECC aqui", ou quando a stack mudou. Não use para escolher o comando de uma tarefa; isso é a skill kit-router.
---

# kit-setup — analisar o projeto e deixar configurado

Objetivo: ativar só o que deixa o trabalho mais eficiente neste projeto, sem
duplicar nem brigar com o que ele já tem. Fale com o usuário em português,
curto e direto.

## 1. Levantar evidências (só leitura)

Olhe a raiz do projeto e registre o que encontrou, com o arquivo que prova:

- **Stack**: `package.json` (dependências: react, next, vue, express…),
  `tsconfig.json`, `pyproject.toml`/`requirements.txt` (fastapi, django…),
  `go.mod`, `Cargo.toml`, `pom.xml`/`build.gradle*`, `pubspec.yaml`,
  `CMakeLists.txt`, `Dockerfile`/`docker-compose*`.
- **Comandos reais do projeto**: os scripts do `package.json` (`build`, `test`,
  `lint`, `typecheck`, `dev`), `Makefile`, `justfile`, workflows em
  `.github/workflows/`. Use os nomes que existem; não invente.
- **Instruções que já existem**: `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`,
  `.claude/skills/`, `.claude/hooks/`. Anote se o projeto já tem um sistema
  próprio de agentes, hooks ou regras.
- **O ECC está carregado nesta sessão?** Verifique se há skills/comandos `ecc:*`
  disponíveis.

## 2. Decidir o plano (o menor que resolve)

- **Ativar o ECC no projeto** quando for um projeto de código. Se o projeto já
  tem hooks ou um sistema de agentes próprio e pesado (ex.: um `CLAUDE.md` longo
  com regras rígidas, hooks em `.claude/settings.json`), avise que os hooks do ECC
  podem conflitar e recomende o perfil de hooks `minimal` (escolhido na
  instalação do ECC com `npx ecc-universal setup`) ou usar só os comandos.
- **Comandos para este projeto**: monte a lista a partir da tabela da skill
  `kit-router` + os comandos da linguagem detectada (ex.: TypeScript/React →
  `ecc:react-review`, `ecc:react-test`; Python → `ecc:python-review`;
  Go → `ecc:go-review`, `ecc:go-test`, `ecc:go-build`).
- **Regras do ECC (`rules/`)**: NÃO ative por padrão — ficam sempre no contexto e
  gastam tokens. Só ofereça se o usuário quiser padrões mais rígidos; nesse caso
  use o fluxo oficial `ecc:project-init` (dry-run primeiro).
- **Não** proponha MCPs, permissões amplas de shell nem nada que o projeto não
  mostre que precisa.

## 3. Mostrar o plano e pedir UMA confirmação

Mostre em poucas linhas: stack detectada (com evidência), o que será gravado,
os comandos escolhidos e qualquer aviso de conflito. Pergunte uma vez. Se o
usuário recusar, não grave nada e não pergunte de novo nesta sessão.

## 4. Gravar (só depois do "sim")

**Antes, verifique se o projeto aceita a pasta `.claude/`:**
`git check-ignore -v .claude/kit.md`. Se ela for ignorada (ou as regras do
projeto proibirem arquivos de agente), **não** mexa no projeto: grave só o
perfil em `profiles/<nome-da-pasta-do-repo>.md` no repositório
`ravielcoro/claude-kit` e faça commit/push lá (o hook do kit lê esse arquivo).
O ECC e o kit já são instalados em toda sessão pelo script do ambiente, então
o passo 1 abaixo não é necessário nesse caso. Se não houver como enviar ao
claude-kit nesta sessão, mostre o perfil ao usuário e diga isso.

1. **`.claude/settings.json`** — faça *merge* com o que já existe (nunca apague
   chaves). Acrescente:

   ```json
   {
     "extraKnownMarketplaces": {
       "ecc": { "source": { "source": "github", "repo": "affaan-m/ECC", "ref": "4adeee6732a12d1540f49a4d50a38ce8c97f9a53" } },
       "claude-kit": { "source": { "source": "github", "repo": "ravielcoro/claude-kit" } },
       "context-mode": { "source": { "source": "github", "repo": "mksglu/context-mode", "ref": "e7a45fc15ce434c8fd48bb45230811a9ef1b871e" } }
     },
     "enabledPlugins": { "ecc@ecc": true, "kit@claude-kit": true, "context-mode@context-mode": true }
   }
   ```

   Isso faz qualquer sessão aberta neste repositório (inclusive na nuvem)
   oferecer/carregar o ECC, o claude-kit e o context-mode (economia de contexto:
   saídas grandes de comandos ficam numa base local pesquisável em vez de irem
   inteiras para a conversa; exige Node.js 24.15+). O modelo está em
   `templates/project-settings.json` deste plugin.

2. **`.claude/kit.md`** — o perfil do projeto, que o claude-kit lê nas próximas
   sessões (é o que marca o projeto como "já analisado"):

   ```markdown
   # Perfil do projeto (claude-kit)
   Analisado em: AAAA-MM-DD

   ## Stack
   - <stack> — evidência: <arquivo>

   ## Comandos do projeto
   - Build: `<comando real>`
   - Testes: `<comando real>`
   - Lint/typecheck: `<comando real>`
   - Dev: `<comando real>`

   ## Comandos ECC para cada tarefa
   - Funcionalidade nova → ecc:plan → ecc:feature-dev
   - Bug → ecc:tdd-workflow (erro de build → ecc:build-fix)
   - Revisão → ecc:code-review + <revisor da linguagem>
   - … (só o que se aplica a este projeto)

   ## Avisos
   - <conflitos ou cuidados encontrados; ou "nenhum">
   ```

3. Diga o que foi gravado e lembre que os plugins passam a carregar **na
   próxima sessão** (as configurações são lidas quando a sessão abre). Ofereça
   commitar os dois arquivos para valer para sempre neste repositório.

## Regras

- Nunca sobrescreva `CLAUDE.md`, `AGENTS.md` nem hooks existentes.
- Se o projeto proíbe mudar arquivos de instrução de agentes sem aprovação
  (ex.: regras no `AGENTS.md`), siga essa regra e só proponha.
- Se a stack mudar depois, rode esta skill de novo e atualize `.claude/kit.md`.
