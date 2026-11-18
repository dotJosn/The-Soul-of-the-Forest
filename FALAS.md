# Todas as Falas e Textos — The Soul of the Forest

Documento completo contendo todos os diálogos (`dialogue`), narrações (`narration`), pensamentos internos (`thought`), escolhas (`choice` / `navigation`), registros do terminal (`computer`) e chamadas (`phone`) presentes nos roteiros do jogo.

---

## Sumário

1. [Noite 1 — Introdução, Aprendizado e os Primeiros Sinais](#noite-1--introdução-aprendizado-e-os-primeiros-sinais)
2. [Noite 2 — A Escalada, o Fogo que Caminha e os Desaparecidos](#noite-2--a-escalada-o-fogo-que-caminha-e-os-desaparecidos)
3. [Noite 3 — O Clímax, a Serpente de Fogo e o Julgamento do Curupira](#noite-3--o-clímax-a-serpente-de-fogo-e-o-julgamento-do-curupira)
4. [Roteiro de Demonstração Técnica (`script_demo.json`)](#roteiro-de-demonstração-técnica-script_demojson)
5. [Textos do Terminal CRT e Agenda Telefônica](#textos-do-terminal-crt-e-agenda-telefônica)

---

## Noite 1 — Introdução, Aprendizado e os Primeiros Sinais
**Arquivo:** `data/script_noite1.json`

### `cena1` — Chegada na Guarita
* **[Narração]:** "Uma chuva forte cai lá fora. A lamparina ilumina fracamente a pequena sala da guarita."
* **Jefferson** *(sorrindo)*: "Tá um frio dos infernos lá fora, logo virão as tempestades, hahahah!"
* **Jefferson** *(sorrindo)*: "Ah, você deve ser o cara novo, muito prazer. Meu nome é Jefferson, trabalho aqui já tem uns 3 anos."
* **Eu**: "Muito prazer, ainda não tinha conhecido meus novos colegas."
* **Jefferson**: "Hahah! Bom, na verdade, não é muita gente, apenas eu, você e o Sebastião. Eu já falei para chamarem mais gente, mas aqueles merdas da prefeitura não nos ouvem... (Pigarreia). Desculpe, não vou jogar minhas reclamações em você logo no primeiro dia."
* **Eu**: "Tá tranquilo, já trabalhei em lugares assim, sei bem como é..."
* **Jefferson**: "Ah, ótimo! Então não vai ter muitas dificuldades por aqui. O turno da noite aqui é simples, mas não descuide. Você atende os chamados no rádio e telefone, registra qualquer ocorrência no computador e administra nossa verba operacional. Veja, toda decisão que você toma custa para o parque. Por sorte, temos umas reservas sobrando." *[O dinheiro restante passa a aparecer na HUD do protagonista.]*
* **Jefferson**: "Pelo telefone, você pode entrar em contato com os nossos fornecedores quando precisar de algum auxílio. Os números de cada um estão salvos no computador. Eu e Sebastião poderemos entrar em contato com você também, caso seja necessário. Alguma dúvida?"
* **[Escolhas do Jogador (`cena1_escolhas`)]:**
  1. `"Costumam acontecer muitos incidentes no parque?"` $\rightarrow$ vai para `cena1_opcao1`
  2. `"Há algo mais com que eu deva me preocupar?"` $\rightarrow$ vai para `cena1_opcao2`
  3. `"Sem mais dúvidas. Pode deixar tudo comigo!"` $\rightarrow$ vai para `cena1_opcao3`

#### `cena1_opcao1`
* **Jefferson** *(sério)*: "Hahah! Vou te contar uma coisa, mas fica só entre nós..."
* **Jefferson** *(sério)*: "Se você pesquisar os níveis de incidentes do parque, vai ver um número bem pequeno de casos. Mas não se engane... A verdade é que boa parte das coisas são acobertadas para não gastar os recursos do Parque e não afetar sua reputação."
* **Jefferson** *(sério)*: "Tem a história de um homem que foi encontrado carbonizado perto de uma caverna na área leste do Parque. Pobre homem... Mas quem ficou sabendo? Só eu, Sebastião e o Tomás, nosso líder do corpo de bombeiros. Ah, e claro, os malditos donos desse lugar..."
* **[Pensamento]**: *"Se ele odeia tanto assim esse lugar e os seus donos, por que não vai embora?"*
* *[Retorna para `cena1_escolhas`]*

#### `cena1_opcao2`
* **Jefferson** *(preocupado)*: "Ah, sim! Tem. Só mais uma coisa: do lado direito da cabana tem o nosso gerador de energia. É bom sempre dar uma olhada nele, ver se a tensão está boa. Já aconteceu de metade do Parque ficar sem luz por causa de falhas nele. Inclusive a sua sala vai ficar toda escura se não cuidar disso. Mas às vezes ele trava de repente, pode ser inevitável..."
* **Eu**: "E o que devo fazer caso ele pare?"
* **Jefferson**: "Há um pouco de combustível adicional ali no lado esquerdo. Pode usá-lo. Deve bastar para recuperar a energia."
* **Eu**: "Certo, obrigado."
* *[Retorna para `cena1_escolhas`]*

#### `cena1_opcao3`
* **Jefferson** *(sorrindo)*: "Gostei da disposição, novato! Dá uma olhada no terminal antes de eu descer pra ronda externa."

### `cena1_tutorial_pc` & `cena1_pos_tutorial`
* **Jefferson**: "Cheque o terminal do computador. Tem relatos de caminhão sem placa na estrada velha."
* **[Tarefa]:** *Consultar ocorrências no terminal CRT*
* **Jefferson** *(sério)*: "Viu só? Fique esperto. Vou fazer a ronda externa na portaria sul. O Sebastião deve ligar logo mais."
* **Eu**: "Até mais!"
* **[Narração]:** "A porta bate. Jefferson desce para a chuva. O silêncio na cabana é quebrado apenas pelo trotar contínuo das gotas na janela."

---

### `cena2_ligacao_sebastiao` — Ligação de Sebastião
* **[Chamada Recebida]:** **Sebastião** — *Guarda veterano do setor norte*

#### `cena2_atendeu_sebastiao` (Se atender)
* **Sebastião**: "Oi, Clayton..."
* **Eu**: "Ahn... Clayton?..."
* **Sebastião**: "Ah... Esqueci... Você é o cara novo. Meu nome é Sebastião."
* **Sebastião**: "Ótimo. Então podemos cortar as formalidades e apertos de mão. Viu, preciso da sua ajuda. Não ache que porque é seu primeiro dia vai ficar aí só esquentando a cadeira. Preciso que você abra a planilha no computador e me passe o número da Madeireira Vale Verde. Antigamente a gente tinha que decorar todos os números, não tinha isso de computador não. Eles colocam cada vez mais dessas tecnologias num parque! Que sentido faz isso? Enfim, me passe logo o número."
* **[Tarefa]:** *Checar a planilha e passar o número dos madeireiros*

#### `cena2_pos_planilha` (Após consultar a planilha)
* **[Pensamento]**: *"Achei na planilha: Madeireira Vale Verde S/A — (44) 99812-4011."*
* **Eu**: "Sebastião, anota aí: Madeireira Vale Verde, telefone (44) 99812-4011."
* **Sebastião**: "Anotado. Se precisar de mim, tem meu número. Mas, por favor, novato, não precise. Desligo."

#### `cena2_ignorou_sebastiao` (Se ignorar)
* **[Pensamento]**: *"Melhor não atender agora. Mas o telefone toca até o sinal cair... Sebastião vai ficar fulo da vida."*

---

### `cena3_blackout` — Queda de Energia e o Gerador
* **Eu**: "Ah, tava demorando... Mas peraí: o gerador devia ter assumido a carga sozinho."
* **[Pensamento]**: *"O gerador a diesel fica na sala direita. Se ele não pegou, ou tá sem combustível, ou quebrou de vez."*

#### `cena3_guarita_escura`
* **[Navegação]:**
  * `"Ir para a direita (gerador)"` $\rightarrow$ `cena3_direita`
  * `"Ir para a esquerda (armário de ferramentas)"` $\rightarrow$ `cena3_esquerda`

#### `cena3_primeira_vez_gerador` (Sala Direita)
* **[Narração]:** "Um trovão estoura bem em cima da guarita. O relâmpago clareia a janela alta por uma fração de segundo."
* **[Escolhas do Jogador]:**
  1. `"Olhar para a janela alta"` $\rightarrow$ `cena3_olhou_janela`
  2. `"Não desgrudar os olhos do gerador"` $\rightarrow$ `cena3_nao_olhou`

#### `cena3_olhou_janela`
* **[Narração]:** "Há um vulto escuro, humanoide e imóvel, encostado nas árvores do lado de fora."
* **[Pensamento]**: *"Tem alguém lá fora... parado... me encarando no escuro?!"*

#### `cena3_nao_olhou`
* **[Pensamento]**: *"Não é hora de caçar assombração. O gerador primeiro."*

#### `cena3_sebastiao_gerador`
* **Sebastião** *(carrancudo)*: "O que você tá fazendo plantado aí no escuro, novato?! O gerador tá bem na sua frente."

#### `cena3_contou_vulto` (Se olhou para a janela)
* **Eu**: "Sebastião! Ah, é só você..."
* **[Narração]:** "Você respira aliviado."
* **Eu**: "Tinha... tinha alguém na janela alta, parado, olhando pra cá!"
* **Sebastião**: "Não tem ninguém. É só o mato se mexendo com o vento. Guarda novato vê bicho em toda sombra."
* **Eu**: "Pode ser algum turista que ficou no parque até tarde."
* **Sebastião**: "Se for, ele virá nos procurar cedo ou tarde."

#### `cena3_instrucao_diesel`
* **Sebastião**: "Preocupa é com o tanque desse gerador, que tá raspando o fundo. Tem um galão de diesel no armário da sala esquerda."
* **Sebastião**: "Busca o galão, despeja no bocal e puxa o cabo de arranque. Eu tenho ronda pra fazer."
* **[Narração]:** "Sebastião some pelo corredor com a lanterna, resmungando."

#### `cena3_gerador_painel` & `cena3_gerador_menu`
* **[Narração]:** "O gerador é um bicho velho de partida manual, com o cabo de arranque pendurado na lateral. O ponteiro do tanque está encostado no vermelho."
* **[Escolhas no Gerador]:**
  1. `"Abastecer o gerador com o galão de diesel"` *(bloqueio: "Você não está com o galão")* $\rightarrow$ `cena3_abastecer`
  2. `"Puxar o cabo de arranque"` $\rightarrow$ `cena3_partida`
  3. `"Voltar para a sala central"` $\rightarrow$ `cena3_guarita_escura`

#### `cena3_abastecer`
* **[Narração]:** "Você encaixa o bico no bocal e despeja os vinte litros. O cheiro de diesel toma a sala e o ponteiro do tanque sobe até pouco acima da metade."
* **[Pensamento]**: *"Agora é puxar o arranque e torcer."*

#### `cena3_gerador_falha` (Tentativa sem diesel)
* **[Narração]:** "Você firma o pé e puxa o cabo. O motor tosse duas vezes, cospe uma fumaça branca e morre. Na terceira puxada nem isso."
* **[Pensamento]**: *"Tanque no fundo. Sem diesel esse motor não pega nem rezando."*

#### `cena3_gerador_liga` (Tentativa com diesel)
* **[Narração]:** "Dessa vez o motor pega, engasga e firma num ronco grave que faz o assoalho vibrar. As lâmpadas acendem uma a uma, trêmulas."

#### `cena3_esquerda` & `cena3_armario_menu` (Sala Esquerda)
* **[Narração]:** "A luz da lua prateia o armário de ferramentas aberto. Entre panos e chaves está o galão de diesel reserva; numa caixinha ao lado, os fusíveis."
* **[Escolhas no Armário]:**
  1. `"Pegar o galão de diesel reserva"` *(bloqueio: "O armário não tem outro galão")* $\rightarrow$ `cena3_pegou_galao`
  2. `"Pegar um fusível reserva"` *(bloqueio: "Já está no seu bolso")* $\rightarrow$ `cena3_pegou_fusivel`
  3. `"Voltar para a sala central"` $\rightarrow$ `cena3_guarita_escura`

#### `cena3_pegou_galao`
* **[Narração]:** "Você levanta o galão de vinte litros pela alça. Pesa como chumbo e balança feito pêndulo a cada passo."
* **[Pensamento]**: *"Agora é levar isso até o gerador, na sala direita."*

#### `cena3_pegou_fusivel`
* **[Narração]:** "Você guarda um fusível de vidro no bolso do colete."
* **[Pensamento]**: *"Nunca se sabe quando um desses salva a noite."*

#### `cena3_luz_volta`
* **Eu**: "A luz voltou... mas o clima aqui dentro ficou pesado."

---

### `cena4_eduardo` — O Invasor na Varanda
* **Eduardo** *(debochado)*: "E aí, chefia... chuva braba lá fora, hein? Só entrei pra me proteger debaixo da varanda."
* **[Pensamento]**: *"Ele cheira fortemente a maconha. É novo demais para estar sozinho aqui a essa hora."*
* **Eu**: "Você sabe que é proibido fumar e transitar nas dependências do parque depois das 22h."
* **[Escolhas do Jogador]:**
  1. `"Acionar a Polícia Ambiental e formalizar infração (-R$ 50)"` $\rightarrow$ `eduardo_policia`
  2. `"Confiscar o material, dar uma advertência e mandar para casa"` $\rightarrow$ `eduardo_liberado`

#### `eduardo_policia`
* **Eduardo** *(nervoso)*: "Pô, vai sujar meu nome com a viatura por causa de um baseado?! Vocês guardas são tudo cão de guarda de árvore!"
* **[Narração]:** "A viatura da patrulha confirma o chamado pelo rádio. A taxa de deslocamento custou R$ 50 do orçamento operacional."
* **[Pensamento]**: *"Fiz o que o regulamento manda. Mas o Jefferson vai chiar se souber que gastei verba com isso."*

#### `eduardo_liberado`
* **Eduardo** *(nervoso)*: "Tá... tá bom, tô indo embora pela trilha da ponte. Valeu por não embaçar, tio. Fico te devendo uma."
* **[Pensamento]**: *"Menos burocracia e menos custo para o parque. Espero que ele volte seguro pra casa com esse temporal."*

---

### `cena5_ricardo` — Cobrança de Manutenção
* **[Chamada Recebida]:** **Ricardo** — *Cobrança de taxa de manutenção*

#### `ricardo_conversa` (Se atender)
* **Ricardo**: "Alô, guarda da noite. Aqui é o Ricardo, da manutenção da rede externa."
* **Ricardo**: "Tem uma taxa emergencial de conservação pendente de R$ 100 pros geradores deste mês. Se você aprovar o empenho agora, garanto suporte técnico se o temporal arrebentar a fiação."
* **[Escolhas do Jogador]:**
  1. `"Aprovar e pagar a taxa emergencial (-R$ 100)"` $\rightarrow$ `ricardo_pagou`
  2. `"Recusar o pagamento e manter a verba reservada"` $\rightarrow$ `ricardo_recusou`

#### `ricardo_pagou`
* **Ricardo**: "Negócio fechado, novato. A equipe tá de prontidão. Qualquer estouro na rede, a gente segura as pontas."
* **[Pensamento]**: *"R$ 100 a menos nos cofres do parque, mas pelo menos temos retaguarda técnica."*

#### `ricardo_recusou`
* **Ricardo**: "Tudo bem, você quem sabe. Mas se a linha cair de vez no clímax do temporal, não venha dizer que não avisei."
* **[Pensamento]**: *"Economizei R$ 100, mas sinto que fiz um inimigo desnecessário."*

### `fim_noite1`
* **[Narração]:** "Os primeiros raios da manhã despontam tímidos por trás da serra úmida."
* **[Narração]:** "O primeiro turno noturno foi concluído com sucesso. Progresso salvo automaticamente."

---

## Noite 2 — A Escalada, o Fogo que Caminha e os Desaparecidos
**Arquivo:** `data/script_noite2.json`

### `cena1` — Ligação Urgente de Jefferson
* **[Narração]:** "Noite 2. O vento sopra em rajadas violentas que fazem o madeiramento da guarita ranger."
* **[Chamada Recebida]:** **Jefferson** — *Ligação urgente da portaria sul*

#### `cena1_fala_jefferson` (Se atender)
* **Jefferson**: "Novato, você tá me ouvindo?! A linha tá com chiado terrível..."
* **Eu**: "Tô na escuta, Jefferson. O que aconteceu?"
* **Jefferson**: "O Sebastião sumiu. Ele foi averiguar a divisa dos madeireiros no final da tarde e não voltou até agora. O rádio dele não responde."

#### `jefferson_caminhao` (Se acionou a polícia para Eduardo na Noite 1)
* **Jefferson**: "E tem mais: a viatura que veio buscar aquele moleque ontem flagrou um caminhão sem placa carregado de peroba-rosa na estrada velha. Apreenderam tudo."
* **Jefferson**: "O caminhão é da Vale Verde. E o Sebastião saiu correndo pra divisa logo que soube..."
* **[Pensamento]**: *"Vale Verde... a madeireira do número que o Sebastião me pediu ontem."*

#### `cena1_jefferson_terminal`
* **Jefferson**: "O clima na mata tá estranho, pesado... Dá uma olhada no terminal do computador. Deve ter entrado chamado de emergência."
* **[Tarefa]:** *Consultar alertas de incêndio no computador*

#### `cena1_ignorou_jefferson` (Se ignorar a ligação)
* **[Pensamento]**: *"A portaria sul só liga a essa hora pra despejar serviço. Deixa tocar."*
* **[Narração]:** "O telefone insiste por um minuto inteiro e emudece. Pouco depois o terminal apita sozinho: mensagem interna da portaria sul, batida às pressas."
* **[Narração]:** "Sebastião foi averiguar a divisa dos madeireiros no final da tarde e não voltou. O rádio dele não responde. Jefferson manda você conferir os chamados de emergência no computador."

#### `ignorou_jefferson_caminhao` (Se ignorou Jefferson mas acionou a polícia na Noite 1)
* **[Narração]:** "Emendado na mensagem vem o boletim da noite anterior: a viatura que veio buscar o moleque flagrou um caminhão sem placa carregado de peroba-rosa na estrada velha e apreendeu a carga."
* **[Pensamento]**: *"O caminhão é da Vale Verde... a madeireira do número que o Sebastião me pediu ontem. E ele sumiu justo na divisa deles."*

#### `ignorou_jefferson_terminal`
* **[Pensamento]**: *"Devia ter atendido. Agora é o terminal que vai ter que me contar o resto."*
* **[Tarefa]:** *Consultar alertas de incêndio no computador*

---

### `cena2_incendio` — Alerta de Incêndio e Bombeiros
* **[Pensamento]**: *"O monitor aponta foco de incêndio na mata leste, perto do lago! Preciso ligar imediatamente pro Tomás dos Bombeiros."*
* **[Agenda de Contatos]:**
  1. `Tomás (Bombeiros) — (44) 99723-1930 (Combate a Incêndios)` $\rightarrow$ `cena2_fala_tomas`
  2. `Ricardo (Técnico) — (44) 99104-5520 (Manutenção)` $\rightarrow$ `cena2_fala_ricardo`

#### `ricardo_ajuda` (Se ligar para Ricardo tendo pago a taxa na Noite 1)
* **Ricardo**: "Fogo na mata? Isso não é comigo, novato... mas você honrou a taxa ontem. Segura a linha que eu te conecto direto com o Corpo de Bombeiros."

#### `ricardo_desdenha` (Se ligar para Ricardo sem ter pago a taxa)
* **Ricardo**: "Ah, agora lembrou de mim, é? Incêndio é com os bombeiros. Liga pro Tomás e me deixa dormir."
* **[Pensamento]**: *"Perdi minutos preciosos. Preciso ligar pro Tomás agora."*

#### `cena2_fala_tomas`
* **Tomás**: "...Olha, seu idiota, você já torrou minha paciência! Se ligar de novo, eu vou..."
* **Eu**: "Pera, o quê?..."
* **Tomás**: "Hm? Não é um trote?"
* **Eu**: "Não, na verdade tô com uma emergência aqui..."
* **Tomás**: "Agora eu me queimei de vez, hahahah! Qual a situação?"
* **Eu**: "Fogo se alastrando na região norte do parque. Precisamos contê-lo."
* **Tomás**: "O estranho é que não tem fumaça cinza de queimada comum... Nossos sensores tão marcando labaredas se deslocando rápido demais contra o vento."
* **Eu**: "Fogo se movendo contra o vento?!"
* **Tomás**: "Exatamente. Tranque as portas da guarita, guarda. Esse plantão vai ser longo."
* **Tomás**: "Beleza, meus homens já estão indo até lá. Não reconheço sua voz, você é novo, né? Eu sou Tomás, líder do corpo de bombeiros. Posso ajudar em algo mais?"
* **[Escolhas do Jogador (`cena2_escolhas_tomas`)]:**
  1. `"Incêndios são comuns por aqui? Jefferson comentou do caso de um homem carbonizado encontrado no parque..."` $\rightarrow$ vai para `cena2_opcao1`
  2. `"Muitas pessoas se perdem aqui?"` $\rightarrow$ vai para `cena2_opcao2`
  3. `"Era apenas isso. Obrigado pelo apoio!"` $\rightarrow$ vai para `cena2_opcao3`

#### `cena2_opcao1`
* **Tomás**: "Só de comentar nesse caso a minha temperatura sobe... E de um jeito ruim. Na verdade, acabamos tendo um aumento nesses últimos tempos. Não parece ser o Sol que causa tudo isso. Nossa teoria é que tem algo a ver com o lixo que as pessoas jogam."
* **Eu**: "O lixo?..."
* **Tomás**: "Sim, tipo bitucas acesas, plásticos e coisas assim. Coisas inflamáveis."
* **Eu**: "E no caso daquele homem?"
* **Tomás**: "Ah... Aquilo ainda é um mistério. Até hoje não sabemos o que aconteceu. Suicídio... Alguma briga entre turistas... Talvez até um psicopata pirotécnico. Levantamos muitas hipóteses, mas nada definitivo. Mas ele estava lá, totalmente queimado, como se um raio tivesse caído na cabeça dele. Isso vai ficar queimado nas minhas retinas pra sempre..."
* *[Retorna para `cena2_escolhas_tomas`]*

#### `cena2_opcao2`
* **Tomás**: "Na verdade, não é muito frequente. Às vezes um ou outro se perde nas trilhas, é verdade. Mas acho que nada supera o número de mortes... Acho que já te contaram, mas... muita coisa é acobertada do que acontece aqui. Sumiços, mortes... Faz sentido, né? Se não fosse isso, o Parque iria falir."
* **Eu**: "P-Por que não vazam nada?..."
* **Tomás**: "Ah... O último que fez isso acabou só não acordando um dia qualquer. Depois que você se envolve, rapaz... É difícil de sair. Mas não te culpo; nem culpo ninguém. A gente não tinha como saber quando assinou o contrato. Que queimem no inferno esses malditos..."
* **Eu**: "Por que continuam trabalhando aqui mesmo assim?..."
* **Tomás**: "Além das contas que torram com a gente? Eu, Sebastião e Jefferson fizemos um acordo de melhorar o Parque. Seria difícil sair daqui sabendo do que acontece, não acha? Ainda estamos no processo, mas sei que vamos tornar isso um lugar seguro. Só temos que achar o que está causando isso..."
* **Eu**: "Vocês são loucos..."
* **Tomás**: "Hahahah! Pode ser, novato. Mas isso é algo ruim?"
* *[Retorna para `cena2_escolhas_tomas`]*

#### `cena2_opcao3`
* **Tomás**: "Pode chamar se estiver precisando de algo mais. Desligo."

---

### `cena3_carolina` — Carolina Pede Abrigo
* **[Narração]:** "Você ouve batidas na porta. Você pensa poder ser Sebastião, finalmente."
* **Carolina** *(assustada)*: "E-Eu... por favor... me deixa entrar! Não me manda embora!"
* **[Pensamento]**: *"É a voz de uma mulher..."*
* **Eu**: "Pode entrar."
* **[Pensamento]**: *"Ela está encharcada da cabeça aos pés, tremendo de pânico e frio."*
* **Eu**: "Calma, você está segura aqui dentro. O que aconteceu na trilha?"
* **Carolina** *(assustada)*: "Eu tava voltando da represa... e vi... vi labaredas entre os pinheiros..."
* **Carolina** *(assustada)*: "Mas não era um incêndio parado! O fogo... o fogo tava CAMINHANDO! Tinha corpo, serpenteava no chão como uma cobra gigante e brilhava um vermelho vivo!"
* **[Escolhas do Jogador]:**
  1. `"Acolher Carolina, oferecer uma toalha e café quente"` $\rightarrow$ `carolina_acolhida`
  2. `"Pedir que ela aguarde na varanda coberta externa"` $\rightarrow$ `carolina_afastada`

#### `carolina_acolhida`
* **Carolina** *(aliviada)*: "O-Obrigada... de verdade. Ainda não entendo que foi aquela coisa..."
* **Eu**: "Não se preocupe, está segura aqui."
* **Carolina**: "Com todo respeito, senhor guarda... Acho que ninguém aqui está seguro..."
* **[Narração]:** "Carolina olha pela janela e fica absorvida em seus pensamentos. Nada que você diga para remover o seu temor."

#### `carolina_afastada`
* **Carolina** *(tímida)*: "T-Tudo bem... eu entendo que são ordens. Vou ficar sentada na varanda perto da porta."
* **[Pensamento]**: *"Fui prudente, mas ela ficou claramente desamparada sob a chuva."*

---

### `cena4_antonio` — Carro Atolado no Lamaçal
* **[Chamada Recebida]:** **Antônio** — *Carro atolado na trilha inundada*

#### `antonio_chamada` (Se atender)
* **Antônio**: "Guarda?! Alguém me atende, pelo amor de Deus! Aqui é o Antônio!"
* **Antônio**: "Meu carro atolou no lamaçal perto da ponte velha do lago. O córrego transbordou e a água já tá batendo na porta do passageiro!"
* **Antônio**: "A central de guincho de Campo Mourão cobra R$ 150 pra mandar o reboque com tração 4x4 até aqui. Libera essa verba pra mim, por favor!"
* **[Escolhas do Jogador]:**
  1. `"Autorizar o resgate do Antônio com a verba do parque (-R$ 150)"` $\rightarrow$ `antonio_salvo`
  2. `"Recusar: o orçamento do parque não cobre resgate veicular"` $\rightarrow$ `antonio_recusado`

#### `antonio_salvo`
* **Antônio**: "Deus te abençoe, guarda! O guincho já confirmou que tá a caminho. Você salvou minha vida essa noite!"
* **[Pensamento]**: *"R$ 150 a menos. O orçamento está ficando apertado, mas uma vida foi preservada."*

#### `antonio_recusado`
* **Antônio**: "Você tá me deixando pra morrer afogado na lama por causa de dinheiro público?! Eu não vou esquecer isso!"
* **[Pensamento]**: *"A linha caiu com um estalo estático. A decisão pesou no peito."*

---

### `cena5_vera` — O Desaparecimento de Tiago
* **[Chamada Recebida]:** **Vera** — *Criança desaparecida na mata*

#### `vera_chamada` (Se atender)
* **Vera**: "Moço da guarita... meu filho sumiu! Ele é uma criança! Tem só 8 anos!"
* **Vera**: "Ele saiu atrás do cachorro perto da cerca do parque e não voltou. Ele tem pavor do escuro e do trovão!"
* **Vera**: "Os voluntários da brigada cobram R$ 80 de combustível e lanternas pra bater a mata agora à noite. Eu não tenho esse dinheiro comigo agora, ajuda meu menino!"

#### `vera_eduardo_ajuda` (Se liberou Eduardo com advertência na Noite 1)
* **Vera**: "Espera... tem um menino do bairro aqui comigo, o Eduardo. Disse que você livrou a cara dele ontem e que conhece cada trilha dessa mata."
* **Vera**: "Com ele guiando, os voluntários topam fazer por R$ 40. Por favor, moço!"
* **[Pensamento]**: *"O moleque de ontem... Parece que ele estava falando sério sobre ficar me devendo uma."*
* **[Escolhas do Jogador]:**
  1. `"Financiar as buscas guiadas pelo Eduardo e resgatar Tiago (-R$ 40)"` $\rightarrow$ `tiago_resgatado`
  2. `"Pedir que a mãe aguarde a luz do dia para iniciar buscas"` $\rightarrow$ `tiago_abandonado`

#### `vera_escolha` (Se chamou a polícia para Eduardo na Noite 1)
* **[Escolhas do Jogador]:**
  1. `"Financiar a equipe de buscas e resgatar o menino Tiago (-R$ 80)"` $\rightarrow$ `tiago_resgatado`
  2. `"Pedir que a mãe aguarde a luz do dia para iniciar buscas"` $\rightarrow$ `tiago_abandonado`

#### `tiago_resgatado`
* **[Narração]:** "A equipe de buscas entra na mata fechada sob chuva impiedosa."

#### `tiago_abandonado`
* **Vera**: "Esperar o dia clarear?! Ele vai morrer de frio ou devorado por alguma fera... Meu Deus do céu..."
* **[Pensamento]**: *"O choro desesperado da mãe ecoa no fone mudo. A culpa é um fardo gélido."*

---

### `fim_noite2` — Encerramento da Noite 2

#### `carolina_sumiu` (Se deixou Carolina na varanda externa)
* **[Narração]:** "Você abre a porta para chamar Carolina para dentro. A varanda está vazia."
* **[Narração]:** "Só restam pegadas molhadas que descem os degraus e terminam no meio do gramado, como se ela tivesse sido erguida do chão."
* **[Pensamento]**: *"Eu deixei ela lá fora sozinha..."*

#### `fim_noite2_salvar`
* **[Narração]:** "O trovão estremece as paredes de madeira da cabana. A mata está agitada como nunca antes."
* **[Narração]:** "A Noite 2 terminou. O julgamento final se aproxima na Noite 3. Progresso salvo."

---

## Noite 3 — O Clímax, a Serpente de Fogo e o Julgamento do Curupira
**Arquivo:** `data/script_noite3.json`

### `cena1` — Alerta Crítico pelo Rádio
* **[Narração]:** "Noite 3. A tempestade mais violenta do ano desaba sobre Campo Mourão. Relâmpagos rasgam o céu a cada poucos segundos."
* **[Chamada Recebida]:** **Tomás (Bombeiros)** — *Alerta crítico pelo rádio*

#### `cena1_tomas` (Se atender)
* **Tomás**: "Guarda! Não sei se o sinal do rádio vai aguentar..."
* **Tomás**: "Nossa equipe encontrou os pertences do Sebastião na trilha dos madeireiros. O carro dele tava intacto, mas a vegetação fechou por cima como se nunca tivesse existido picada ali."
* **Tomás**: "Tem uma coisa estranha no ar... a água da chuva tá descendo quente da copa das árvores. Tranque tudo e não saia da guarita!"
* **Eu**: "Tomás, o que aconteceu com o Sebastião?!"
* **Tomás**: "O Sebastião mexeu com quem não devia... ele facilitava corte ilegal de peroba-rosa. A floresta não perdoou."
* **Eu**: "Achei que vocês tivessem feito um juramento de acabar com isso."
* **Tomás**: "Pois é, também achei, novato... Tenho que ir. Desligo."

#### `cena1_ignorou_tomas` (Se ignorar)
* **[Pensamento]**: *"Com essa tempestade, o rádio-telefone só traz má notícia. Hoje eu não atendo."*
* **[Narração]:** "O aparelho toca até a linha cair sozinha. Segundos depois o alto-falante chia e cospe a transmissão dos bombeiros em pedaços."
* **[Narração]:** "...a equipe encontrou os pertences do Sebastião na trilha dos madeireiros... o carro intacto... a vegetação fechou por cima como se nunca tivesse existido picada ali..."
* **[Narração]:** "...a água da chuva tá descendo quente da copa das árvores... tranque tudo... não saia da guarita..."
* **[Pensamento]**: *"Sumiu do mesmo jeito que o Jefferson contou. E o Tomás ainda ia me dizer alguma coisa sobre ele — alguma coisa que a chiadeira comeu."*

---

### Rede Elétrica no Temporal

#### `energia_aguenta` (Se pagou Ricardo na Noite 1)
* **[Pensamento]**: *"As luzes piscam a cada trovão, mas a rede aguenta firme. A equipe do Ricardo está segurando as pontas, como prometeu."*

#### `energia_cai` (Se não pagou Ricardo na Noite 1)
* **[Narração]:** "Um estalo seco no poste lá fora. O telefone emudece e a energia da guarita morre junto."
* **[Pensamento]**: *"O Ricardo avisou que a linha ia cair no pior momento do temporal..."*

#### `gerador_religa` (Se há diesel suficiente no gerador)
* **[Narração]:** "Você atravessa o corredor no escuro e puxa o cabo de arranque do gerador. O diesel que você despejou nele na primeira noite ainda está no tanque: o motor pega de primeira."
* **[Pensamento]**: *"Luz é a única coisa que me separa do que está lá fora."*

#### `fusivel_reserva` (Se não há diesel, mas guardou o fusível na Noite 1)
* **[Narração]:** "Você lembra do fusível reserva que guardou na primeira noite. Troca no escuro, com as mãos tremendo... e a luz volta."

#### `sem_fusivel` (Sem diesel e sem fusível)
* **[Pensamento]**: *"Sem fusível reserva. Só me resta a luz fraca da lamparina."*

---

### `cena2_boitata` & `boitata_janela` — A Passagem do Boitatá
* **[Narração]:** "Um estrondo ensurdecedor faz o piso da guarita estremecer. Um brilho rubro alaranjado surge pela janela baixa da sala esquerda."
* **[Navegação]:**
  * `"Correr para a sala esquerda e olhar pela janela"` $\rightarrow$ `boitata_janela`
* **[Narração]:** "Pela janela baixa, você vê uma imensa criatura serpentina feita inteiramente de brasas e fogo puro deslizando velozmente pela folhagem úmida."
* **[Pensamento]**: *"O fogo caminhando que a Carolina descreveu! A água da chuva evapora em vapor sibilante ao redor dele!"*
* **[Narração]:** "A serpente cósmica fita a janela com olhos incandescentes e segue em direção ao coração da mata nativa."

---

### `cena3_batida_porta` — A Chegada e o Julgamento do Curupira
* **[Narração]:** "Três batidas firmes, pesadas e compassadas ecoam na porta central da cabana. Não há pressa, apenas uma presença avassaladora."
* **[Pensamento]**: *"Não é o Jefferson... nem a polícia... A maçaneta parece estar esquentando."*
* **[Narração]:** "A porta se abre sozinha para a chuva. Parado lá no fundo do vão, pequeno contra o breu da mata, um vulto de cabeleira acesa olha para dentro da guarita."
* **Curupira** *(sério, ao fundo)*: "Guarda da floresta. O teu turno chegou à hora do julgamento."
* **[Narração]:** "Ele atravessa o vão sem pressa. A chuva não o molha: evapora em fiapos de vapor antes de tocar seus ombros."
* **[Pensamento]**: *"O que é essa coisa?... Ele... não é humano..."*
* **Curupira** *(sério, aproximando-se)*: "Os homens de machado vieram com ferro sangrar as perobas e afugentar os bichos do ninho. Sebastião vendeu o segredo das trilhas por ouro podre. A terra já o recolheu."
* **Curupira** *(sério, de perto)*: "Mas você assumiu a vigília destas três noites. Agora, a mata fala através de mim pelo que você fez."

#### Falas Condicionais do Julgamento

* **`silhueta_lembrada`** *(Se olhou pela janela alta na Noite 1)*:
  * **Curupira**: "Na primeira noite, você me viu pela janela alta. Teve medo, mas não abandonou o teu posto."
* **`numero_cobrado`** *(Se passou o número da madeireira para Sebastião — `alma -1`)*:
  * **Curupira**: "Você entregou a Sebastião o número dos homens de machado. Não sabia o que fazia... mas a mata sentiu cada árvore que tombou por causa daquela ligação."
* **`caminhao_reconhecido`** *(Se o caminhão da Vale Verde foi apreendido — `alma +1`)*:
  * **Curupira**: "Os homens de farda que você chamou por causa do menino encontraram o caminhão carregado das nossas perobas. Até a lei dos homens serviu à floresta."
* **`tiago_salvo_reconhecido`** *(Se financiou o resgate do menino Tiago — `alma +2`)*:
  * **Curupira**: "Você não permitiu que o pequeno perecesse na escuridão fria da mata. Quem protege as crias dos inocentes demonstra que tem alma limpa perante as árvores."
* **`tiago_perdido_cobrado`** *(Se não resgatou Tiago)*:
  * **Curupira**: "Você ouviu o pranto de uma mãe desesperada e guardou o ouro nos bolsos do parque enquanto uma criança chorava perdida no breu dos troncos."
* **`antonio_reconhecido`** *(Se autorizou o guincho para salvar Antônio — `alma +2`)*:
  * **Curupira**: "Você estendeu a mão ao viajante cercado pela cheia das águas no lamaçal do lago."
* **`antonio_ignorado`** *(Se recusou o resgate de Antônio)*:
  * **Curupira**: "Você abandonou quem suplicava por socorro nas margens alagadas da lagoa."
* **`carolina_reconhecida`** *(Se acolheu Carolina dentro da guarita — `alma +1`)*:
  * **Curupira**: "A moça que você abrigou da chuva viu o que poucos veem. E você acreditou nela."
* **`carolina_lembrada`** *(Se deixou Carolina na varanda externa)*:
  * **Curupira**: "A moça que você deixou na varanda, eu mesmo a guiei de volta pra casa pelo caminho dos bichos. Ela não voltará a confiar em quem veste farda."

---

### Desfechos da Noite 3

#### 1. `final_guardiao_bom` — Guardião da Floresta (Final Bom / Conciliador)
*(Requisitos: Tiago salvo e `alma >= 4`)*
* **Curupira** *(sério)*: "Você não é inimigo da floresta, guarda novato. Você usou a pouca força que tinha para cuidar dos que estavam perdidos e respeitou o mistério que habita esta mata."
* **Curupira** *(sério)*: "Enquanto você estiver nesta guarita, a Serpente não cruzará teu caminho e as matas do Lago Azul terão paz."
* **Curupira** *(sério)*: "Permaneça vigilante. A floresta o reconhece como seu Guardião."
* **[Narração]:** "O fogo de sua cabeleira dissolve-se no ar como uma névoa dourada e perfumada de resina de pinho."
* **[Narração]:** "A tempestade cessa repentinamente. O céu se abre em um azul límpido e o sol da aurora banha as águas calmas do Parque Lago Azul."
* **[Narração]:** "DESFECHO ALCANÇADO: GUARDIÃO DA FLORESTA (Final Bom / Conciliador)."

#### 2. `final_vigilante_neutro` — Vigília Inquieta (Final Neutro)
*(Requisitos: Tiago salvo com `alma < 4`, ou Tiago não salvo mas Antônio salvo)*
* **Curupira** *(sério)*: "Você pesou cada vida como quem conta trocados de imposto. Não foi vilão, mas esteve com o coração fechado para as dores do parque."
* **Curupira** *(sério)*: "A mata poupará tua vida nesta noite. Mas você nunca mais dormirá em paz sem ouvir os passos no cascalho lá fora."
* **[Narração]:** "O Curupira desaparece no breu da madrugada chuvosa."
* **[Narração]:** "O turno termina. A guarita está fria e silenciosa, cercada pela névoa espessa que nunca se dissipa por completo."
* **[Narração]:** "DESFECHO ALCANÇADO: VIGÍLIA INQUIETA (Final Neutro)."

#### 3. `final_furia` — Fúria da Floresta (Final Hostil)
*(Requisitos: Nem Tiago nem Antônio salvos)*
* **Curupira** *(sério)*: "Você veio para cá com a arrogância dos que acham que a terra é feita para servir à ganância e ao descaso dos homens."
* **Curupira** *(sério)*: "Você ignorou os que pediam socorro e se curvou ao medo e à burocracia vazia. Não há mais guarita para proteger os que são cegos."
* **[Narração]:** "Labaredas ancestrais sobem ao redor das quatro paredes da cabana. A mata reclama seu território na escuridão."
* **[Narração]:** "DESFECHO ALCANÇADO: FÚRIA DA FLORESTA (Final Hostil)."

#### `creditos_finais`
* **[Narração]:** "Obrigado por jogar THE SOUL OF THE FOREST."
* **[Narração]:** "Desenvolvido em Python + Pygame puro · Trabalho acadêmico · Parque Lago Azul, Campo Mourão - PR."

---

## Roteiro de Demonstração Técnica (`script_demo.json`)
**Arquivo:** `data/script_demo.json` *(contém algumas variações enxutas de falas para demonstração)*

* **[Narração]:** "Uma chuva forte cai lá fora. A lamparina ilumina fracamente a pequena sala."
* **Jefferson** *(sorrindo)*: "Tá um frio dos infernos lá fora, logo virão as tempestades, hahahah!"
* **Jefferson** *(sorrindo)*: "Ah, você deve ser o cara novo, muito prazer. Meu nome é Jefferson, trabalho aqui já tem uns 3 anos."
* **Eu**: "Muito prazer, ainda não tinha conhecido meus novos colegas."
* **Jefferson** *(sério — Opção 1)*: "Hahah! Vou te contar uma coisa, mas fica só entre nós..."
* **[Pensamento]**: *"Se ele odeia tanto assim esse lugar e os seus donos, por que não vai embora?"*
* **Jefferson** *(preocupado — Opção 2)*: "O gerador falha de vez em quando. E se ouvir algo batendo na janela da mata... finja que não ouviu."
* **Jefferson** *(sorrindo — Opção 3)*: "Gostei da disposição, novato! Fique de olho no monitor e não deixe a luz apagar."
* **Sebastião**: "Oi, Clayton..."
* **Sebastião**: "Novato, preciso que você consulte a planilha no computador e me passe o número dos madeireiros."
* **[Pensamento]**: *"Achei o número na planilha: Madeireira Vale Verde, (44) 99812-4011."*
* **Eu**: "Sebastião, anote aí: (44) 99812-4011."
* **Sebastião**: "Certo. Fique esperto nessa guarita. Algo tá inquieto na mata hoje."
* **Eu**: "Ah, tava demorando... Vamos ver se eu consigo achar mais daquele combustível."
* **[Narração — Direita]:** "Um relâmpago corta o breu. Na janela alta, uma silhueta escura e imóvel parece observar o interior da cabana."
* **[Pensamento]**: *"O que diabos foi aquilo na janela?!"*
* **[Narração — Esquerda]:** "A luz da lua entra pela janela baixa, desenhando um retângulo prateado sobre as caixas de ferramentas."
* **[Narração — Esquerda]:** "Um feixe rubro e ondulante serpenteia brevemente pela copa das árvores."
* **[Narração — Fim]:** "A energia retorna com um estalo seco. Fim da demonstração técnica."

---

## Textos do Terminal CRT e Agenda Telefônica
**Arquivos:** `engine/computer.py` e `data/contacts.json`

### Aba `[1] Denúncias` (Ocorrências por Noite)
* **Noite 1:**
  * `• PROTOCOLO #1041: Árvore caída bloqueando parcialmente a trilha norte.`
    `Status: Remoção agendada para a manhã. Sinalizar com cones.`
  * `• PROTOCOLO #1042: Caminhão sem placa transitando pela estrada velha (trilha fechada).`
    `Status: Passível de extração ilegal de madeira de lei. Anotar horários.`
  * `• PROTOCOLO #1043: Visitantes relatam luzes estranhas entre os pinheiros da orla leste.`
    `Status: Provável lanterna de pescadores. Sem providência.`
* **Noite 2:**
  * `• PROTOCOLO #1044: FOCO DE INCÊNDIO na mata leste, perto do lago.`
    `Status: URGENTE. Acionar o Corpo de Bombeiros (Tomás).`
  * `• PROTOCOLO #1045: Guarda Sebastião sem contato por rádio desde as 17h.`
    `Status: Última posição — divisa com a área dos madeireiros.`
  * `• PROTOCOLO #1042: Caminhão sem placa na estrada velha (reincidente).`
    `Status: Pendente de fiscalização.` *(ou `Status: ENCERRADO. Carga de peroba-rosa apreendida pela viatura.`)*
* **Noite 3:**
  * `• PROTOCOLO #1046: Pertences do guarda Sebastião encontrados na trilha dos madeireiros.`
    `Status: Vegetação fechou a picada. Buscas suspensas pelo temporal.`
  * `• PROTOCOLO #1047: Alerta de tempestade severa para Campo Mourão e região.`
    `Status: Permanecer na guarita. Não sair para rondas externas.`

### Aba `[2] Planilha Operacional` (Anotações Dinâmicas do Turno)
* `* Repassado a Sebastião o telefone da Vale Verde: (44) 99812-4011.`
* `* Viatura acionada no turno 1 (R$ 50) — autuação registrada.`
* `* Caminhão da Vale Verde apreendido com carga de peroba-rosa.`
* `* Guincho 4x4 liberado para o visitante Antônio (R$ 150).`
* `* Brigada de buscas custeada — menor Tiago localizado com vida.`
* `* Pertences de Sebastião recolhidos na trilha dos madeireiros.`

### Agenda Telefônica (`data/contacts.json`)
| Nome | Telefone | Descrição |
|---|---|---|
| **Jefferson** | `(44) 99841-2033` | Guarda veterano (colega de turno) |
| **Sebastião** | `(44) 99120-7749` | Guarda veterano do setor norte |
| **Tomás (Bombeiros)** | `(44) 99723-1930` | Corpo de Bombeiros / Combate a Incêndios |
| **Ricardo** | `(44) 99104-5520` | Técnico e cobrança de taxas de conservação |
| **Antônio** | `(44) 99933-8812` | Visitante frequente (trilha do lago) |
| **Vera** | `(44) 99615-3044` | Moradora vizinha ao parque (Mãe do Tiago) |
| **Madeireira Vale Verde** | `(44) 99812-4011` | Manejo e extração florestal autorizada |
