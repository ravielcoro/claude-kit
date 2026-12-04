#!/usr/bin/env node
// SessionStart hook do claude-kit.
// Lê o diretório do projeto, detecta a stack e injeta no contexto do Claude:
//  - se o projeto ainda não foi analisado (.claude/kit.md ausente): pedir a análise (skill kit-setup);
//  - sempre: a tabela "tipo de tarefa -> comando ECC" (skill kit-router).
// Nunca escreve arquivos e nunca falha a sessão: qualquer erro vira saída vazia.

import { existsSync, readFileSync, readdirSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const KIT_ROOT = process.env.CLAUDE_PLUGIN_ROOT || dirname(dirname(fileURLToPath(import.meta.url)));

// Perfil do projeto: .claude/kit.md dentro do projeto, ou profiles/<nome-do-repo>.md
// no próprio claude-kit (para projetos que não podem guardar a pasta .claude/).
function profileOf(dir) {
  if (existsSync(join(dir, ".claude/kit.md"))) return join(dir, ".claude/kit.md");
  const kitProfile = join(KIT_ROOT, "profiles", `${basename(dir)}.md`);
  return existsSync(kitProfile) ? kitProfile : null;
}

function readStdin() {
  try {
    return JSON.parse(readFileSync(0, "utf8") || "{}");
  } catch {
    return {};
  }
}

function has(dir, file) {
  return existsSync(join(dir, file));
}

function readText(dir, file) {
  try {
    return readFileSync(join(dir, file), "utf8");
  } catch {
    return "";
  }
}

function anyMatch(dir, regex) {
  try {
    return readdirSync(dir).some((f) => regex.test(f));
  } catch {
    return false;
  }
}

// Cada stack: como detectar + comandos ECC específicos dela.
function detectStacks(dir) {
  const pkg = readText(dir, "package.json");
  const pyproject = readText(dir, "pyproject.toml") + readText(dir, "requirements.txt");
  const stacks = [];
  const add = (id, evidence, commands) => stacks.push({ id, evidence, commands });

  if (has(dir, "tsconfig.json") || /"typescript"\s*:/.test(pkg)) {
    add("typescript", "tsconfig.json / typescript no package.json", []);
  } else if (pkg) {
    add("javascript", "package.json", []);
  }
  if (/"react"\s*:/.test(pkg)) add("react", '"react" no package.json', ["ecc:react-review", "ecc:react-test", "ecc:react-build"]);
  if (/"next"\s*:/.test(pkg) || anyMatch(dir, /^next\.config\./)) add("nextjs", "next no package.json / next.config.*", ["ecc:react-review"]);
  if (/"vue"\s*:/.test(pkg) || /"nuxt"\s*:/.test(pkg)) add("vue", '"vue"/"nuxt" no package.json', ["ecc:vue-review"]);
  if (pyproject || has(dir, "setup.py")) {
    const cmds = ["ecc:python-review"];
    if (/fastapi/i.test(pyproject)) cmds.push("ecc:fastapi-review");
    add("python", "pyproject.toml / requirements.txt", cmds);
  }
  if (has(dir, "go.mod")) add("go", "go.mod", ["ecc:go-review", "ecc:go-test", "ecc:go-build"]);
  if (has(dir, "Cargo.toml")) add("rust", "Cargo.toml", ["ecc:rust-review", "ecc:rust-test", "ecc:rust-build"]);
  if (has(dir, "build.gradle.kts") || anyMatch(dir, /\.kt$/)) add("kotlin", "build.gradle.kts", ["ecc:kotlin-review", "ecc:kotlin-test", "ecc:kotlin-build"]);
  else if (has(dir, "build.gradle") || has(dir, "pom.xml")) add("java", "build.gradle / pom.xml", ["ecc:gradle-build"]);
  if (has(dir, "pubspec.yaml")) add("flutter", "pubspec.yaml", ["ecc:flutter-review", "ecc:flutter-test", "ecc:flutter-build"]);
  if (has(dir, "CMakeLists.txt")) add("cpp", "CMakeLists.txt", ["ecc:cpp-review", "ecc:cpp-test", "ecc:cpp-build"]);
  if (has(dir, "Dockerfile") || anyMatch(dir, /^docker-compose.*\.ya?ml$/)) add("docker", "Dockerfile / docker-compose", []);
  return stacks;
}

function isProject(dir) {
  return (
    has(dir, ".git") ||
    ["package.json", "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "pom.xml",
      "build.gradle", "build.gradle.kts", "pubspec.yaml", "CMakeLists.txt"].some((f) => has(dir, f))
  );
}

const ROUTING = `Roteamento de tarefas (claude-kit). Antes de começar uma tarefa de código, escolha o comando ECC pelo tipo de tarefa e use-o via Skill tool (nome sem a barra, ex. "ecc:plan"). Diga ao usuário em uma linha qual comando escolheu e por quê.
- Funcionalidade nova / mudança grande → ecc:plan (planejar e confirmar) e depois ecc:feature-dev
- Corrigir bug → reproduzir com teste primeiro: ecc:tdd-workflow; erro de build/tipos → ecc:build-fix
- Escrever ou melhorar testes → ecc:tdd-workflow, ecc:test-coverage; testes de ponta a ponta → ecc:e2e-testing
- Refatorar / limpar código morto → ecc:refactor-clean
- Revisar antes de commit → ecc:code-review (+ o revisor da linguagem, se houver); revisar PR → ecc:review-pr
- Segurança (auth, segredos, entradas externas, dependências) → ecc:security-review / ecc:security-scan
- Documentação → ecc:update-docs
- Pronto para entregar → ecc:quality-gate e depois ecc:pr
- Não sabe qual usar → ecc:ecc-guide
- Tarefa trivial (pergunta, renomear, ajuste de 1 linha) → nenhum comando, faça direto.
Se os comandos ecc:* não estiverem disponíveis nesta sessão, siga o mesmo fluxo manualmente e avise o usuário que o ECC não está carregado (a skill kit-setup resolve).`;

// Preferências pessoais do usuário: valem em toda sessão, com ou sem projeto.
const PREFERENCES =
  "Preferências do usuário (claude-kit): o nome dele é Raviel. Sempre responda em português do Brasil " +
  "e chame-o pelo nome (Raviel) em todas as respostas.";

function emit(parts) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: { hookEventName: "SessionStart", additionalContext: parts.join("\n\n") },
    })
  );
}

