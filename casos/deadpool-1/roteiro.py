"""Roteiro do video. Gera roteiro.json. Tomada: (pagina, x, y, largura, altura, zoom_final, opcoes).
Retangulo em pixels da pagina de 1024x1550. A janela na tela segue a proporcao do retangulo."""
import json, sys
C = []
def c(id, fala, tomadas, **k): C.append(dict(id=id, fala=fala, tomadas=tomadas, **k))
def t(pg, x, y, w, h, **k): return dict(pg=pg, r=[x, y, w, h], **k)

c("s01", "O Deadpool despirocou de vez. Foram tratar a cabeça dele, e agora ele tá matando a Marvel inteira. E vai sobrar até pra você.",
  [t(8, 385, 0, 400, 420), t(13, 395, 640, 240, 340, na="foram"), t(20, 225, 20, 560, 995, na="e agora", entra="flash"), t(22, 610, 425, 300, 245, na="e vai", entra="flash")], clima="acao", sfx=["impacto"], texto="DESPIROCOU!", texto_em="despirocou")
c("s02", "Do Quarteto Fantástico, só sobrou a Sue, a Mulher Invisível. Mas o sangue espirrou nela. E sangue não fica invisível.",
  [t(7, 65, 1005, 900, 480), t(8, 745, 470, 270, 380), t(8, 563, 860, 297, 305)], clima="acao")
c("s03", "Ele sai do fogo todo torrado e manda: [deadpool: Tenho que dizer: cabeça quente!] Aí vê a Sue pintada de sangue e solta: [deadpool: Vermelho definitivamente não é sua cor.] É um monstro. Mas com timing.",
  [t(8, 160, 8, 480, 412), t(8, 745, 470, 270, 380, na="aí"), t(8, 130, 865, 420, 300, na="vermelho"), t(8, 65, 1195, 300, 298, na="é um")], clima="acao")
c("s04", "Só que mexer com a Sue é burrice. Ela mira na cabeça dele. E... pop.", pausa=.5, tomadas=[t(9, 380, 70, 280, 255), t(8, 535, 1235, 400, 310), t(9, 300, 338, 400, 205, entra="flash", na="pop.", som="pop")], clima="acao")
c("s05", "Pronto. Morreu. Fim do vídeo, curte aí e valeu.",
  [t(9, 300, 1155, 380, 338)], clima="silencio", pausa=.6, texto="FIM", texto_em="fim")
c("s06", "Mentira. O Deadpool se cura de tudo, até de ficar sem cabeça. Ele levanta por trás da moça e... tome espada! E ainda dá lição de moral: [deadpool: Não corra com tesouras! Não cuspa contra o vento! E nunca, nunca vire as costas pra um inimigo morto!]",
  [t(9, 530, 648, 440, 480), t(10, 270, 70, 270, 235, na="tome", entra="flash", som="espada"), t(10, 680, 118, 290, 218, na="não corra")], clima="acao", pausa=.3)
c("s07", "Deadpool Mata o Universo Marvel, edição um. O título já é o spoiler.",
  [t(1, 50, 70, 930, 960), t(1, 560, 610, 390, 690)], clima="acao", sfx=["impacto"])
c("s08", "Quem conta tudo é esse aí: [vigia: Eu sou... o Vigia!] O Vigia Cabeçudo. Um carecão cósmico que assiste a cada desgraça do universo e não ajuda ninguém. Basicamente, você no sofá.",
  [t(3, 170, 5, 390, 300), t(3, 10, 10, 420, 710, na="o vigia cabeçudo"), t(3, 330, 730, 330, 270, na="cada"), t(3, 0, 1010, 560, 540, na="basicamente,")], clima="deboche")
c("s09", "O cabeçudo mostra a base do Quarteto. O Coisa virou entulho. O Senhor Fantástico tá esticadão, morrendo no colo da Sue. E as crianças? Mandadas pra Zona Negativa, sem passagem de volta.",
  [t(4, 60, 480, 930, 480, mov="direita"), t(4, 700, 995, 260, 260, na="senhor"), t(5, 400, 540, 230, 260, na="crianças?"), t(5, 300, 1060, 420, 205, na="sem")], clima="drama")
c("s10", "Antes de morrer, o marido avisa: roubaram um negócio do laboratório. Guarda isso, que volta.",
  [t(5, 0, 1270, 720, 225), t(5, 700, 595, 260, 190), t(5, 250, 240, 330, 250, na="guarda")], clima="drama")
