# The Soul of the Forest (Versão 2.0 Completa)

Jogo narrativo de terror e suspense em Python + Pygame puro, ambientado na guarita do Parque Lago Azul (Campo Mourão, PR). Trabalho acadêmico — código modular, limpo e comentado em português.

---

## Como Executar

O ambiente virtual `.venv` já está configurado na raiz do projeto com `pygame>=2.5`.

```bash
# Ativar o ambiente virtual (opcional se usar o caminho do binário direto):
source .venv/bin/activate

# Menu Principal (Novo Jogo, Continuar, Seleção de Noites, Galeria, Sair):
.venv/bin/python main.py

# Acessar diretamente uma noite específica:
.venv/bin/python main.py --noite1    # Noite 1: Introdução e Tutoriais
.venv/bin/python main.py --noite2    # Noite 2: Escalada e Desaparecimentos
.venv/bin/python main.py --noite3    # Noite 3: Clímax, Boitatá e o Curupira

# Demonstração técnica:
.venv/bin/python main.py --demo

# Galeria de inspeção de arte e cenários:
.venv/bin/python main.py --galeria

# Ferramentas e testes:
.venv/bin/python tools/checar_assets.py      # Relatório e validação de imagens, roteiros e sons
.venv/bin/python tools/gerar_audio.py        # (Re)gera os sons sintetizados do jogo
.venv/bin/python tools/gerar_referencias.py  # Gabaritos de pixel art
.venv/bin/python tests/test_game.py          # Bateria de testes automatizados
```

---

## Controles

| Contexto | Comando | Ação |
|---|---|---|
| **Diálogo** | Clique esquerdo / `Espaço` / `Enter` | Revela linha inteira / Avança fala |
| **Escolhas** | Clique esquerdo / `↑` `↓` + `Enter` / Teclas `1`–`9` | Seleciona opção |
| **Computador** | Clique nas abas ou Teclas `1`, `2`, `3` · `Esc` | Alterna entre Denúncias, Planilha Operacional e Gerador · Fecha |
| **Telefone** | Clique em Atender/Ignorar · Teclas `Enter` / `Esc` | Atende ou ignora chamada recebida |
| **Navegação** | Teclas `1`–`9` ou clique nos botões inferiores | Desloca-se pelos cômodos da cabana |
| **Cena geral** | `Esc` | Retorna ao Menu Principal |
| **Global** | `F3` | Alterna painel de depuração em tempo real |
| **Global** | `F5` | Recarrega imagens do disco sem fechar o jogo |
| **Global** | `F11` | Alterna modo Tela Cheia |
| **Global** | `F12` | Salva captura de tela em `capturas/` |

---

## Estrutura do Projeto

```
v2/
├── .venv/                   # Ambiente virtual Python com pygame 2.6+
├── requirements.txt         # pygame>=2.5
├── config.py                # Resolução (1280x720), paletas, caminhos, economia
├── main.py                  # Ponto de entrada do jogo
├── engine/
│   ├── game.py              # Loop a 30 FPS, gerenciador de estado e janelas
│   ├── scene_manager.py     # Classe base Scene
│   ├── assets.py            # AssetManager (cache, escala integer 1:4, placeholders)
│   ├── background.py        # Camada de fundo com crossfade suave
│   ├── sprites.py           # Camada de bustos dos personagens com fade suave
│   ├── effects.py           # Blecaute (vinheta), relâmpago, tremor, chuva, Boitatá
│   ├── dialogue.py          # Caixa de diálogo com máquina de escrever (0.03s)
│   ├── choices.py           # Menu de escolhas com verificação de orçamento
│   ├── hud.py               # HUD com orçamento do parque e indicador de turno
│   ├── phone.py             # Sistema interativo de telefone (chamadas e agenda)
│   ├── computer.py          # Terminal CRT verde: denúncias e planilha do turno
│   ├── save_system.py       # Sistema de salvamento/carregamento em JSON
│   ├── transition.py        # Transição com fade to black
│   └── script_player.py     # Interpretador de roteiros JSON
├── scenes/
│   ├── main_menu.py         # Tela de título e navegação principal
│   ├── night_scene.py       # Cena genérica para execução dos turnos
│   └── asset_gallery.py     # Galeria de teste e conferência de imagens
├── data/
│   ├── assets_manifest.json # Manifesto de todos os assets do projeto
│   ├── contacts.json        # Agenda telefônica da guarita
│   ├── script_demo.json     # Roteiro de demonstração técnica
│   ├── script_noite1.json   # Roteiro completo da Noite 1
│   ├── script_noite2.json   # Roteiro completo da Noite 2
│   └── script_noite3.json   # Roteiro completo da Noite 3 (3 desfechos)
├── tools/
│   ├── checar_assets.py     # Validador de arquivos, nós de roteiro e sons
│   ├── gerar_audio.py       # Sintetiza chuva, telefone, blecaute e porta
│   ├── gerar_sprites.py     # Gerador procedural dos 13 bustos de personagens
│   └── gerar_referencias.py # Gerador de gabaritos com linhas-guia
├── tests/
│   └── test_game.py         # Testes automatizados unitários
└── assets/
    ├── backgrounds/         # 7 cenários completos
    ├── sprites/             # 13 bustos de personagens obrigatórios
    ├── ui/                  # Elementos de interface gráfica
    ├── music/               # Música ambiente (gerada por tools/gerar_audio.py)
    └── sfx/                 # Efeitos sonoros (gerados por tools/gerar_audio.py)
```

