"""Roteiro dos 3 videos da edicao 1: roteiro.py <pasta> gera parte1.json, parte2.json e parte3.json. Tomada: (pagina, x, y, largura, altura, zoom_final, opcoes).
Retangulo em pixels da pagina de 1024x1550. A janela na tela segue a proporcao do retangulo."""
import json, sys
P = {1: []}
C = P[1]
def parte(n):
    global C
    C = P.setdefault(n, [])
def c(id, fala, tomadas, **k): C.append(dict(id=id, fala=fala, tomadas=tomadas, **k))
def t(pg, x, y, w, h, **k): return dict(pg=pg, r=[x, y, w, h], **k)

c("s01", "<grito> O Deadpool despirocou de vez! <deboche> Foram tratar a cabeça dele, e agora ele tá matando a Marvel inteira! <serio> E vai sobrar até pra você.",
  [t(8, 385, 0, 400, 420), t(13, 395, 640, 240, 340, na="foram"), t(20, 225, 20, 560, 995, na="e agora", entra="flash"), t(22, 610, 425, 300, 245, na="e vai", entra="flash")], clima="acao", sfx=["impacto"], texto="DESPIROCOU!", texto_em="despirocou")
c("s02", "<serio> Começa com o Deadpool invadindo a base do Quarteto Fantástico. Ele mata o Johnny, o Tocha Humana, e só sobra a irmã dele: a Sue, a Mulher Invisível. Ela tá ali, escondida. Mas o sangue do Johnny espirrou nela! <deboche> E sangue não fica invisível.",
  [t(8, 65, 1195, 300, 298), t(4, 60, 50, 960, 470, na="a base", mov="direita"), t(7, 65, 1005, 900, 480, na="ele mata"), t(6, 360, 830, 360, 320, na="a sue,"), t(8, 745, 470, 270, 380, na="mas o sangue"), t(8, 563, 860, 297, 305, na="e sangue")], clima="acao")
c("s03", "<anima> O Deadpool sai do fogo todo torrado, de espada quebrada, e ainda faz piada: [deadpool: Tenho que dizer: cabeça quente!] <deboche> Aí o Deadpool olha pra Sue, pintada de sangue, e solta pra ela: [deadpool: Vermelho definitivamente não é sua cor.] <deboche> O cara é um monstro. Mas com timing.",
  [t(8, 160, 8, 480, 412), t(8, 240, 8, 380, 340, na="tenho"), t(8, 745, 470, 270, 380, na="aí"), t(8, 130, 865, 420, 300, na="vermelho"), t(8, 65, 1195, 300, 298, na="o cara")], clima="acao")
c("s04", "<serio> Só que mexer com a Sue é burrice. Ela usa o poder dela, aperta a cabeça do Deadpool por dentro, e... <grito> pop!", pausa=.5, tomadas=[t(9, 380, 70, 280, 255), t(8, 535, 1235, 400, 310), t(9, 300, 338, 400, 205, entra="flash", na="pop!", som="pop")], clima="acao")
c("s05", "<deboche> Acabou! O Deadpool morreu. Fim do vídeo, curte aí e valeu.",
  [t(9, 530, 648, 440, 480)], clima="silencio", pausa=.6, texto="FIM", texto_em="fim")
c("s06", "<deboche> Mentira! O Deadpool se cura de tudo, até de ficar sem cabeça. <serio> Ele levanta por trás da Sue, bem quietinho, e... <grito> Tome espada! <deboche> Depois o Deadpool ainda dá lição de moral: [deadpool: Não corra com tesouras! Não cuspa contra o vento! E nunca, nunca vire as costas pra um inimigo morto!]",
  [t(20, 225, 20, 560, 995), t(9, 230, 1155, 480, 338, na="ele levanta"), t(10, 270, 70, 270, 235, na="tome", entra="flash", som="espada"), t(10, 330, 70, 540, 265, na="não corra"), t(10, 520, 115, 450, 220, na="não cuspa"), t(10, 370, 72, 200, 170, na="e nunca,")], clima="acao", pausa=.3)
c("s07", "<anima> Deadpool Mata o Universo Marvel, edição um! <deboche> O título já é o spoiler.",
  [t(1, 50, 70, 930, 960), t(1, 560, 610, 390, 690)], clima="acao", sfx=["impacto"])
