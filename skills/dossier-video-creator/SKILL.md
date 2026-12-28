---
name: dossier-video-creator
description: Cria vídeo vertical 9:16 completo no estilo dossiê criminal (true crime) só a partir do tema, com pesquisa com fontes, roteiro, narração em português, trilha, imagens de acervo, legendas e MP4 final conferido. Use quando pedirem vídeo de crime real, dossiê, caso criminal ou vídeo para o Arquivo Sombrio, mesmo que só digam o nome do caso.
---

# Vídeo de dossiê criminal 9:16

Entrada: o caso e, se vier, a duração (padrão 135 s). Saída em `assets/<caso>/out/`: `final_9x16.mp4`, `qa_report.md`, `creditos.txt`, `legendas.srt` e `legendas.ass`.

```bash
X=<pasta desta skill>/scripts/dossie.sh      # rode na pasta do projeto; os casos ficam em ./assets/<caso>
```

| Peça | Onde |
|---|---|
| Roteirista | `prompts/roteirista-dossie.md` |
| Roteirista de HQ (`scripts/hq.py`) | `prompts/roteirista-hq.md` |
| Formato do roteiro | `schema/roteiro.schema.json` |
| Mídia, timeline e legendas | `tools/prepare_assets.py` |
| Prévia e render | `tools/render_video.py` (motor em `assets/remotion`) |
| Revisões e travas | `scripts/review.py`, `scripts/qa.py` |
| Exemplo fictício | `exemplos/farol-das-pedras` (`$X novo teste --exemplo`) |

## Regra de ouro

**Nada caro roda antes de passar na revisão.** O programa bloqueia sozinho:

| Etapa | Só roda se | Custo |
|---|---|---|
| `voz` | revisão do roteiro aprovada e "ok" do usuário | alto |
| `render` | `check` aprovado, prévia olhada (`check --visual-ok`), nada mudou depois e voz definitiva | alto |

Reprovou, conserte a causa e rode de novo a etapa barata. Não preencha nota nem aprove visual sem ter lido e olhado de verdade. Só gere vídeo quando o usuário pedir.

## Fluxo

1. **Criar.** `$X novo <caso>`. Na primeira vez, `python3 scripts/dossier.py install --case assets/<caso>`.
2. **Pesquisar fatos e imagens juntos.** Siga a skill `press-archive-research`. Caso recente ou sem julgamento: avise antes de escrever. Liste as imagens reais **do caso** que existem. Se não cobrirem 90% das cenas, diga ao usuário o que falta ou sugira outro caso.
3. **Escrever.** Assuma o papel de `prompts/roteirista-dossie.md`, leia `references/roteiro.md` e grave `assets/<caso>/roteiro.json`.
4. **Revisar.** `$X roteiro <caso>`. O programa confere fontes, gancho, frases prontas, virada, pergunta e imagens. Depois leia o roteiro como quem nunca ouviu falar do caso e preencha nota e motivo em `script/review.json`. Abaixo de 8, reescreva em vez de subir a nota. Mudou a fala, a ficha zera.
   **Redação.** Antes do ok, passe o caso pelo agente `editor-manchetes` (com o texto integral das matérias) e depois pelo `narrador-jornalista`, ambos em `agents/` do kit. Confira cada mudança contra a fonte, aplique e rode `$X roteiro <caso>` de novo.
5. **Ok do usuário.** Mostre `script/script_draft.md`. Aprovou, `$X roteiro <caso> --ok`.
6. **Mídia.** Ponha arquivos em `midia/` com o id da cena no nome (`s03_fachada.jpg`), rode `$X assets <caso>` e preencha `midia/direitos.json`: direitos, origem, `relacao` (`caso` ou `referencia`) e `prova`. `$X assets <caso> --buscar` procura foto livre. **Olhe** `research/contact_sheet.html` e tire o que não combina.
7. **Ensaio barato.** `$X voz <caso> --rascunho` narra tudo em segundos com voz provisória. `$X preview <caso>` mostra 20 s em 720p e `$X check <caso>` faz o ensaio geral. Conserte tudo aqui.
8. **Voz definitiva.** Gravação do usuário em `assets/<caso>/assets/voice_full.m4a` (ponha `"voz_humana": true` no roteiro), ou `$X voz <caso> --teste` para ele ouvir uma cena e, aprovada, `$X voz <caso>`.
9. **Check final.** `$X check <caso>` de novo. Olhe `work/preview.jpg` inteira. Chame o agente `diretor-edicao` (arquivo `agents/diretor-edicao.md` do kit) com a pasta do caso, corrija todo item `BLOQUEIA` e chame de novo. Com a aprovação dele, `$X check <caso> --visual-ok`.
10. **Render.** `$X render <caso>` em segundo plano. Leia `out/qa_report.md`, olhe `out/qa_frames.jpg`, passe o vídeo pronto pelo `diretor-edicao` e só então entregue vídeo e créditos. Entregue sempre em 1080x1920, nunca uma cópia reduzida.

O render grava por cena e reaproveita as que não mudaram.

### Conectores

- **Voz:** arquivo pronto, Faber (Qwen3-TTS, baixa do Hugging Face), rota compatível com OpenAI no `.env`, rascunho (Piper). Um novo entra em `synth()` de `scripts/voice.py`.
- **Imagem:** Wikimedia, Internet Archive, Open Images (só referência), Europeana e Brave com chave. Um novo entra em `PROVIDERS` de `fetch_archive.py`.
- **Trilha:** original, feita por código em `scripts/score.py`, muda de clima com os atos. Música do usuário entra como `assets/<caso>/assets/trilha_suspense.mp3`, `trilha_tensao` ou `trilha_drama`; só com licença para uso comercial.
- **Tempo das palavras:** Whisper se já estiver no cache; senão Parakeet, baixado do GitHub.

## Regras

- Não invente URL, data, página, aspas ou licença. Sem fonte aberta e lida, não entra.
- Separe fato, versão e hipótese na fala: "segundo a polícia", "a defesa alegou". Ninguém é chamado de culpado sem condenação.
- Não mostre corpo, violência explícita, método de suicídio nem rosto de menor. Trate a vítima pelo nome, com respeito.
- Só foto ou vídeo real. Sem desenho, sem imagem gerada de pessoa ou documento.
- Imagem aleatória é proibida: ou é do caso, com prova, ou é referência pontual com selo IMAGEM ILUSTRATIVA.
- Caso real leva no mínimo 40% das cenas com jornal, manchete ou documento e 20% com vídeo. Foto de banco genérico, no máximo 1. Use o máximo de manchetes e recortes grifados que a apuração permitir.
- Foto de pessoa real, só se o usuário anexar.
- Trecho de TV ou de outro canal só entra se o usuário anexar e assumir o risco. Etiqueta com o nome da emissora não é autorização.
- Menor apontado como autor não pode ser identificado (ECA, art. 143): recuse o caso ou conte sem nome, rosto, família e endereço.
- Não clone a voz de ninguém sem autorização da própria pessoa.
- Ao entregar, lembre de marcar "conteúdo gerado por IA" ao publicar.

## Ajustes comuns

| Pedido | Onde mexer |
|---|---|
| Nome do canal na abertura | `marca` em roteiro.json |
| Palavra dita errada | `fala_tts` na cena, escrita como se fala |
| Fala estranha numa cena | `tts_seed` em script/narration.json com outro número |
| Mais pausa no fim da cena | `pausa_s` |
| Cores, fontes e margens | `assets/remotion/src/theme.js` |

O Remotion é gratuito para pessoa física e empresa de até 3 funcionários; acima disso exige licença.
