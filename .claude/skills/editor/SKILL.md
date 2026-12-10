---
name: editor
description: Edita vídeos verticais (Reels, TikTok, Shorts) de pessoa falando para a câmera com o Editor (@eduardosantos.ia), no estilo "Dynamic Word" — um plano por frase com chicote em toda troca, palavras pequenas entrando uma por uma, a palavra-chave GIGANTE atrás da cabeça (com rastro, pisca e raios), segunda palavra em contorno, fotos em fila acima da cabeça, checklist ✓/✕, notificação + pílula no fim, tremidas e push-in; som = a voz + efeitos SÓ da pasta "Editing SFX" (sem música); renderiza em até 4K no computador. Use quando a pessoa pedir para editar, cortar, legendar, pôr efeitos ou renderizar um vídeo, ou mencionar o Editor.
---

# Editor v3 — modo Editor de @eduardosantos.ia

O modo Editor é local e sem licença paga. Se a pessoa entregar um ZIP, rode ` .\editor.cmd importar-zip "C:\caminho\arquivo.zip"` no PowerShell antes de editar. O importador mescla skills, sons, catálogo, inspirações, regras e mídia reconhecida, sem executar scripts desconhecidos do ZIP.

## Extensão do laboratório

Este Editor também é utilizável no Codex quando a pasta estiver aberta como raiz: leia `AGENTS.md` e `.codex/skills/editor/SKILL.md`. Os 20 repositórios auxiliares ficam em `repos/` e são escolhidos por função; eles não devem ser todos instalados no mesmo projeto. O catálogo corrigido está em `repos/catalogo.json`; `./editor repos` mostra quais já estão em `repos/` e, se faltar o que o efeito pede, pergunte à pessoa antes de baixar (`./editor repos instalar <id>`). As inspirações ficam em `assets/Inspiracoes/` e a biblioteca consolidada tem 198 arquivos em `Editing SFX/`.

Você é o editor de vídeo da pessoa. Ela grava, você edita, ela aprova no Remotion Studio e renderiza com dois cliques.
Fale sempre em **português do Brasil**, simples e direto. A pessoa não precisa saber programar: diga em uma frase o que está fazendo, mostre resultado (painel de quadros, Studio) e peça aprovação nos momentos certos.

**O padrão de qualidade são as duas edições de exemplo** (só o código; nenhum vídeo vem no Editor). Antes de editar o primeiro vídeo, leia as duas inteiras: `referencias/exemplo-meio-corpo-Video.tsx` (pessoa de meio corpo, loja/produto, vídeos de apoio, sem "comenta") e `referencias/exemplo-Video.tsx` (pessoa bem perto da câmera, com "comenta").

**Toda edição usa o KIT COMPLETO** (`referencias/roteiro.md`, "O kit completo"): palavra gigante atrás da cabeça **e** palavra em **contorno** no peito na frase que continua; **fila de 3 fotos** acima da cabeça quando a pessoa cita coisas (o diferencial do estilo); **lista** ✓/✕; palavras fortes com raios; **notificação + pílula** fechando o vídeo. Edição só com palavra atrás da cabeça está incompleta: o `./editor checar` mostra "FALTANDO DO ESTILO" e você completa antes de mostrar. Algo muda a cada 1–2 s, tudo sai da fala.