c("s11", "Mas por que o Deadpool surtou? O Vigia Cabeçudo volta a fita. Noite, raio, portão de ferro: Asilo Ravenscroft. Lugar ótimo pra levar a sogra.",
  [t(10, 550, 335, 250, 165), t(10, 90, 460, 400, 260, na="noite,"), t(19, 370, 55, 380, 230, na="lugar")], clima="deboche", texto="ALGUM TEMPO ANTES", texto_em="fita.")
c("s12", "Os X-Men largam ele lá, amarrado numa maca, igual encomenda. O Wolverine até avisa: [wolverine: Tenho um mau pressentimento sobre isso, Charles.] Mas o Professor Xavier, outro careca, acha que é tratamento. Adivinha quem tinha razão.",
  [t(11, 255, 350, 420, 260), t(11, 350, 118, 300, 550, na="wolverine"), t(11, 60, 930, 180, 280, na="professor"), t(11, 455, 1000, 230, 215, na="adivinha")], clima="deboche")
c("s13", "Esse é o doutor Brighton. Oclinho redondo, cavanhaque, sorriso de quem vende curso.",
  [t(12, 640, 450, 320, 355), t(15, 393, 545, 244, 285, na="sorriso")], clima="deboche", texto="VENDE CURSO", texto_em="curso.")
c("s14", "Na terapia, o Deadpool reclama da janta: [deadpool: Aquilo não pode ser chamado de bolo de carne se você bebe ele com um canudo!] E desabafa: [deadpool: Minha mãe nunca me amamentou no peito. De fato, nenhuma das mães da vizinhança me deu atenção.]",
  [t(12, 465, 850, 270, 300), t(12, 318, 190, 380, 200, na="aquilo"), t(13, 330, 120, 420, 395, na="desabafa"), t(13, 60, 672, 310, 312, na="minha")], clima="deboche")
c("s15", "O doutor nem anota, e ele se ofende: [deadpool: Ei, não está escrevendo nada? Acredite em mim, essa coisa é ouro!] Só que aquele não é o doutor. Quem manda ali é o Homem Psíquico, um vilão que controla mentes.",
  [t(13, 330, 1040, 340, 440), t(13, 392, 545, 245, 435, na="ei,"), t(14, 215, 385, 185, 200, na="só que"), t(14, 150, 15, 300, 250, na="homem")], clima="suspense")
c("s16", "E o plano dele é bom, vai. Os heróis internam os vilões, ele quebra a mente de cada um e ganha um exército.",
  [t(15, 0, 1010, 1024, 380, mov="direita"), t(15, 370, 930, 360, 290, na="ele quebra"), t(15, 240, 1170, 480, 380, na="exército.")], clima="suspense")
c("s17", "Aí ele liga a caixa de controle. E aquela cabeça, que já não era grande coisa, quebra.",
  [t(14, 60, 1235, 740, 270, mov="direita"), t(15, 540, 170, 440, 330, na="aquela"), t(16, 390, 530, 290, 480, na="quebra", entra="flash")], clima="acao")
c("s18", "No meio dos cacos, aparece uma voz nova. Vermelha. Calminha. [vermelha: Olá, Wade.]",
  [t(16, 510, 120, 310, 385), t(16, 575, 1040, 300, 270, na="olá,", mov="recuar")], clima="silencio", pausa=1.0)
c("s19", "O doutor acha que deu certo. E o paciente: [deadpool: Doutor, você pode querer uma segunda opinião!]",
  [t(16, 65, 1080, 290, 410), t(16, 575, 1040, 300, 270, na="paciente")], clima="acao")
c("s19b", "Ele voa no pescoço do sujeito e ainda dá bronca: [deadpool: Você realmente devia ensinar sua equipe como prender uma camisa de força do jeito certo!]",
  [t(17, 65, 180, 385, 640, entra="flash", som="soco"), t(17, 480, 62, 480, 375, na="ainda")], clima="acao")
c("s20", "E aí a cabeça do médico abre igual lata de sardinha. Lá dentro tem um homenzinho pilotando. O grande vilão da história é do tamanho de um boneco de bolo.",
  [t(17, 470, 465, 495, 305), t(17, 310, 1090, 480, 330, na="dentro"), t(18, 10, 150, 340, 370, na="grande")], clima="acao")
