# claude-kit

Kit pessoal para o Claude Code, montado em cima do
[ECC](https://github.com/affaan-m/ECC) (everything-claude-code).

## O que ele faz

1. **Ao abrir qualquer projeto**, um hook de início de sessão detecta a stack
   (TypeScript, React, Next, Python, Go, Rust…) e verifica se o projeto já foi
   analisado (arquivo `.claude/kit.md`).
   - **Ainda não foi analisado:** o Claude roda a skill `kit-setup`. Ela analisa
     o projeto, mostra o que vale ativar e, **depois do seu "sim"**, grava
     `.claude/settings.json` (liga o ECC e este kit no projeto) e
     `.claude/kit.md` (perfil: stack, comandos de build/teste/lint, comandos ECC
     escolhidos).
   - **Já foi analisado:** o Claude só lê o perfil.
   - **Sessão com vários repositórios:** o hook lista cada repositório e se ele já
     foi analisado; a análise é oferecida quando você começa a trabalhar em um deles.
2. **Em cada tarefa**, a skill `kit-router` escolhe o comando ECC certo
   (bug → `ecc:tdd-workflow`, feature → `ecc:plan` → `ecc:feature-dev`,
   revisão → `ecc:code-review`, segurança → `ecc:security-review`…), avisa em
   uma linha qual escolheu e executa.

Nada é gravado sem a sua confirmação. O hook só lê arquivos.

**Preferências pessoais:** o hook também avisa ao Claude, em toda sessão, para responder em português do Brasil e chamar o usuário de Raviel (constante `PREFERENCES` em `hooks/session-start.mjs`).

## Instalar no seu computador (uma vez, vale para todos os projetos)

Dentro do Claude Code:

```
/plugin marketplace add https://github.com/affaan-m/ECC.git#4adeee6732a12d1540f49a4d50a38ce8c97f9a53
/plugin install ecc@ecc
/plugin marketplace add ravielcoro/claude-kit
/plugin install kit@claude-kit
/plugin marketplace add https://github.com/mksglu/context-mode.git#e7a45fc15ce434c8fd48bb45230811a9ef1b871e
/plugin install context-mode@context-mode
```

**context-mode** (versão 2.2.12, fixada no commit `e7a45fc`) economiza a janela de
contexto. Saídas grandes de comandos, arquivos e páginas ficam numa base local
pesquisável, e só o resumo vai para a conversa. Ele também guarda o estado da
sessão para ela continuar depois de uma compactação. Roda tudo localmente; a
única consulta externa é ao npm, para avisar quando há versão nova. Licença
Elastic-2.0 (uso pessoal liberado). **Exige Node.js 24.15+**: com um Node mais
antigo no `PATH`, os hooks dele se desligam sozinhos e as ferramentas `ctx_*`
não funcionam. Confira com `/context-mode:ctx-doctor`.

O ECC fica fixado num commit testado (`4adeee6`, versão 2.2.3) para não receber
mudanças do autor sem revisão. O context-mode segue a mesma regra. Para atualizar, troque o identificador aqui, em
`templates/project-settings.json`, em `skills/kit-setup/SKILL.md` e no script do
ambiente na nuvem.

Este repositório é privado: o computador precisa ter acesso ao seu GitHub
(por exemplo, `gh auth login` feito). Requisitos: Claude Code 2.1+, Git e
Node.js 18+ (24.15+ para o context-mode).

Depois, abra qualquer projeto e comece a sessão normalmente: na primeira vez o
Claude oferece a análise.

## Deixar fixo num repositório (inclusive nas sessões na nuvem)

Aceite a análise do `kit-setup` e faça commit de `.claude/settings.json` e
`.claude/kit.md`. Toda sessão aberta naquele repositório passa a carregar o ECC
e este kit. O modelo do arquivo está em
[`templates/project-settings.json`](templates/project-settings.json).

## Atualizar

```
/plugin marketplace update claude-kit
/plugin marketplace update ecc
/plugin marketplace update context-mode
```

## Estrutura

```
.claude-plugin/marketplace.json   catálogo (marketplace "claude-kit")
.claude-plugin/plugin.json        plugin "kit"
hooks/hooks.json                  hook de início de sessão
hooks/session-start.mjs           detecção da stack + contexto para o Claude
skills/kit-setup/SKILL.md         análise e configuração do projeto
skills/kit-router/SKILL.md        tarefa → comando ECC
templates/project-settings.json   modelo de .claude/settings.json
```
