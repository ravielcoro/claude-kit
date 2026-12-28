# Canal @gibizeirahq: ficha do projeto

Leia este arquivo primeiro. Ele diz onde a produção parou e como continuar. Detalhes de estilo: `casos/deadpool-1/ESPECIFICACAO.md`.

## O projeto

Vídeos verticais (1080x1920) para TikTok contando quadrinhos da Marvel, da DC e de outras editoras, com narração zoeira na voz clonada do dono. Tudo grátis, rodando no próprio container. O dono usa só o celular e é ele quem posta: nunca pedir senha nem mexer na conta.

**Só quadrinhos.** Crime real, aplicativos, planilhas e estudo ficam em outras conversas.

## Onde paramos

| Item | Situação |
|---|---|
| Deadpool Mata o Universo Marvel, edição 1, parte 1 (2min09) | Postado. **É o modelo aprovado de todo vídeo** |
| Edição 1, parte 2, final (4min19) | Entregue ao dono para postar |
| Edição 2, os Vingadores | **Próximo.** Falta o dono mandar o arquivo da edição 2 |
| Edições 3 e 4 | Depois |

## Regras que não mudam

1. Voz do dono, legenda de gibi, marca no topo, fundo desfocado, quadro exato da cena narrada, sem emoji no vídeo.
2. Duas partes por edição, a segunda mais longa, cortando no maior suspense.
3. Começa com gancho engraçado. Todo vídeo diz "curte", "comenta" e "compartilha", com pergunta tirada da história.
4. O final vende o próximo capítulo e fecha com a página de "próximo" inteira na tela. "Qual HQ você quer ver?" só no último capítulo da saga.
5. Dizer sempre quem faz e quem fala. Apelido fixo: "Vigia Cabeçudo".
6. **Mostrar o roteiro ao dono e revisar tudo antes de gravar a voz.** Regravar é o que mais demora.
7. Entregar o vídeo junto com a legenda do post, as 5 hashtags, a sugestão de capa e o comentário para fixar.

## Segurança

- Este repositório é **público**. Páginas de gibi e a voz do dono nunca entram aqui; ficam em `assets/`, que o git ignora. A voz mora no repositório privado `voz-narrador`.
- Sem decapitação na capa nem nos 3 primeiros segundos. Crédito da HQ na legenda e "conteúdo gerado por IA" ligado no post.
- O arquivo é tradução de fã de obra da Marvel: há risco de remoção por direito autoral. Dizer isso ao dono, não esconder.
- Clonar só a voz do dono, ou de quem autorizar.

## A equipe (`agents/`)

Todos antes da gravação, nesta ordem:

1. `redator-convite`: a melhor parte para o "curte, comenta e compartilha", como piada da cena.
2. `redator-gancho`: pergunta do final, letreiro, legenda, hashtags e comentário para fixar.
3. `diretor-voz`: o tom de cada frase; veta o que ficar forçado.
4. `diretor-edicao`: quadros, cortes e som; volta depois da prévia.

Se os agentes não aparecerem na lista da sessão, leia o arquivo e siga as instruções dele com um agente comum.

## Passo a passo de um capítulo

Com `claude-kit` e `voz-narrador` lado a lado, dentro de `claude-kit` (`X=skills/dossier-video-creator/scripts`, `PY=~/.cache/dossier/venv-voz/bin/python`):

1. `bash $X/instalar-hq.sh` em segundo plano. Uma vez por container.
2. `$PY $X/preparar_hq.py deadpool-2 <arquivo.cbr>`: abre o gibi, amplia as páginas e copia voz e logo.
3. Ler **todas** as páginas em `assets/deadpool-2/original`, uma por uma, antes de escrever.
4. Copiar `casos/deadpool-1/roteiro.py` como modelo para `casos/deadpool-2/`, escrever o roteiro e passar pela equipe. Regras em `skills/dossier-video-creator/prompts/roteirista-hq.md`.
5. Mostrar o texto corrido ao dono e esperar o sim.
6. `python3 casos/deadpool-2/roteiro.py casos/deadpool-2`, copiar cada `parteN.json` para `assets/deadpool-2-pN/roteiro.json` e rodar `$PY $X/hq.py mapa --ok --case assets/deadpool-2-pN`.
7. Em segundo plano: `hq.py voz`, `montar`, `previa`. Olhar os quadros em `work/preview`.
8. `hq.py render`, `hq.py confere` e a versão leve para o celular: `ffmpeg -i out/final_9x16.mp4 -c:v libx264 -preset veryfast -crf 22 -maxrate 4M -bufsize 8M -c:a copy -movflags +faststart out/<nome>.mp4`.
9. Enviar o vídeo e atualizar a tabela "Onde paramos".

## O que já deu errado

- **Nunca gravar duas vozes ao mesmo tempo:** o modelo usa uns 8 GB de memória.
- Voz inventando "ponto", ou sílaba sobrando antes de um corte: já corrigido em `elenco.py`. Se voltar, ouvir o trecho e medir o volume.
- "Sue" sai "Sui": escrever "Su" em `fala_voz`.
- Vozes prontas e robóticas foram reprovadas. Sussurro, choro e risada de efeito também.
- Três partes curtas foram reprovadas: sem suspense.
- "Quem vai ser a primeira vítima?" foi reprovada: a pergunta não pode contradizer o que já aconteceu.
- O container apaga tudo quando fica parado. Salvar no git o que é texto e entregar o vídeo assim que ficar pronto.