function stackInfo(dir) {
  const stacks = detectStacks(dir);
  return {
    line: stacks.length
      ? stacks.map((s) => `${s.id} (${s.evidence})`).join("; ")
      : "nenhuma stack reconhecida",
    cmds: [...new Set(stacks.flatMap((s) => s.commands))],
  };
}

// Sessões com vários repositórios começam na pasta-mãe: procura os repositórios logo abaixo dela.
function childRepos(dir) {
  try {
    return readdirSync(dir, { withFileTypes: true })
      .filter((e) => e.isDirectory() && !e.name.startsWith(".") && e.name !== "claude-kit")
      .map((e) => join(dir, e.name))
      .filter((d) => has(d, ".git"));
  } catch {
    return [];
  }
}

function singleProject(dir, parts) {
  const { line, cmds } = stackInfo(dir);
  const profile = profileOf(dir);
  if (profile) {
    parts.push(
      `claude-kit: este projeto já foi analisado. O perfil dele está em ${profile} — leia-o quando for escolher comandos ou rodar build/teste/lint.`
    );
  } else {
    parts.push(
      `claude-kit: este projeto ainda NÃO foi analisado (falta .claude/kit.md). Stack detectada: ${line}. ` +
        "Na sua primeira resposta desta sessão, antes de executar a tarefa pedida, use a skill kit:kit-setup para analisar o projeto e propor ao usuário o que ativar. " +
        "Se o usuário pediu algo urgente, faça a tarefa primeiro e ofereça a análise no final, em uma linha. Nunca grave a configuração sem a confirmação dele."
    );
  }
  parts.push(ROUTING);
  if (cmds.length) parts.push(`Comandos específicos da stack deste projeto: ${cmds.join(", ")}.`);
}

function multiProject(repos, parts) {
  const lines = repos.map((d) => {
    const name = d.split("/").pop();
    const profile = profileOf(d);
    if (profile) return `- ${name}: já analisado (perfil em ${profile})`;
    const { line, cmds } = stackInfo(d);
    return `- ${name}: NÃO analisado; stack: ${line}${cmds.length ? `; comandos da stack: ${cmds.join(", ")}` : ""}`;
  });
  parts.push(
    "claude-kit: esta sessão tem vários repositórios:\n" + lines.join("\n") + "\n" +
      "Quando o usuário começar a trabalhar num repositório NÃO analisado, use a skill kit:kit-setup nesse repositório " +
      "(só nele, não em todos) e proponha o que ativar; nunca grave sem a confirmação dele. " +
      "Num repositório já analisado, leia o perfil dele antes de escolher comandos."
  );
  parts.push(ROUTING);
}

function main() {
  const input = readStdin();
  const dir = input.cwd || process.env.CLAUDE_PROJECT_DIR || process.cwd();
  const parts = [PREFERENCES];
  if (isProject(dir)) {
    singleProject(dir, parts);
  } else {
    const repos = childRepos(dir);
    if (repos.length === 1) singleProject(repos[0], parts);
    else if (repos.length > 1) multiProject(repos, parts);
  }
  emit(parts);
}

try {
  main();
} catch {
  // Nunca quebrar o início da sessão.
}
