# Vídeo: Deadpool Mata o Universo Marvel, edição 1

Ficha para começar em outra conversa. Quem abrir este arquivo já pode trabalhar por ele.

## O pedido

Vídeo vertical contando a história da edição 1, com narração por cima dos quadros da HQ. O dono tem as quatro edições; uma edição por vídeo. Este é só o primeiro.

**A HQ não está aqui.** Peça o arquivo `Deadpool_Mata_O_Universo_Marvel_01.cbr` se ele não vier anexado. É um RAR com 24 imagens de 1024x1550 (a última, `zconan.jpg`, é propaganda do site: não usar). Para abrir: `apt-get install -y libarchive-tools` e `bsdtar -xf arquivo.cbr -C pasta`. Não usar os prints de celular. Nunca pôr páginas da HQ no repositório.

## Padrão combinado

Do dono, vale para todo vídeo: 1080x1920 cheio, sem cópia reduzida; trilha de fundo; voz humana, não robótica (Faber, `DOSSIER_VOICE=faber`, venv em `~/.cache/dossier`); revisar tudo antes de renderizar; roteiro forte; edição profissional; só imagem real do assunto. Aqui, "imagem real" são os quadros da própria HQ: nada de desenho gerado ou foto genérica.

Proposta, a confirmar com ele em uma pergunta só: 3 a 4 minutos, tom debochado com piada e quebra da quarta parede, trilha de ação com humor, final puxando a edição 2.

## A história (número do arquivo, 001 a 023)

| Páginas | O que acontece |
|---|---|
| 001 | Capa: Capitão América, Homem-Aranha, Wolverine e Homem de Ferro em faixas; Deadpool com a espada |
| 002 | Créditos: Cullen Bunn (roteiro), Dalibor Talajić (arte), Lee Loughridge (cores), Kaare Andrews (capa) |
| 003 | O Vigia apresenta: toda coisa tem um fim, e este começa com um grito |
| 004-005 | Base do Quarteto Fantástico destruída. Reed morre nos braços de Sue. O Coisa virou pedra e poeira. As crianças foram mandadas para a Zona Negativa, e o portal quebrou |
| 006-007 | Sue fica invisível e acha Johnny morto no fogo |
| 008 | Deadpool aparece queimado, fazendo piada. O sangue denuncia Sue invisível |
| 009-010 | Sue explode a cabeça dele. Ele se cura e a mata pelas costas. "Nunca vire as costas para um inimigo morto" |
| 010 | O Vigia volta o relógio: Asilo Ravenscroft, do dr. Benjamin Brighton |
| 011 | Os X-Men entregam Deadpool para tratamento. Wolverine desconfia |
| 012-013 | Terapia. Deadpool debocha, com as vozes da cabeça em caixas amarelas e brancas |
| 014-015 | Brighton é o Homem Psíquico, que quer um exército de vilões. Liga a caixa de controle |
| 016 | A mente quebra. Surge uma voz nova, em caixa vermelha: "Olá, Wade" |
| 017-018 | Deadpool ataca o médico, acha o Homem Psíquico minúsculo e o esmaga, "carimbando" a própria alta |
| 019 | Termina o trabalho: põe fogo no asilo com os internos presos |
| 020 | Sai da explosão. As outras vozes sumiram. A vermelha: "Eu estava com fome" |
| 021 | De volta ao Vigia, com Sue morta no chão. Ele leva um choque de um aparelho roubado do laboratório de Reed |
| 022 | Deadpool pergunta com quem o Vigia fala: com o leitor. Corta a cabeça dele. "Vão querer ver esse mundo queimar!" |
| 023 | Chamada da edição 2: Vingadores assassinados |

**Gancho:** abrir na 008 (Deadpool no fogo) e na virada da 009-010, depois voltar para "como ele chegou aqui". **Virada:** a voz vermelha da 016. **Final:** na 022 ele ameaça quem está olhando, ou seja, o espectador. Reler as páginas antes de escrever: esta tabela é resumo.

## Como fazer

1. Recortar quadro por quadro e contar a história com texto próprio, no passado ou presente de quem comenta. Não ler os balões em sequência; citar no máximo umas 5 falas curtas, exatas.
2. Usar uns 30 a 40 quadros, só os fortes, com movimento de câmera dentro do quadro (aproximar no olho, no golpe). Nenhuma página inteira parada para leitura.
3. Motor: `skills/dossier-video-creator`, com `ficcao: true`. As cotas de jornal não valem para ficção. O visual é de dossiê: precisa de tema próprio de HQ (cor, sem máquina de escrever, sem filtro sépia/cinza, quadro ocupando a tela). Ajustar sem quebrar o tema de dossiê.
4. Agentes em `agents/`: `narrador-jornalista` (adaptar o tom), `diretor-edicao` antes e depois do render.
5. Violência: sangue é da HQ, mas não deixar decapitação na capa nem nos 3 primeiros segundos; a plataforma pode limitar o alcance.
6. Crédito na descrição: título, autores acima e Marvel. Marcar voz feita por IA.

## Direitos

