"""Roteiro do video. Gera roteiro.json. Tomada: (pagina, x, y, largura, altura, zoom_final, opcoes).
Retangulo em pixels da pagina de 1024x1550. A janela na tela segue a proporcao do retangulo."""
import json, sys
C = []
def c(id, fala, tomadas, **k): C.append(dict(id=id, fala=fala, tomadas=tomadas, **k))
def t(pg, x, y, w, h, **k): return dict(pg=pg, r=[x, y, w, h], **k)

c("s01", "<grito> O Deadpool despirocou de vez! <riso> Foram tratar a cabeça dele, e agora ele tá matando a Marvel inteira! <susp> E vai sobrar até pra você.",
  [t(8, 385, 0, 400, 420), t(13, 395, 640, 240, 340, na="foram"), t(20, 225, 20, 560, 995, na="e agora", entra="flash"), t(22, 610, 425, 300, 245, na="e vai", entra="flash")], clima="acao", sfx=["impacto"], texto="DESPIROCOU!", texto_em="despirocou")
c("s02", "<serio> Começa com o Deadpool invadindo a base do Quarteto Fantástico. Ele mata o Johnny, o Tocha Humana, e só sobra a irmã dele: a Sue, a Mulher Invisível. <susp> Ela tá ali, escondida. <susto> Mas o sangue do Johnny espirrou nela! <deboche> E sangue não fica invisível.",
  [t(7, 65, 1005, 900, 480), t(8, 745, 470, 270, 380), t(8, 563, 860, 297, 305)], clima="acao")
c("s03", "<anima> O Deadpool sai do fogo todo torrado, de espada quebrada, e ainda faz piada: [deadpool: Tenho que dizer: cabeça quente!] <deboche> Aí o Deadpool olha pra Sue, pintada de sangue, e solta pra ela: [deadpool: Vermelho definitivamente não é sua cor.] <riso> É um monstro. Mas com timing.",
  [t(8, 160, 8, 480, 412), t(8, 745, 470, 270, 380, na="aí"), t(8, 130, 865, 420, 300, na="vermelho"), t(8, 65, 1195, 300, 298, na="é um")], clima="acao")
c("s04", "<susp> Só que mexer com a Sue é burrice. Ela usa o poder dela, aperta a cabeça do Deadpool por dentro, e... <grito> pop!", pausa=.5, tomadas=[t(9, 380, 70, 280, 255), t(8, 535, 1235, 400, 310), t(9, 300, 338, 400, 205, entra="flash", na="pop!", som="pop")], clima="acao")
c("s05", "<deboche> Pronto. Morreu. Fim do vídeo, curte aí e valeu.",
  [t(9, 300, 1155, 380, 338)], clima="silencio", pausa=.6, texto="FIM", texto_em="fim")
c("s06", "<riso> Mentira! <anima> O Deadpool se cura de tudo, até de ficar sem cabeça. <susp> Ele levanta por trás da Sue, bem quietinho, e... <grito> Tome espada! <riso> E ainda dá lição de moral: [deadpool: Não corra com tesouras! Não cuspa contra o vento! E nunca, nunca vire as costas pra um inimigo morto!]",
  [t(9, 530, 648, 440, 480), t(10, 270, 70, 270, 235, na="tome", entra="flash", som="espada"), t(10, 680, 118, 290, 218, na="não corra")], clima="acao", pausa=.3)
c("s07", "<anima> Deadpool Mata o Universo Marvel, edição um! <deboche> O título já é o spoiler.",
  [t(1, 50, 70, 930, 960), t(1, 560, 610, 390, 690)], clima="acao", sfx=["impacto"])
c("s08", "<curioso> E quem conta essa história toda é esse aí: [vigia: Eu sou... o Vigia!] <riso> O Vigia Cabeçudo! <deboche> Um carecão cósmico que assiste a cada desgraça do universo e não ajuda ninguém. Basicamente, você no sofá.",
  [t(3, 170, 5, 390, 300), t(3, 10, 10, 420, 710, na="o vigia cabeçudo"), t(3, 330, 730, 330, 270, na="cada"), t(3, 0, 1010, 560, 540, na="basicamente,")], clima="deboche")