---

## Notas de Produção

**Som.** Os roteiros pedem `.ogg`, mas o `AudioManager` aceita qualquer extensão
equivalente (`.ogg`, `.wav`, `.mp3`) para o mesmo nome. Os quatro sons do jogo são
sintetizados por `tools/gerar_audio.py` e gravados como `.wav`; para trocar por
áudio gravado, basta soltar o arquivo na pasta — nenhum roteiro precisa mudar.

**Enquadramento dos bustos.** O canvas do personagem é 180x180 e vai para a tela a
3x (`SPRITE_CANVAS_SCALE`), apoiado em `SPRITE_GROUND_Y = 0.72`. Assim o busto
encosta logo acima da caixa de diálogo e o cenário continua visível atrás dele. A
4x — a escala dos cenários e dos efeitos — o rosto cobria a tela inteira.

**Profundidade em cena.** O nó `show_sprite` aceita `"depth"`: `"far"` (1/3 do
tamanho), `"mid"` (2/3), `"near"` (padrão, o enquadramento de sempre) ou uma
fração solta. As frações nomeadas caem exatamente em 1x e 2x do canvas de 180px,
então o pixel art encolhe sem meio pixel; quem está longe escurece um pouco
(`SPRITE_DEPTH_SHADE`) e sobe só até `SPRITE_HORIZON_Y`, o limite em que o corte
do peito ainda fica escondido atrás da caixa de diálogo. Repetir o `show_sprite`
com outro `depth` faz o personagem caminhar até lá (`SPRITE_DEPTH_SPEED`), e é
assim que o Curupira entra na Noite 3: aparece pequeno no vão da porta, fala de
lá e só depois chega perto. Sem `depth`, quem já está em cena não se move.

**Gerador a diesel.** A energia reserva da guarita é um sistema de verdade, não
uma cena. O tanque começa em `GERADOR_TANQUE_INICIAL = 15%`, abaixo do
`GERADOR_MINIMO_ARRANQUE = 20%` — puxar o cabo de arranque assim só faz o motor
tossir. O galão de 20 litros (`GERADOR_LITROS_POR_GALAO = 45%`) está no armário
da sala esquerda: pegar, carregar (aparece no HUD, em "No bolso") e despejar no
bocal da sala direita é o que acende a luz na Noite 1. O terminal avisa de tudo
isso antes do apagão, na aba **[3] Status Gerador**, que lê o estado real do
jogo. O que sobra no tanque atravessa as noites: na Noite 3, se ainda houver
`20%`, o gerador segura o apagão do temporal e o fusível reserva deixa de ser a
única saída. Estado em `game_state`: `gerador_tanque`, `gerador_ligado`,
`diesel_galoes`, `galao_retirado`.

**Opções com requisito.** Além do custo em dinheiro, uma opção de `choice` pode
exigir um item (`"requires_var": "diesel_galoes", "requires_min": 1`), uma flag
ligada (`requires_flag`) ou algo que ainda *não* foi feito (`requires_flag_off`
— é o que impede pegar o mesmo galão duas vezes). A opção aparece acinzentada
com o motivo escrito em `"bloqueio"`, em vez de sumir: o jogador vê que existe
um caminho e o que falta para ele. Opções também aceitam `modify_var` +
`amount`, do mesmo jeito que já aceitavam `set_flag` e `modify_money`.

**Seleção de noites.** As Noites 2 e 3 leem flags decididas nas noites anteriores
(é delas que sai a pontuação `alma` e, portanto, o desfecho). Entrar direto por
elas no menu parte de uma partida anterior plausível (`MainMenu.HISTORICO_PRESUMIDO`);
começando tudo em `False`, o julgamento do Curupira cairia sempre no pior final.
Quem joga do começo sobrescreve esse histórico com as próprias escolhas.

**Salvamento.** O save guarda o bloco, o índice dentro dele, o cenário em cena e o
estado do HUD — retomar no meio de um bloco, depois do nó que pintou o fundo,
devolvia uma tela preta. Saves antigos, sem esses campos, deduzem o cenário
percorrendo o roteiro.

**Planilha do terminal.** Ela não é um texto fixo: `ComputerSystem.linhas_planilha()`
monta a tabela a partir da noite e do `game_state`. A situação de cada contato
acompanha a história (Sebastião passa a "sem contato" e depois a "desaparecido";
a Vale Verde vai de regular a "carga apreendida" e a "contrato suspenso"; a taxa
do Ricardo mostra se foi paga) e as "anotações do turno" só registram o que o
jogador de fato fez. Na Noite 1 o terminal abre no tutorial, **antes** de
Sebastião ligar — por isso ali a planilha ainda é neutra, e o jogador precisa
achar o número da Vale Verde na lista. Todos os telefones saem de
`data/contacts.json`; os testes cobram essa consistência.
