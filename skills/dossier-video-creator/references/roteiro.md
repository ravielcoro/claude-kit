# Roteiro

Você escreve `roteiro.json`. Os campos abaixo são o formato interno, `script/narration.json`, gerado por `prepare_assets.py`.

## Estrutura obrigatória

1. **Gancho, até 8 s.** Um fato concreto e estranho do caso. Sem "olá", sem "você não vai acreditar".
2. **Contexto e linha do tempo.** Quem, onde, quando, em ordem. Uma informação por frase.
3. **Viradas.** Provas, documentos e versões que se chocam. Diga de quem é cada versão.
4. **Fechamento.** O que ficou em aberto, ou como a Justiça encerrou. Uma pergunta e a chamada para comentar. Aviso de apoio quando o tema pedir.

### Mapa para 150 s, medido no vídeo de referência

| Tempo | O que acontece |
|---|---|
| 0 a 6 s | Data e cena estranha: algo que não faz sentido ainda |
| 6 a 15 s | A cena parece normal, e a última frase derruba o chão |
| 15 a 19 s | Nome do caso na tela, com pouca ou nenhuma fala |
| 19 a 35 s | Quem são as pessoas, uma ficha de nome para cada |
| 35 a 60 s | O que foi encontrado e a primeira suspeita, que parece óbvia |
| 60 a 105 s | A investigação vira: horários, provas, uma frase marcante |
| 105 a 115 s | A conclusão oficial, com carimbo |
| 115 a 135 s | A outra versão: o que não fecha, sempre com dono |
| 135 a 150 s | "Oficialmente..." contra a dúvida, pergunta e chamada |

### Como escrever

- Uma informação por frase. Alterne frase média com frase de 2 a 4 palavras: "Ninguém acreditou."
- Mostre antes de explicar: hora, objeto, rua. Corte adjetivo de susto ("terrível", "macabro").
- Termine cada bloco com algo em aberto. A resposta vem no bloco seguinte, nunca no mesmo.
- Não prometa no gancho o que o caso não entrega.
- Proibido: "chocou o Brasil", "você não vai acreditar", "neste vídeo", "além disso", "um dos casos mais".
- Não copie frase da referência nem de matéria. Escreva do zero, a partir dos fatos.

Ritmo de 130 a 155 palavras por minuto: 120 s pedem de 260 a 310 palavras; 150 s, de 325 a 385. Cada cena dura de 5 a 9 s. Frases curtas, faladas, que uma pessoa diria em voz alta.

## Campos do arquivo

| Campo | Uso |
|---|---|
| `title`, `slug`, `brand` | título, nome curto, selo do topo |
| `target_duration_s` | duração alvo |
| `open_question` | o que ficou em aberto |
| `support_note` | aviso de apoio da última cena |

## Campos de cada cena

Obrigatórios: `id`, `start_s`, `end_s`, `voiceover_pt`, `on_screen_title`, `visual_query`, `overlay_style`, `source_refs`.

`start_s` e `end_s` começam como plano. Depois da narração, são trocados pelos tempos reais.

| Opcional | Uso |
|---|---|
| `claim_status` | `fact` (padrão), `disputed`, `hypothesis` ou `editorial` |
| `media_ids` | imagens do manifesto, ex.: `["m003"]` |
| `origin` | `caso` ou `referencia` |
| `move` | `aproximar`, `recuar`, `deslizar`, `fechar`, `parado` |
| `sfx` | `corte`, `impacto`, `papel`, `tecla`, `tensao` |
| `chapter` | capítulo com ponto vermelho no topo: "A INVESTIGAÇÃO" |
| `layout` | `band` (padrão), `full`, `blur`, `polaroid` ou `print` |
| `focus` | foco circular por mídia: `{"m003": {"x": 0.6, "y": 0.4}}` |
| `clip_start` | segundo inicial de cada clipe: `{"m003": 12.5}` |
| `position` | enquadramento da foto: `{"m003": "50% 20%"}` |
| `photo_caption` | texto da foto com fita |
| `count` | contador: `{"from": 1, "to": 10}` |
| `transition` | `fade`, `whip`, `flash` ou `cut`; sem ele, varia sozinho |
| `kicker` | linha pequena acima do título |
| `items` | linhas do estilo `list`, até 4 |
| `overlay_at` | segundo em que o carimbo bate |
| `cta` | texto do botão final |
| `tts_text`, `tts_seed`, `hold_s` | pronúncia, variação da voz, pausa extra |

`source_refs` aponta para ids de fatos ou de fontes em `research/sources.json`.

## overlay_style

| Valor | Quando |
|---|---|
| `hook` | primeira cena, título enorme de até 3 palavras |
| `title_card` | nome do caso, lugar, navio, prédio |
| `date` | ano ou data |
| `fact` | dado curto |
| `list` | sequência de datas, penas ou provas |
| `quote` | aspas; exige `quote_verified: true` |
| `stamp` | uma palavra carimbada: "ANULADO", "ENCERRADO" |
| `document` | documento, carta ou versão de uma das partes |
| `name_card` | ficha de pessoa: `kicker` é o papel, título é o nome; substitui a legenda |
| `counter` | número que sobe; pede `count` |
| `none` | só imagem e legenda |
| `cta` | última cena, obrigatório |

Carimbo afirma: não use "CULPADO" sem condenação definitiva.