c("s09", "<serio> O Vigia volta um pouquinho e mostra como tava a base antes dessa briga. O Coisa, o grandão de pedra, já tinha virado entulho. O Senhor Fantástico, marido da Sue, tava morrendo no colo dela. <susto> E os filhos deles? <triste> O pai mandou pra Zona Negativa, uma outra dimensão, sem passagem de volta.",
  [t(4, 60, 480, 930, 480, mov="direita"), t(4, 700, 995, 260, 260, na="o senhor fantástico"), t(5, 400, 540, 230, 260, na="e os filhos"), t(5, 300, 1060, 420, 205, na="sem")], clima="drama")
c("s10", "<susp> Antes de morrer, o Senhor Fantástico avisa a Sue: roubaram um aparelho do laboratório dele. Guarda essa informação, que ela volta no final.",
  [t(5, 0, 1270, 720, 225), t(5, 700, 595, 260, 190), t(5, 250, 240, 330, 250, na="guarda")], clima="drama")
c("s11", "<curioso> Mas por que o Deadpool surtou? O Vigia Cabeçudo volta a fita, pra antes de toda essa matança. <susp> Noite, raio, portão de ferro. É o Asilo Ravenscroft, um hospício de supervilão. <riso> Lugar ótimo pra levar a sogra!",
  [t(10, 550, 335, 250, 165), t(10, 90, 460, 400, 260, na="noite,"), t(19, 370, 55, 380, 230, na="lugar")], clima="deboche", texto="ALGUM TEMPO ANTES", texto_em="fita.")
c("s12", "<deboche> Os X-Men internam o Deadpool lá, amarrado numa maca, igual encomenda. Eles querem que ele se trate e pare de matar gente. O Wolverine até avisa: [wolverine: Tenho um mau pressentimento sobre isso, Charles.] <deboche> Mas o Professor Xavier, o chefe careca dos X-Men, acha que vai dar certo. Adivinha quem tinha razão.",
  [t(11, 255, 350, 420, 260), t(11, 350, 118, 300, 550, na="wolverine"), t(11, 60, 930, 180, 280, na="professor"), t(11, 455, 1000, 230, 215, na="adivinha")], clima="deboche")
c("s13", "<curioso> Quem recebe o Deadpool é o doutor Brighton, o psiquiatra. Óculos redondo, cavanhaque, <riso> sorriso de quem vende curso.",
  [t(12, 640, 450, 320, 355), t(15, 393, 545, 244, 285, na="sorriso")], clima="deboche", texto="VENDE CURSO", texto_em="curso.")
c("s14", "<deboche> Na terapia, o Deadpool reclama da comida do hospício: [deadpool: Aquilo não pode ser chamado de bolo de carne se você bebe ele com um canudo!] <riso> E ainda desabafa com o doutor: [deadpool/choro: Minha mãe nunca me amamentou no peito. De fato, nenhuma das mães da vizinhança me deu atenção.]",
  [t(12, 465, 850, 270, 300), t(12, 318, 190, 380, 200, na="aquilo"), t(13, 330, 120, 420, 395, na="desabafa"), t(13, 60, 672, 310, 312, na="minha")], clima="deboche")
c("s15", "<deboche> O doutor nem anota, e o Deadpool se ofende: [deadpool: Ei, não está escrevendo nada? Acredite em mim, essa coisa é ouro!] <susp> Só que aquele doutor não é doutor coisa nenhuma. É um vilão disfarçado: o Homem Psíquico, que controla a mente dos outros.",
  [t(13, 330, 1040, 340, 440), t(13, 392, 545, 245, 435, na="ei,"), t(14, 215, 385, 185, 200, na="só que"), t(14, 150, 15, 300, 250, na="homem")], clima="suspense")
