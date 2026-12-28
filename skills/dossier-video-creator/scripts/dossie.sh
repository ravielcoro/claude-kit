#!/usr/bin/env bash
# Comando unico do pipeline. Os casos ficam em ./assets/<caso> (mude com DOSSIE_DIR).
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1
ajuda() { cat <<'A'
Uso: dossie.sh <comando> <caso> [opções]

  novo      cria a pasta do caso (--exemplo copia o caso fictício)
  roteiro   valida roteiro.json, revisa e gera o rascunho para leitura (--ok registra a aprovação do usuário)
  assets    organiza midia/, gera timeline.json e legendas (--buscar procura foto livre)
  voz       gera a narração (--rascunho: rápida, só para ensaio | --teste: só a primeira cena)
  preview   trecho em 720p (--inicio 0 --duracao 20)
  check     ensaio geral: texto, mídia, voz, som, quadros e tempo de render (--visual-ok depois de olhar)
  render    vídeo final 1080x1920 (--teste aceita voz de rascunho)

Ordem: novo, roteiro, assets, voz --rascunho, preview, check, voz, check, render
A
}
[ $# -ge 2 ] || { ajuda; exit 1; }
cmd=$1; nome=$2; shift 2
[[ "$nome" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "ERRO: nome do caso só com letras, números, - e _"; exit 1; }
C="${DOSSIE_DIR:-assets}/$nome"
# Python separado para a voz pesada, se existir
PY="${DOSSIER_CACHE:-$HOME/.cache/dossier}/venv-voz/bin/python"; [ -x "$PY" ] || PY=python3
P() { "$PY" "$R/tools/prepare_assets.py" "$@"; }
D() { "$PY" "$R/scripts/dossier.py" "$@"; }
[ "$cmd" = novo ] || [ -f "$C/roteiro.json" ] || { echo "ERRO: falta $C/roteiro.json"; exit 1; }
op=${1:-}
# Caso de quadrinho usa o motor de HQ com os mesmos nomes de comando
if [ "$cmd" != novo ] && grep -q '"tema": *"hq"' "$C/roteiro.json"; then
  H() { "$PY" "$R/scripts/hq.py" "$1" --case "$C" "${@:2}"; }
  case "$cmd" in
    roteiro) H mapa "$@" ;;
    voz) H voz "$@"; H montar ;;
    preview) H teste "$@" ;;
    check) H checa; H montar; H previa; echo "Olhe work/preview.jpg e passe pelo agente diretor-edicao" ;;
    render) H render ;;
    *) echo "Em HQ: roteiro [--ok], voz [--rascunho], preview [--inicio N], check, render"; exit 1 ;;
  esac
  exit
fi
case "$cmd" in
  novo)
    mkdir -p "$C/midia"
    if [ "$op" = --exemplo ]; then [ -e "$C/roteiro.json" ] && { echo "ERRO: $C já tem roteiro"; exit 1; }; cp -r "$R/exemplos/farol-das-pedras/." "$C/"; fi
    echo "Criado: $C. Escreva roteiro.json seguindo $R/prompts/roteirista-dossie.md" ;;
  roteiro)
    P roteiro --case "$C"
    if [ "$op" = --ok ]; then D approve --case "$C"; else D review --case "$C"; fi ;;
  assets)
    if [ "$op" = --buscar ]; then P buscar --case "$C"; else P midia --case "$C"; fi
    P timeline --case "$C" ;;
  voz)
    P roteiro --case "$C"
    case "$op" in
      --rascunho) DOSSIER_VOICE=rascunho D voice --case "$C" ;;
      --teste) D voice-test --case "$C"; exit ;;
      *) D voice --case "$C" ;;
    esac
    D audio --case "$C"; P timeline --case "$C" ;;
  preview) "$PY" "$R/tools/render_video.py" preview --case "$C" "$@" ;;
  check) if [ "$op" = --visual-ok ]; then D approve-look --case "$C"; else P roteiro --case "$C"; D audio --case "$C"; D preflight --case "$C"; fi ;;
  render) "$PY" "$R/tools/render_video.py" final --case "$C" "$@" ;;
  *) ajuda; exit 1 ;;
esac