c("s08", "<base> E quem conta essa história toda é esse aí: [vigia: Eu sou... o Vigia!] <deboche> O Vigia Cabeçudo! Um carecão cósmico que assiste a cada desgraça do universo e não ajuda ninguém. Basicamente, você no sofá. Aliás, já que tá aí no sofá: curte e comenta parte dois!",
  [t(3, 170, 5, 390, 300), t(3, 10, 10, 420, 710, na="o vigia cabeçudo"), t(3, 330, 730, 330, 270, na="cada"), t(3, 120, 1060, 330, 300, na="basicamente,"), t(3, 0, 1010, 560, 540, na="aliás,")], clima="deboche", texto="COMENTA: PARTE 2", texto_em="comenta")
c("s09", "<base> O Vigia volta um pouquinho e mostra como tava a base antes dessa briga. <serio> O Coisa, o grandão de pedra, já tinha virado entulho. O Senhor Fantástico, marido da Sue, tava morrendo no colo dela. E os filhos deles? O Senhor Fantástico mandou os dois pra Zona Negativa, uma outra dimensão, sem passagem de volta.",
  [t(4, 60, 480, 930, 480, mov="direita"), t(5, 560, 385, 300, 108, na="o coisa,"), t(5, 62, 515, 390, 270, na="já tinha"), t(4, 700, 995, 260, 260, na="o senhor fantástico"), t(5, 400, 540, 230, 260, na="e os filhos"), t(5, 660, 512, 330, 272, na="o senhor fantástico mandou"), t(5, 300, 1060, 420, 205, na="sem")], clima="drama")
c("s10", "<serio> Antes de morrer, o Senhor Fantástico avisa a Sue: roubaram um aparelho do laboratório dele. Guarda essa informação, que esse aparelho ainda vai fazer um estrago.",
  [t(4, 300, 1285, 480, 188), t(5, 170, 100, 370, 390, na="roubaram"), t(5, 250, 240, 330, 250, na="guarda")], clima="drama")

c("p1fim", "<base> Mas por que o Deadpool surtou desse jeito? Porque internaram ele num hospício, pra tratar a cabeça. <serio> Só que o médico era pior que os pacientes. E o que ele fez com a cabeça do Deadpool, você vê na próxima. <anima> Continua na parte dois!",
  [t(12, 690, 1290, 230, 240), t(11, 255, 350, 420, 260, na="porque internaram"), t(15, 393, 545, 244, 285, na="só que"), t(15, 100, 60, 850, 450, na="e o que"), t(15, 540, 170, 440, 330, na="você vê")], clima="acao", pausa=1.4, texto_fim="CONTINUA NA PARTE 2")

parte(2)
c("p2ini", "<anima> O Deadpool foi parar no hospício! <deboche> E o psiquiatra dele conseguiu a proeza de piorar o paciente. <base> Na parte um, o Deadpool matou o Quarteto Fantástico. Agora você vai ver como foi que ele surtou.",
  [t(12, 570, 105, 330, 275), t(15, 393, 545, 244, 285, na="e o psiquiatra"), t(10, 270, 70, 270, 235, na="na parte", entra="flash"), t(16, 390, 530, 290, 480, na="agora")], clima="acao", sfx=["impacto"], texto="PARTE 2", texto_em="hospício")
c("s11", "<serio> O Vigia Cabeçudo volta a fita, pra antes de toda essa matança. Noite, raio, portão de ferro. É o Asilo Ravenscroft, um hospício de supervilão. <deboche> Lugar ótimo pra levar a sogra!",
  [t(10, 550, 335, 250, 165), t(10, 90, 460, 400, 260, na="noite,"), t(19, 370, 55, 380, 230, na="lugar")], clima="deboche", texto="ALGUM TEMPO ANTES", texto_em="fita,")
c("s12", "<base> Os X-Men internam o Deadpool lá, amarrado numa maca, igual encomenda. Eles querem que ele se trate e pare de matar gente. O Wolverine até avisa: [wolverine: Tenho um mau pressentimento sobre isso, Charles.] <deboche> Mas o Professor Xavier, o chefe careca dos X-Men, acha que vai dar certo. Adivinha quem tinha razão.",
  [t(11, 255, 350, 420, 260), t(11, 370, 440, 200, 170, na="amarrado"), t(11, 340, 118, 330, 345, na="wolverine"), t(11, 60, 930, 180, 280, na="professor"), t(11, 500, 350, 175, 250, na="adivinha")], clima="deboche")