c("s16", "<deboche> E o plano do Homem Psíquico é bom, vai. Os heróis internam os vilões ali, achando que é tratamento. <serio> Ele quebra a mente de cada um e monta um exército particular.",
  [t(15, 0, 1010, 1024, 380, mov="direita"), t(15, 370, 930, 360, 290, na="ele quebra"), t(15, 240, 1170, 480, 380, na="exército.")], clima="suspense")
c("s17", "<susp> O vilão liga uma máquina pra controlar a mente do Deadpool. Só que a cabeça do Deadpool, que já não era grande coisa, <grito> quebra de vez!",
  [t(14, 60, 1235, 740, 270, mov="direita"), t(15, 540, 170, 440, 330, na="a cabeça"), t(16, 390, 530, 290, 480, na="quebra", entra="flash")], clima="acao")
c("s18", "<curioso> Dentro da cabeça do Deadpool já moravam duas vozes. <susp> E agora aparece uma terceira. Vermelha. Calminha. [vermelha: Olá, Wade.] <deboche> Wade é o nome do Deadpool.",
  [t(16, 510, 120, 310, 385), t(16, 575, 1040, 300, 270, na="olá,", mov="recuar")], clima="silencio", pausa=1.0)
c("s19", "<deboche> O Homem Psíquico acha que funcionou. E o Deadpool responde: [deadpool: Doutor, você pode querer uma segunda opinião!]",
  [t(16, 65, 1080, 290, 410), t(16, 575, 1040, 300, 270, na="deadpool")], clima="acao")
c("s19b", "<anima> O Deadpool voa no pescoço do falso doutor e ainda dá bronca: [deadpool: Você realmente devia ensinar sua equipe como prender uma camisa de força do jeito certo!]",
  [t(17, 65, 180, 385, 640, entra="flash", som="soco"), t(17, 480, 62, 480, 375, na="ainda")], clima="acao")
c("s20", "<susto> E aí a cabeça do falso doutor abre igual lata de sardinha! O corpo era um robô! <curioso> E lá dentro tem um homenzinho pilotando: o verdadeiro Homem Psíquico. <riso> O grande vilão do hospício é do tamanho de um boneco de bolo!",
  [t(17, 470, 465, 495, 305), t(17, 310, 1090, 480, 330, na="lá dentro"), t(18, 10, 150, 340, 370, na="grande vilão")], clima="acao")
c("s21", "<anima> O tampinha berra pro Deadpool: [vilao: Obedeça seu mestre!] <deboche> E o Deadpool responde: [deadpool: Foi mal, doutor. Não posso fazer isso. Ainda preciso de você.] <riso> Precisa mesmo: ele usa o vilão de carimbo, pra assinar a própria alta do hospício! Cinco carimbadas. Aprovado!",
  [t(17, 470, 1090, 400, 300), t(18, 640, 200, 325, 320, na="foi mal,"), t(18, 170, 540, 730, 228, na="precisa mesmo"), t(18, 62, 772, 905, 420, na="alta", entra="flash")], clima="acao", texto="ALTA APROVADA", texto_em="aprovado.", sfx=["carimbo"])
c("s22", "<susp> Só que o Deadpool não vai embora. A voz vermelha manda ele terminar o serviço. <susto> Os vilões presos imploram pra sair. <susp> E o Deadpool espalha gasolina pelo corredor.",
  [t(19, 330, 560, 390, 230), t(19, 360, 312, 420, 224, na="presos"), t(19, 330, 890, 520, 560, na="o deadpool")], clima="tensao")
c("s23", "<grito> E o hospício vai pelos ares! <curioso> Aí o Deadpool percebe que as outras vozes da cabeça dele sumiram. E a voz vermelha explica: [vermelha: Não se preocupe com elas. Não precisa mais delas. E eu estava com fome.]",
  [t(20, 200, 20, 620, 1090, entra="flash", som="explosao"), t(20, 680, 940, 250, 220, na="não se"), t(20, 60, 1170, 460, 310, na="e eu estava")], clima="acao", pausa=.8, sfx=["impacto"])
