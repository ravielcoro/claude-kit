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
/plugin marketplace add https://github.com/affaan-m/ECC
/plugin install ecc@ecc
/plugin marketplace add ravielcoro/claude-kit
/plugin install kit@claude-kit
```

Este repositório é privado: o computador precisa ter acesso ao seu GitHub
(por exemplo, `gh auth login` feito). Requisitos: Claude Code 2.1+, Git e
Node.js 18+.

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
```

## Vídeos de dossiê

Duas skills para vídeo vertical 9:16 no estilo documental: `dossier-video-creator`
(roteirista, voz, edição, revisão e render) e `press-archive-research` (fontes,
imagens reais, direitos e prints de matéria). Nada caro roda antes de passar na
revisão. Teste com o caso fictício:

```bash
X=skills/dossier-video-creator/scripts/dossie.sh
$X novo teste --exemplo
$X roteiro teste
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