c("s13", "<base> Quem recebe o Deadpool é o doutor Brighton, o psiquiatra. <deboche> Óculos redondo, cavanhaque, sorriso de quem vende curso.",
  [t(12, 640, 450, 320, 355), t(15, 393, 545, 244, 285, na="sorriso")], clima="deboche", texto="VENDE CURSO", texto_em="curso.")
c("s14", "<base> Na terapia, o Deadpool reclama da comida do hospício: [deadpool: Aquilo não pode ser chamado de bolo de carne se você bebe ele com um canudo!] <base> E ainda desabafa com o doutor: [deadpool: Minha mãe nunca me amamentou no peito. De fato, nenhuma das mães da vizinhança me deu atenção.]",
  [t(12, 465, 850, 270, 300), t(12, 315, 105, 575, 275, na="aquilo"), t(13, 330, 120, 420, 395, na="e ainda"), t(13, 60, 672, 310, 312, na="minha"), t(13, 190, 690, 180, 200, na="de fato,")], clima="deboche")
c("s15", "<deboche> O doutor nem anota, e o Deadpool se ofende: [deadpool: Ei, não está escrevendo nada? Acredite em mim, essa coisa é ouro!] <serio> Só que aquele doutor não é doutor coisa nenhuma. É um vilão disfarçado: o Homem Psíquico, que controla a mente dos outros.",
  [t(13, 330, 1040, 340, 440), t(13, 392, 545, 245, 259, na="ei,"), t(14, 215, 385, 185, 200, na="só que"), t(14, 150, 15, 300, 250, na="homem")], clima="suspense")
c("s16", "<deboche> E o plano do Homem Psíquico é bom, vai. Os heróis internam os vilões ali, achando que é tratamento. <serio> Ele quebra a mente de cada um e monta um exército particular. <deboche> Se tu já teve um chefe assim, curte, comenta parte três e compartilha com a firma!",
  [t(15, 0, 1010, 1024, 380, mov="direita"), t(11, 255, 350, 420, 260, na="os heróis"), t(15, 656, 575, 318, 336, na="ele quebra"), t(15, 655, 1010, 369, 400, na="exército"), t(15, 240, 1170, 480, 380, na="se tu")], clima="suspense", texto="COMENTA: PARTE 3", texto_em="comenta")
c("s17", "<serio> O vilão liga uma máquina pra controlar a mente do Deadpool. Só que a cabeça do Deadpool, que já não era grande coisa, <grito> quebra de vez!",
  [t(14, 574, 862, 404, 365), t(14, 60, 1235, 740, 270, na="pra controlar", mov="direita"), t(15, 540, 170, 440, 330, na="a cabeça"), t(16, 390, 530, 290, 480, na="quebra", entra="flash")], clima="acao")
c("s18", "<base> Dentro da cabeça do Deadpool já moravam duas vozes. <serio> E agora aparece uma terceira. Vermelha. Calminha. [vermelha: Olá, Wade.] <base> Wade é o nome do Deadpool.",
  [t(16, 500, 115, 450, 390), t(16, 560, 150, 240, 230, na="e agora"), t(16, 575, 1040, 300, 270, na="olá,", mov="recuar")], clima="silencio", pausa=1.0)
c("s19", "<deboche> O Homem Psíquico acha que funcionou. E o Deadpool responde: [deadpool: Doutor, você pode querer uma segunda opinião!]",
  [t(16, 65, 1080, 290, 410), t(16, 575, 1040, 300, 270, na="deadpool")], clima="acao")
c("s19b", "<anima> O Deadpool voa no pescoço do falso doutor e ainda dá bronca: [deadpool: Você realmente devia ensinar sua equipe como prender uma camisa de força do jeito certo!]",
  [t(17, 65, 180, 385, 640, entra="flash", som="soco"), t(17, 480, 62, 480, 375, na="ainda"), t(17, 490, 130, 230, 230, na="uma camisa")], clima="acao")