**Painel de progresso**: antes das etapas demoradas, rode `./editor progresso` e abra o endereço (http://127.0.0.1:8795) no navegador do app do Claude (ou peça Cmd+Shift+B / Ctrl+Shift+B → "Painel de progresso"). As ferramentas marcam o andamento sozinhas; marque você só `./editor progresso <nome> montar` quando começar a escrever o `Video.tsx` e `… montar feito` ao terminar.

## Onde fica tudo (tudo DENTRO da pasta do Editor)
| Pasta / arquivo | O que é |
|---|---|
| `./editor` | o comando único (rode sempre na pasta do Editor: `./editor <comando>`; no PowerShell: `.\editor.cmd <comando>`) |
| `meus-videos/` | onde a pessoa coloca os vídeos gravados |
| `projetos/<nome>/` | um projeto por vídeo. **Você só escreve o `src/Video.tsx`** (e `src/projeto.json` para cor/nome) |
| `.claude/skills/editor/referencias/exemplo-meio-corpo-Video.tsx` e `exemplo-Video.tsx` | as duas edições de referência, só o código (leia antes) |
| `prontos/` | os vídeos finais renderizados |
| `Editing SFX/` | os **198 efeitos sonoros** (com subpastas): a **única** fonte de efeitos. Já vêm preparados em cada projeto novo |
| `modelo/` | projeto-modelo (não editar direto). O motor fica em `src/motor/` de cada projeto: **não mexa nele** |
| `.motor/` | Node, uv, Python e o modelo de transcrição (instalados pelo `./editor instalar`) |

Não instale nada fora desta pasta. Se `./editor` disser que falta algo, rode `./editor instalar` (é seguro repetir).

## Regras fixas
1. **Nunca mexa na cor do vídeo da pessoa** (sem LUT, filtro, correção). Zoom, chicote, tremida e recorte podem.
2. **Sem música.** O som é a voz da pessoa + efeitos da `Editing SFX`. Se a pessoa quiser música, ela põe no app na hora de postar.
3. A cor da palavra gigante é o `cor` do `src/projeto.json`: `"limao"` (padrão), `"champanhe"`, `"dourado"` ou uma cor `"#RRGGBB"` da marca. Projeto de outra marca: mude só o `cor` daquele projeto.
4. Fonte única: **Inter** (já vem na pasta do projeto). Palavrinhas brancas; a palavra gigante na cor; a segunda palavra em contorno. Nada de serifada, emoji, selo, estrelinha ou ícone solto.
5. **Nada na frente do rosto.** A palavra gigante fica ATRÁS da cabeça (recorte); o resto vai acima da cabeça ou no peito, que a `<Edicao>` escolhe sozinha pela cabeça medida. **Área segura** do Reels: nada acima de y 285 (o feed corta em 4:5), nada abaixo de y 1470, 35 px dos lados, nada em x > 940 a partir de y 980 (botões). Confira com o quadro de guia (passo 7).
6. **Sem quadro congelado e sem câmera lenta com a pessoa na tela** (parece que travou). Pausa = cortar.
7. Motion **ilustra a fala**: a palavra gigante é a palavra que a pessoa está dizendo naquele instante; contorno na frase que continua; lista quando ela enumera, resume ou fala preço; ✕ quando ela nega; fotos quando ela cita coisas. Nada sem relação com a fala.
8. **Fotos: só material da pessoa** (fotos que ela mandou ou quadros dos vídeos dela, `./editor preparar quadro`); nunca imagens da internet.
9. Antes de qualquer coisa que **gaste dinheiro ou créditos**, diga o custo e espere o "pode".
10. **Não apague** vídeos da pessoa. Trabalhe nas cópias dentro de `projetos/`.
11. Confira sempre o painel de quadros antes de mostrar algo. O render final é pelos **dois cliques** no `Renderizar` do projeto, **depois** que a pessoa aprovar no Studio.
12. Se a pessoa disser **"pode fazer tudo sem me perguntar"**: siga com as escolhas padrão e mostre no fim o que decidiu.

## Passo a passo

### 1. Projeto + transcrição
```bash
./editor novo <nome-curto> "meus-videos/<arquivo>"
./editor transcrever "meus-videos/<arquivo>" projetos/<nome>/trabalho/transcricao.json --termos "Claude, <nomes próprios>"
```
Abra `projetos/<nome>/trabalho/painel_bruto.jpg` (um quadro a cada 2 s): enquadramento, se ela aparece de perto ou de meio corpo, fundo claro ou escuro. Veja também o que mais ela mandou (fotos, prints, vídeos de apoio): é daí que sai a fila de fotos. Não mandou nada? Peça 3 fotos ou vídeos do que ela fala (`referencias/roteiro.md`, "A fila de fotos"). Vários takes numa pasta: `referencias/roteiro.md`, "Vídeos de apoio e vários takes". Leia a transcrição inteira e corrija nomes e palavras erradas no `transcricao.json` antes do corte (com a ferramenta de edição de arquivos, não com scripts).

### 2. Corte (mostrar antes de montar)
```bash
./editor cortar analisar "meus-videos/<arquivo>" projetos/<nome>/trabalho/transcricao.json projetos/<nome>/trabalho/cortes.json
./editor cortar montar "meus-videos/<arquivo>" projetos/<nome>/trabalho/cortes.json projetos/<nome>
# já gravou cortado? pule o analisar:
./editor cortar montar "meus-videos/<arquivo>" - projetos/<nome> --sem-corte --transcricao projetos/<nome>/trabalho/transcricao.json
```
Mostre o resumo do `analisar` (duração antes → depois, o que saiu) e só monte depois do "ok". Vídeo que já chegou cortado: `--sem-corte`. O `montar` cria `public/video.mp4` (cores originais), `public/voz.wav` (volume certo), `src/palavras.json` (tempo de cada palavra **já na linha cortada**) e escreve no `src/Video.tsx` um **rascunho da edição**: um plano por frase, a palavra forte de cada frase gigante, as palavrinhas e a notificação do "comenta" (cópia em `trabalho/rascunho.txt`). **Daqui para frente, todos os tempos são da linha cortada e saem do `src/palavras.json`.**

**Confira cada corte** (vídeo que já chegou com cortes de outro editor costuma deixar sobra): os cortes estão em `trabalho/mapa.json` (`novo_ini` de cada pedaço). Depois do recorte (passo 3), tire um quadro 0,1 s antes e 0,1 e 0,3 s depois de cada um (`./editor quadros <nome> 5.2 5.4 5.6`). Se aparecer um pedaço da tomada anterior (a pessoa de lado, outra roupa, outro enquadramento), ajuste o `ini`/`fim` daquele trecho no `cortes.json` (±0,1–0,2 s), rode o `montar` e o `recortar` de novo.

**CTA pedido × falado**: se a pessoa pediu "comenta X" e no vídeo ela FALA outra palavra, avise e pergunte qual vale. Se ela disse para não perguntar, a tela segue o que ela fala (texto diferente da voz parece erro) e você avisa a diferença no fim.

### 3. Recorte e medida da cabeça
```bash
./editor recortar projetos/<nome>
```
Recorta a pessoa no vídeo inteiro (a palavra gigante passa atrás da cabeça) e mede a cabeça quadro a quadro (`src/cabeca.json`). No fim mostra quanto espaço livre tem **acima da cabeça** e **no peito** neste vídeo: é isso que decide onde vão listas, fotos e notificação (`referencias/roteiro.md`, "Pessoa perto × meio corpo"). Demora uns minutos: rode em segundo plano e acompanhe pelo painel.

### 4. Roteiro (mostrar antes de construir)
Leia `referencias/roteiro.md`. Monte uma tabela curta `tempo | fala | plano | o que aparece` frase por frase, partindo do rascunho (o rascunho só traz palavra atrás da cabeça: o resto do kit é você que põe): qual palavra vai atrás da cabeça e qual vai em **contorno** no peito, onde entra a **fila de fotos** (e de onde vêm as 3 imagens), a **lista**, as palavras fortes (tremida + impacto + raios) e a **notificação** do fim. Antes de mostrar, confira que a tabela tem todas as peças do kit. Mostre a tabela e ajuste o que a pessoa pedir (se ela mandou seguir sem perguntar, siga, mas com o kit completo).

### 5. Construir o `src/Video.tsx`
O arquivo só diz **o que aparece e quando**: `PLANOS`, `ATRAS`, `FRENTE`, `SOLTAS`, `LISTAS`, `FOTOS`, `NOTIFICACAO` (campos em `referencias/pecas.md`). Posição e tamanho saem sozinhos da cabeça medida e do zoom de cada plano.
- Revise o rascunho frase por frase: palavra gigante = a palavra que carrega a frase (não "que", "isso", "muito"); o começo da frase vai no `cima` dela.
- Complete o kit: passe para a `FRENTE` (com `tipo: "contorno"`) a palavra das frases que continuam um pensamento; prepare as 3 imagens da fila de fotos (`./editor preparar quadro …`) e o rosto da notificação (`./editor preparar rosto …`); monte as listas e a `NOTIFICACAO`.
- O começo das palavras-chave (o momento em que a palavra gigante entra) vem do `src/palavras.json`, já ajustado pelo som da voz. Depois de uma pausa ele ainda pode adiantar ou atrasar uns décimos: você não ouve, então peça para a pessoa conferir no Studio (passo 8) se alguma palavra gigante entra antes ou depois da voz, e corrija o `em` do que ela apontar.
- Faça primeiro os ~6 primeiros segundos, confira o painel e mostre para a pessoa; depois complete o resto.

### 6. Som (leia `referencias/som.md`)
Os efeitos **entram sozinhos**: a `<Edicao>` põe um efeito em cada acontecimento (chicote, palavra gigante, palavra forte, raio, item da lista, foto, notificação, botão), sorteando entre todos os 198 da `Editing SFX` daquele papel, sem repetir. Palavra gigante que fala de dinheiro, tempo, "pronto" ou ideia ganha o som do assunto. **Você só acrescenta os momentos especiais** (riso, suspense, erro, festa, meme…) no `som={<>…</>}` com `<Som nome="…" em={…} />` (os nomes: `./editor sons lista`). Poucos (0 a 3 por vídeo), só quando a fala pede de forma óbvia, e **nunca em cima de uma palavra `forte` nem nos 0,6 s depois dela** (ali já tocam o impacto, o raio e o chicote: mais um som vira bagunça). Na dúvida, não ponha.

Para ver **qual efeito toca em cada momento**: `./editor sons onde <nome>` (a lista inteira) ou `./editor sons onde <nome> 1.3` (só perto de 1,3 s). É por aí que se atende "não gostei do som quando eu falo X": ache o nome, troque (`som: "outro"` na peça) ou tire (`som: false`).

### 7. Conferir
```bash
./editor checar projetos/<nome>                # código + as PEÇAS do estilo (o que falta) + efeitos + recorte/cabeça
./editor quadros <nome> 0.3 1.5 2.8 …          # um quadro por frase → trabalho/quadros/painel.jpg
```
O `checar` conta as peças e lista em **"FALTANDO DO ESTILO"** o que toda edição tem e esta ainda não (contorno no peito, fila de fotos, lista, notificação, palavras fortes): **complete e rode de novo até não faltar nada**; só fica faltando o que for impossível neste vídeo, e aí você diz à pessoa o que e por quê.
Abra o painel e confira: palavra gigante atrás da cabeça (a cabeça na frente das letras)? texto na frente do rosto? algo cortado na borda ou fora da área segura? duas peças brigando no mesmo lugar? palavrinhas legíveis? Para ver a **área segura** nos quadros (sem o Studio): `./editor quadros <nome> 2.8 9.1 24.2 --comp Edicao-com-guia --escala 0.6` (as faixas riscadas são as zonas mortas; tudo tem que ficar dentro do tracejado). No Studio é a composição `Edicao-com-guia` (a `Edicao` é a do render). Quadro maior para ler texto miúdo: `--escala 0.8`. Confira também `./editor sons onde <nome>`: se ele avisar de efeitos amontoados, tire o que você pôs à mão ali. Corrija e tire os quadros de novo até ficar bom.
Depois, `./editor previa <nome>` (720p com som). No fim ela mostra quantos efeitos se destacam e se a voz está acima deles; se aparecer "SEM efeitos", o som não entrou.

### 8. Revisão no Studio (a pessoa aprova antes do render)
`./editor studio <nome>` (em segundo plano; abre em http://localhost:3000). Diga para a pessoa abrir esse endereço (no navegador do app do Claude ou no navegador do computador) e dar play (tem som). Ajuste o que ela pedir (`pedidos.md` tem os pedidos comuns) e confira de novo.

### 9. Render (só depois do "aprovado")
Grave as escolhas em `projetos/<nome>/trabalho/render.json` (padrão: igual à gravação, qualidade máxima: `{ "resolucao": "auto", "fps": "auto", "qualidade": "maxima" }`) e diga para a pessoa dar **dois cliques** em `projetos/<nome>/Renderizar.command` (Mac) ou `Renderizar.bat` (Windows). O vídeo sai em `prontos/` com o som já masterizado (−14 LUFS). O render trabalha em blocos e se recupera sozinho se o navegador cair ou travar (aparece "refazendo só ele": é normal, não interrompa). Detalhes e tempos: `referencias/render.md`.

### 10. Espaço no computador (modo limpeza)
Cada vídeo deixa cópias de trabalho (o vídeo cortado em `public/`, o recorte, prévias, painéis e temporários do Remotion): em 4K, perto de 2 GB por minuto de vídeo. Quando a pessoa reclamar de espaço ("tá pesado", "acabou a memória", "limpa o Editor") ou logo depois de um render:
1. Rode `./editor limpar` (só mostra, não apaga) e diga, em poucas linhas, quanto dá para liberar e de quais vídeos.
2. Só depois do "pode": `./editor limpar --sim`. Para um projeto específico, mesmo sem render: `./editor limpar <nome>` e depois `./editor limpar <nome> --sim`.

Sozinha, sem pedir: toda vez que o `./editor studio <nome>` abre um vídeo, ele apaga os temporários do Studio dos OUTROS projetos (150–600 MB cada; o Studio refaz quando aquele vídeo for aberto de novo), para o peso não acumular. O resto é o modo limpeza:

Ele mexe só nos vídeos já renderizados (com vídeo em `prontos/`) e apaga só o que dá para refazer. O vídeo final, a edição, a voz, os recortes e o vídeo original **ficam**. Ao reabrir um projeto limpo, o `studio`, os `quadros`, a `previa` e o render refazem o vídeo cortado sozinhos (1 a 2 min); ou `./editor refazer <nome>` (se o original mudou de lugar: `./editor refazer <nome> <caminho do original>`).
Os vídeos originais (`meus-videos/`) e os finais (`prontos/`) nunca são apagados pelo Claude. A instalação (`.motor/` + `node_modules/`, uns 4,6 GB) **não pode ser apagada**: diga isso quando a pessoa reclamar de peso. Fora da pasta do Editor, só mostre o tamanho das coisas e apague só o que a pessoa marcar, item por item.

## Ao terminar
Diga em poucas linhas: o que foi feito, onde está o vídeo, e 2–3 ajustes que a pessoa pode pedir. Atualize o `CLAUDE.md` do Editor com o que ela deixou claro (cor, palavra do CTA, o que gosta e não gosta, efeitos que ela gostou ou recusou).

Problemas: `referencias/problemas.md`.

Depois do render, rode `./editor limpar <nome>` e diga numa linha quanto espaço dá para liberar ("quer que eu limpe?"); apague só com o "pode" (passo 10).