c("s24", "<susto> Entendeu? A voz vermelha comeu as outras! <susp> Agora é ela que manda no Deadpool. Confere aí se na tua cabeça ainda é só você.",
  [t(20, 480, 1170, 280, 240), t(12, 690, 1290, 230, 240, na="confere")], clima="silencio", pausa=.5)
c("s25", "<serio> De volta ao presente. O Quarteto já morreu, <deboche> e o Vigia Cabeçudo só lamenta, parado, como sempre. <susto> Até que toma um choque! Quem atirou foi o Deadpool. <curioso> Lembra do aparelho roubado do laboratório? Era uma arma contra o Vigia. O Deadpool explica: [deadpool: Deve ser um chute nas bolas intergalácticas descobrir que o doutor Richard estava construindo um tipo de taser cósmico pra te derrubar, hã?]",
  [t(21, 240, 40, 390, 385), t(21, 530, 570, 430, 330, na="até que toma", entra="flash", som="choque"), t(21, 505, 1185, 190, 170, na="lembra"), t(21, 285, 1185, 330, 250, na="deve"), t(21, 60, 915, 740, 240, na="taser")], clima="tensao")
c("s26", "<susp> O Deadpool encosta na cara do Vigia e pergunta: [deadpool: Agora, só quero saber uma coisa. Com quem estava falando?] <susp> Pensa bem. O Vigia passou o vídeo inteiro contando essa história pra quem?",
  [t(22, 60, 80, 900, 320, mov="direita"), t(22, 560, 230, 270, 170, na="agora,"), t(22, 62, 425, 480, 245, na="pensa")], clima="suspense", pausa=.5)
c("s27", "<susp> Pra você.",
  [t(22, 610, 430, 300, 240)], clima="silencio", pausa=1.1, texto="VOCÊ", texto_em="você.")
c("s28", "<grito> O Deadpool desce a espada! <riso> E o Vigia Cabeçudo perde logo a cabeça! <serio> Aí o Deadpool olha pra quem tá assistindo e avisa: [deadpool: Vão querer ver o que acontece a seguir. Vão querer ver esse mundo queimar!]",
  [t(22, 330, 695, 520, 185, entra="flash", som="espada"), t(22, 290, 930, 400, 330, na="aí o deadpool"), t(22, 45, 910, 480, 320, na="vão querer")], clima="acao", pausa=.4)
c("s29", "<anima> No próximo capítulo, o Deadpool vai atrás dos Vingadores! Capitão América, Hulk, a turma toda. <curioso> Quem cai primeiro? <deboche> Comenta, segue, e não vira as costas. <susp> Ele já sabe que você tá aí.",
  [t(23, 135, 170, 755, 1150), t(23, 540, 310, 350, 480, na="hulk,"), t(23, 580, 700, 190, 260, na="quem"), t(1, 590, 625, 280, 500, na="ele já")], clima="acao", pausa=1.6, texto="CAPÍTULO 2: VINGADORES", texto_em="vingadores.", texto_longo=True, texto_fim="CAPÍTULO 2")

# [personagem: texto] troca de voz, [personagem/tom: texto] tambem o tom, <tom> muda o tom do narrador. "fala" vai para a legenda, "fala_voz" para o elenco
import re
for x in C:
    x["fala_voz"] = x["fala"]
    x["fala"] = " ".join(re.sub(r"\[[\w/]+: ([^\]]+)\]", r"\1", re.sub(r"<\w+>", "", x["fala"])).split())
PRONUNCIA = {"Vigia": "Vigía"}  # so entra aqui o que a voz errar de verdade
json.dump(dict(titulo="Deadpool Mata o Universo Marvel, edição 1", tema="hq", pronuncia=PRONUNCIA, escala=4, alvo_s=320, cenas=C), open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
n = sum(len(x["fala"].split()) for x in C); print(len(C), "cenas", sum(len(x["tomadas"]) for x in C), "tomadas", n, "palavras, ~%ds" % (n / 145 * 60))