c("p2fim", "<anima> E aí o Deadpool abre a cabeça do doutor no meio! <serio> E tem alguém lá dentro. Quem você acha que é? Comenta aí! A resposta tá na próxima. <anima> Continua na parte três!",
  [t(17, 470, 465, 495, 305, entra="flash"), t(17, 472, 795, 200, 211, na="e tem"), t(17, 480, 62, 480, 375, na="a resposta"), t(16, 390, 530, 290, 480, na="continua")], clima="acao", pausa=1.4, texto_fim="CONTINUA NA PARTE 3")

parte(3)
c("p3ini", "<anima> O Deadpool abriu a cabeça do próprio psiquiatra! <deboche> E ela tava ocupada. <base> Na parte dois, um falso doutor bagunçou a mente do Deadpool, e nasceu lá dentro uma voz vermelha. Agora é ela que vai dar as ordens.",
  [t(17, 65, 180, 385, 640), t(17, 472, 795, 200, 211, na="e ela tava", entra="flash"), t(14, 60, 1235, 740, 270, na="na parte", mov="direita"), t(16, 510, 120, 310, 385, na="e nasceu"), t(18, 50, 1217, 400, 273, na="agora")], clima="acao", sfx=["impacto"], texto="PARTE 3", texto_em="psiquiatra")
c("s20", "<base> O corpo do doutor era um robô! E lá dentro tem um homenzinho pilotando: o verdadeiro Homem Psíquico. <deboche> O grande vilão do hospício é do tamanho de um boneco de bolo!",
  [t(17, 470, 465, 495, 305), t(17, 310, 1090, 480, 330, na="lá dentro"), t(18, 10, 150, 340, 370, na="o grande")], clima="acao")
c("s21", "<anima> O tampinha berra pro Deadpool: [vilao: Obedeça seu mestre!] <deboche> E o Deadpool responde: [deadpool: Foi mal, doutor. Não posso fazer isso. Ainda preciso de você.] <deboche> Precisa mesmo: ele usa o vilão de carimbo, pra assinar a própria alta do hospício! Cinco carimbadas. Aprovado!",
  [t(17, 470, 1090, 400, 300), t(18, 560, 110, 405, 405, na="foi mal,"), t(18, 170, 540, 730, 228, na="precisa mesmo"), t(18, 62, 772, 905, 420, na="alta", entra="flash")], clima="acao", texto="ALTA APROVADA", texto_em="aprovado.", sfx=["carimbo"])
c("s22", "<serio> Só que o Deadpool não vai embora. A voz vermelha manda ele terminar o serviço. Os vilões presos imploram pra sair. E o Deadpool espalha gasolina pelo corredor.",
  [t(19, 330, 560, 390, 230), t(19, 140, 57, 340, 228, na="a voz"), t(19, 185, 308, 600, 230, na="os vilões"), t(19, 375, 830, 500, 410, na="o deadpool")], clima="tensao")
c("s23", "<grito> E o Deadpool manda o hospício pelos ares! <base> Aí o Deadpool percebe que as outras vozes da cabeça dele sumiram. E a voz vermelha explica: [vermelha: Não se preocupe com elas. Não precisa mais delas. E eu estava com fome.]",
  [t(20, 200, 20, 620, 1090, entra="flash", som="explosao"), t(20, 400, 60, 230, 260, na="aí o"), t(20, 330, 1170, 440, 310, na="e a voz"), t(20, 680, 940, 250, 220, na="não se"), t(20, 60, 1170, 715, 310, na="e eu estava")], clima="acao", pausa=.8, sfx=["impacto"])
c("s24", "<base> Entendeu? A voz vermelha comeu as outras! Agora é ela que manda no Deadpool. <deboche> Confere aí se na tua cabeça ainda é só você. E se tiver mais alguém, manda ele curtir também!",
  [t(20, 480, 1170, 280, 240), t(20, 540, 1200, 150, 130, na="agora é"), t(12, 690, 1290, 230, 240, na="confere"), t(14, 560, 265, 450, 480, na="e se tiver")], clima="silencio", pausa=.5)