Personagens e páginas são da Marvel, e o arquivo é tradução de fã. Resumo comentado com poucos quadros reduz o risco de remoção, mas não elimina. Dizer isso ao dono antes de postar; não publicar por ele. Tirar da imagem a marca do site de tradução é proibido se servir para esconder a origem: prefira quadros onde ela não aparece.

## Decidido pelo dono na produção (vale para os próximos capítulos)

- **Narrador zoeiro na pegada do Deadpool**: debocha da história, dos personagens e do espectador, quebra a quarta parede. Não é o Deadpool falando, é um narrador com esse humor. Apelido fixo: o Vigia é o "Vigia Cabeçudo".
- **Voz:** o dono reprovou a Faber (errava palavras: vermelho, cabeçudo, Deadpool). Usar o elenco (`scripts/elenco.py`, VoxCPM2): narrador poliglota, voz própria por personagem, toda fala conferida palavra por palavra.
- **Revisar tudo antes de gravar** (cobrança dele): seguir a ordem de `prompts/roteirista-hq.md`; a voz fica travada até `hq.py mapa --ok`.
- **A parte 1 deste caso é o modelo aprovado de todo vídeo do canal** (Marvel, DC e outras HQs): mesma voz, legenda, marca, fundo desfocado, ritmo, humor e revisão. Só mude se ele pedir.
- **Engajamento obrigatório em todo vídeo:** "curte, comenta e compartilha" falado, mais uma pergunta de opinião tirada da própria história, com "comenta aí".
- **Fim de cada capítulo:** gancho da saga, empolgado, dizendo quem o Deadpool vai enfrentar no próximo ("vai caçar os Vingadores e matar um por um"). "Qual HQ você quer ver?" só no último capítulo da saga.
- **A partir do capítulo 2:** o agente `redator-convite` escolhe a melhor parte do vídeo para o "curte, comenta e compartilha" (pedido dele).
- **Último quadro:** a página de "próximo" do próprio gibi, inteira e grande na tela (`inteira=True` na tomada), com a pergunta sobre o próximo capítulo por cima ("qual Vingador vai dar mais trabalho pro Deadpool?"). Conferir se a pergunta não contradiz o que já aconteceu: "primeira vítima" foi reprovada porque o Quarteto já tinha morrido. O agente `redator-gancho` escolhe essa frase e a legenda do post em todo vídeo (pedido dele).
- **Duração e partes:** a parte 1 saiu com 2 min. Ele achou curto e sem suspense dividir em 3, então o resto virou um vídeo só, o final, com uns 4 min. Nas próximas edições: **duas partes, a segunda mais longa**, cortando no momento de maior suspense.
- **A tela mostra exatamente a cena narrada**, com o personagem que está falando no quadro.
- **Marca do canal em todo vídeo:** foto do perfil (`logo.png`, no repositório `voz-narrador`, copiar para a pasta do caso) e `@gibizeirahq`, com "PARTE X DE Y", no topo à esquerda.
- **Voz padrão de todos os vídeos: a do próprio dono, clonada** (aprovada por ele). Ela fica no repositório privado `voz-narrador` dele; peça acesso se não estiver na sessão. Este repositório é público: **nunca commitar a voz dele aqui**. Prepare com `scripts/clonar.py` ou siga o README de lá.
- Tom por frase: `<base>`, `<deboche>`, `<anima>`, `<grito>`, `<serio>`. O agente `diretor-voz` decide e veta o que soar forçado; ele não quer sussurro, choro nem risada de efeito.
- Roteiro para quem nunca leu a HQ: dizer sempre quem faz, quem fala e com quem. Nada de "ele" solto.
- O narrador também lê alguns balões engraçados, com o balão na tela. Só falas escolhidas, nunca o gibi inteiro.
- Som em golpe, tiro e explosão (`som=` na tomada).
- Gancho engraçado no começo (modelo: "O Deadpool despirocou de vez") e gancho no fim puxando o capítulo seguinte.
- Quadro nítido no meio e a mesma imagem ampliada e desfocada no fundo. Sem emoji. A voz não lê título de parte; letreiro curto na tela pode, se ficar bom.
- Ao mostrar o roteiro para ele, texto corrido, sem títulos nem emojis.

## Como refazer

Roteiro e recortes em `roteiro.py <pasta>` (gera `parte1.json` e `parte2.json`). Copie cada um para `assets/<caso>-pN/roteiro.json`, ponha as páginas ampliadas 4x em `assets/<caso>/paginas/01.jpg...` (Real-ESRGAN `realesr-animevideov3`) e rode `skills/dossier-video-creator/scripts/hq.py voz|montar|previa|render --case assets/<caso>`. Para o elenco: ambiente `~/.cache/dossier/venv-vox` com `voxcpm`, `sherpa-onnx` e torch; modelo `openbmb/VoxCPM2` em `~/.cache/dossier/voxcpm2`; Whisper turbo (`csukuangfj/sherpa-onnx-whisper-turbo`, int8) em `~/.cache/dossier/whisper`. Onde o Xet é bloqueado: `HF_HUB_DISABLE_XET=1`.