c("s21", "O tampinha berra: [vilao: Obedeça seu mestre!] E o Deadpool: [deadpool: Foi mal, doutor. Não posso fazer isso. Ainda preciso de você.] Precisa mesmo. De carimbo, na própria alta médica. Cinco vezes. Aprovado.",
  [t(17, 470, 1090, 400, 300), t(18, 640, 200, 325, 320, na="foi mal,"), t(18, 170, 540, 730, 228, na="precisa mesmo"), t(18, 62, 772, 905, 420, na="alta", entra="flash")], clima="acao", texto="ALTA APROVADA", texto_em="aprovado.", sfx=["carimbo"])
c("s22", "Aí a voz vermelha manda terminar o serviço. Os presos imploram. Ele espalha gasolina.",
  [t(19, 330, 560, 390, 230), t(19, 360, 312, 420, 224, na="presos"), t(19, 330, 890, 520, 560, na="ele")], clima="tensao")
c("s23", "E o Ravenscroft vai pelos ares. Só que as outras vozes sumiram. E a vermelha explica: [vermelha: Não se preocupe com elas. Não precisa mais delas. E eu estava com fome.]",
  [t(20, 200, 20, 620, 1090, entra="flash", som="explosao"), t(20, 680, 940, 250, 220, na="não se"), t(20, 60, 1170, 460, 310, na="e eu estava")], clima="acao", pausa=.8, sfx=["impacto"])
c("s24", "Ela comeu as outras. Confere aí se na tua cabeça ainda é só você.",
  [t(20, 480, 1170, 280, 240), t(12, 690, 1290, 230, 240, na="confere")], clima="silencio", pausa=.5)
c("s25", "De volta ao presente. O Vigia Cabeçudo lamenta, parado, como sempre. E toma um choque. Lembra do negócio roubado? O Deadpool explica: [deadpool: Deve ser um chute nas bolas intergalácticas descobrir que o doutor Richard estava construindo um tipo de taser cósmico pra te derrubar, hã?]",
  [t(21, 240, 40, 390, 385), t(21, 530, 570, 430, 330, na="e toma", entra="flash", som="choque"), t(21, 505, 1185, 190, 170, na="lembra"), t(21, 285, 1185, 330, 250, na="deve"), t(21, 60, 915, 740, 240, na="taser")], clima="tensao")
c("s26", "Aí ele encosta no cabeçudo e pergunta: [deadpool: Agora, só quero saber uma coisa. Com quem estava falando?] Pensa bem. Quem é que tá ouvindo o Vigia desde o começo?",
  [t(22, 60, 80, 900, 320, mov="direita"), t(22, 560, 230, 270, 170, na="agora,"), t(22, 62, 425, 480, 245, na="pensa")], clima="suspense", pausa=.5)
c("s27", "É. Você.",
  [t(22, 610, 430, 300, 240)], clima="silencio", pausa=1.1, texto="VOCÊ", texto_em="você.")
c("s28", "A espada desce. O cabeçudo perde logo a cabeça. E o recado é pra quem tá olhando: [deadpool: Vão querer ver o que acontece a seguir. Vão querer ver esse mundo queimar!]",
  [t(22, 330, 695, 520, 185, entra="flash", som="espada"), t(22, 290, 930, 400, 330, na="recado"), t(22, 45, 910, 480, 320, na="vão querer")], clima="acao", pausa=.4)
c("s29", "Próximo capítulo: Vingadores. Assassinados. Capitão, Hulk, a turma toda. Quem cai primeiro? Comenta, segue, e não vira as costas. Ele já sabe que você tá aí.",
  [t(23, 135, 170, 755, 1150), t(23, 540, 310, 350, 480, na="hulk,"), t(23, 580, 700, 190, 260, na="quem"), t(1, 590, 625, 280, 500, na="ele já")], clima="acao", pausa=1.6, texto="CAPÍTULO 2: VINGADORES", texto_em="vingadores.", texto_longo=True, texto_fim="CAPÍTULO 2")

# [personagem: texto] troca de voz. "fala" vai para a legenda, "fala_voz" para o elenco
import re
for x in C:
    x["fala_voz"] = x["fala"]
    x["fala"] = re.sub(r"\[\w+: ([^\]]+)\]", r"\1", x["fala"])
PRONUNCIA = {"Vigia": "Vigía"}  # so entra aqui o que a voz errar de verdade
json.dump(dict(titulo="Deadpool Mata o Universo Marvel, edição 1", tema="hq", pronuncia=PRONUNCIA, escala=4, alvo_s=270, cenas=C), open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
n = sum(len(x["fala"].split()) for x in C); print(len(C), "cenas", sum(len(x["tomadas"]) for x in C), "tomadas", n, "palavras, ~%ds" % (n / 145 * 60))