c("s25", "<base> De volta ao presente. O Quarteto Fantástico já morreu, e o Vigia Cabeçudo só lamenta, parado, como sempre. <anima> Até que toma um choque! Quem atirou foi o Deadpool. <base> Lembra do aparelho roubado do laboratório, lá na parte um? Foi o Deadpool que levou. Era uma arma do Senhor Fantástico, o doutor Richard, contra o Vigia. O Deadpool explica: [deadpool: Deve ser um chute nas bolas intergalácticas descobrir que o doutor Richard estava construindo um tipo de taser cósmico pra te derrubar, hã?]",
  [t(21, 240, 40, 390, 385), t(21, 650, 90, 310, 327, na="e o vigia"), t(21, 530, 570, 430, 330, na="até que toma", entra="flash", som="choque"), t(21, 505, 1185, 190, 170, na="quem atirou"), t(5, 170, 100, 370, 390, na="lembra"), t(21, 505, 1185, 190, 170, na="era uma"), t(21, 285, 1185, 415, 250, na="deve"), t(21, 60, 915, 740, 240, na="construindo")], clima="tensao")
c("s26", "<serio> O Deadpool encosta na cara do Vigia e pergunta: [deadpool: Agora, só quero saber uma coisa. Com quem estava falando?] <serio> Pensa bem. O Vigia passou o vídeo inteiro contando essa história pra quem?",
  [t(22, 60, 80, 900, 320, mov="direita"), t(22, 470, 80, 490, 320, na="agora,"), t(22, 62, 425, 480, 245, na="pensa")], clima="suspense", pausa=.5)
c("s27", "<serio> Pra você.",
  [t(22, 610, 430, 300, 240)], clima="silencio", pausa=1.1, texto="VOCÊ", texto_em="você.")
c("s28", "<grito> O Deadpool desce a espada! <deboche> E o Vigia Cabeçudo perde logo a cabeça! <serio> Aí o Deadpool olha pra quem tá assistindo e avisa: [deadpool: Vão querer ver o que acontece a seguir. Vão querer ver esse mundo queimar!]",
  [t(22, 330, 695, 520, 185, entra="flash", som="espada"), t(22, 290, 930, 400, 330, na="aí o deadpool"), t(22, 45, 910, 480, 320, na="vão querer")], clima="acao", pausa=.4)
c("s29", "<anima> No próximo capítulo, o Deadpool vai atrás dos Vingadores! Capitão América, Hulk, a turma toda. E depois dessa, qual HQ você quer ver aqui? Comenta aí! Curte, compartilha, segue o canal, e não vira as costas. <serio> O Deadpool já sabe que você tá aí.",
  [t(23, 135, 170, 755, 1150), t(23, 580, 700, 190, 260, na="capitão"), t(23, 540, 310, 350, 480, na="hulk,"), t(23, 135, 170, 755, 1150, na="e depois"), t(20, 480, 1170, 280, 240, na="curte,"), t(1, 590, 625, 280, 500, na="o deadpool já")], clima="acao", pausa=1.6, texto="CAPÍTULO 2: VINGADORES", texto_em="vingadores.", texto_longo=True, texto_fim="CAPÍTULO 2")

# [personagem: texto] troca de voz, [personagem/tom: texto] tambem o tom, <tom> muda o tom do narrador. "fala" vai para a legenda, "fala_voz" para o elenco
import re
PRONUNCIA = {"Vigia": "Vigía"}  # so entra aqui o que a voz errar de verdade
for k, C in P.items():
    for x in C:
        x["fala_voz"] = x["fala"].replace("Sue", "Su") if x["id"] in ("s06", "s09") else x["fala"]  # nessas frases a voz lia "sui"
        x["fala"] = " ".join(re.sub(r"\[[\w/]+: ([^\]]+)\]", r"\1", re.sub(r"<\w+>", "", x["fala"])).split())
    json.dump(dict(titulo=f"Deadpool Mata o Universo Marvel, edição 1, parte {k}", tema="hq", pronuncia=PRONUNCIA, escala=4, trilha_lufs=-28, perfil="@gibizeirahq", selo=f"PARTE {k} DE 3", continua=k < 3, alvo_s=140, cenas=C), open(f"{sys.argv[1]}/parte{k}.json", "w"), ensure_ascii=False, indent=1)
    n = sum(len(x["fala"].split()) for x in C)
    print("parte", k, len(C), "cenas", sum(len(x["tomadas"]) for x in C), "tomadas", n, "palavras, ~%ds" % (n / 160 * 60))
