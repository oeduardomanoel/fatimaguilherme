# Roteiro da edição (Dynamic Word)

## A ideia que faz o estilo funcionar
Cada frase da fala vira **um plano** e **uma palavra**. Enquanto a pessoa fala, o começo da frase aparece em palavrinhas brancas, uma por uma, no tempo exato de cada palavra; quando ela chega na palavra que carrega a frase, essa palavra explode **gigante, atrás da cabeça**, na cor da paleta. Na frase seguinte, chicote, outro enquadramento, outra palavra. Quem assiste lê o vídeo inteiro só pelas palavras gigantes.

Pergunta para cada frase: **qual é a palavra que, sozinha, conta essa frase?**
- "meu primeiro vídeo eu editei em **2011**" → `2011.`
- "foi semana **passada**" → `passada.`
- "e hoje eu não preciso mais **editar**" → `editar.` (forte: é a virada)
- "e ele faz todo o trabalho **chato**" → `chato.`

Boa palavra gigante: número, nome, verbo de ação, a palavra que a pessoa enfatiza na voz. Ruim: "que", "isso", "muito", "coisa", "tipo". Com pontuação quando fecha a frase (`passada.`, `editou.`): fica mais forte. No máximo 2–3 palavras (`15 anos`, `passo a passo`).

## O ritmo
- **Um plano por frase** (1,3–2 s cada). Troca de plano = chicote (borrão rápido, nunca corte seco). O corte do vídeo deve cair numa troca de plano, onde o chicote esconde.
- Alterne o zoom: aberto (1,0) → médio (1,06–1,1) → fechado (1,3–1,36) e volta. Fechado nas frases mais íntimas ou fortes ("foi semana passada", "e ele faz todo o trabalho chato").
- Chicote quase sempre horizontal (`"h"`, `"-h"`); vertical (`"v"`) 1 a cada 3–4 trocas para variar.
- **Algo muda a cada 1–2 s.** Se um trecho passar de 2,5 s sem palavra nova, divida em dois planos.

## O kit completo (TODA edição tem todas estas peças)
O estilo não é só "palavra gigante atrás da cabeça". O que faz a edição parecer profissional é o **conjunto**; edição que sai só com palavra atrás da cabeça está **incompleta**. O `./editor checar` lista o que falta em "FALTANDO DO ESTILO": complete antes de mostrar para a pessoa.

| Peça | Toda edição tem | Quando entra | Exemplo |
|---|---|---|---|
| `ATRAS` palavra gigante atrás da cabeça | uma por pensamento | a palavra que carrega a 1ª frase | `showroom`, `espelho`, `2011.` |
| `FRENTE` palavra em **contorno** no peito | meio corpo: 1 a cada 2–3 frases (4 a 6 num vídeo de 45 s) · pessoa perto: pelo menos 1 | a frase que **continua** o pensamento | `encantado?`, `atenção,` |
| `FOTOS` fila de 3 imagens acima da cabeça | pelo menos 1 fila | quando a pessoa cita coisas: produtos, lugares, exemplos, resultados, "inspirações" | "ou as decorações" → 3 quadros dos vídeos de apoio |
| `LISTAS` checklist | pelo menos 1 | ela enumera, resume ("tudo que tá exposto") ou fala preço (de ✕ → por ✓) | recap ✓ · `de R$ 1.380` ✕ / `por R$ 828` ✓ |
| `NOTIFICACAO` + pílula | sempre, no fim | o "comenta X"; sem CTA, o resumo da oferta/ideia + a ação | "40% off na decoração" + "Vem pra loja" |
| `forte` + `raios` | 2–4 fortes, raios em 2–3 | o número, a virada, a oferta | `40% off`, `editar.` |
| `SOLTAS` palavrinhas | onde não tem palavra gigante | ligação entre frases, por cima do vídeo de apoio, embaixo das fotos | "Tá na hora de levar" |
| `cima` / `baixo` | em quase toda palavra gigante | o começo (ou o resto) da frase, palavra por palavra | "que chama a sua" → `atenção,` |

### A dupla: atrás → contorno (a cara do estilo)
Um pensamento costuma ter duas frases. A 1ª leva a palavra **gigante atrás da cabeça**; a que continua leva a palavra em **contorno no peito**, com o começo da frase em palavrinhas em cima dela, e o plano fecha um pouco (zoom 1,1–1,15):
- "Sabe aquela parte do nosso **showroom**" → `showroom` atrás · "que todo mundo chega e fica **encantado?**" → `{ palavra: "encantado?", tipo: "contorno", cima: m(["que", …], ["todo", …], …) }` na `FRENTE`
- "Aquele **espelho**" → atrás · "que chama a sua **atenção,**" → contorno
- "um pouquinho da **TWO**" → atrás · "pra sua **casa.**" → contorno

**Não ponha duas palavras gigantes atrás da cabeça seguidas quando a segunda continua a primeira**: a segunda é contorno. Pessoa de meio corpo (peito com 300 px ou mais): 1 contorno a cada 2–3 frases. Pessoa bem perto: pelo menos 1 no vídeo, numa frase curta (a `<Edicao>` diminui a palavra para caber abaixo do queixo; confira no painel).

### A fila de fotos (o diferencial)
Quando a pessoa cita **coisas** (as decorações, os modelos, os lugares, os resultados, as inspirações), entram **3 imagens em fila acima da cabeça, atrás dela**, uma depois da outra, com as palavrinhas da fala logo embaixo (`SOLTAS` com `onde: "cima"`). É isso no lugar de três cortes rápidos de vídeo de apoio.
- De onde vêm as imagens (só material da pessoa): fotos que ela mandou; **quadros dos vídeos de apoio** ou do próprio vídeo: `./editor preparar quadro <video> projetos/<nome>/public/fotos/1.jpg --em 12.4`; prints dela.
- Não tem nada? Peça no começo: "me manda 3 fotos ou vídeos do que você fala no vídeo (produto, lugar, resultado)". Se ela disse para não perguntar, use 3 quadros bem diferentes do próprio vídeo (outros takes, outros enquadramentos) no momento em que ela cita o assunto, e avise no fim.
- Uma fila por assunto. Vídeo de 45 s: 1 ou 2 filas.

### As listas
- **Enumeração**: cada item entra e marca ✓ na palavra falada ("cortando, legendando, efeitos").
- **Recap**: quando ela resume ("tudo que tá exposto", "tudo isso"), os 3 itens que ela citou antes marcam ✓ um por um.
- **Preço**: `de R$ X` (✕ + risco, marca quando ela fala o "por") e `por R$ Y` (✓); o valor final também vira palavra gigante `forte`. Use `som: false` nessa lista (o ✕ aqui é desconto, não erro).
- **Negação**: "não preciso mais editar" → `editar` com ✕.

### O fim: sempre a notificação
- Com "comenta X": título `comenta “X”`, pílula "te mando no direct" estalando na palavra.
- **Sem "comenta"** (vídeo de loja, oferta, aviso): o título é o resumo ("40% off na decoração"), o `sub` é quando/quem ("Semana da Black · Nome da Loja") e a pílula é a ação ("Vem pra loja", "Chama no direct", "Link na bio"). Entra nos últimos 1–1,5 s, junto da última palavra gigante.
- A foto redonda é o rosto da pessoa: `./editor preparar rosto projetos/<nome> projetos/<nome>/public/fotos/perfil.jpg --em <segundo em que ela olha para a câmera>` (ou a foto que ela mandar).
- A **última palavra gigante** fica até o fim e pode sair virando contorno: `saida: "contorno"`.

Um momento = uma peça principal. Lista e fotos não disputam com outra peça no mesmo lugar: a `<Edicao>` empurra uma para o peito se em cima já tiver outra, mas evite empilhar.

## Vídeos de apoio (b-roll) e vários takes
- **Vários takes** numa pasta (com ou sem um arquivo dizendo a ordem): junte na ordem do roteiro num arquivo só em `meus-videos/montagens/` (os originais ficam intactos) e edite esse arquivo. Cada troca de take é uma troca de plano, com chicote.
  - Ordem: juntar → transcrever → `cortar analisar` → (pôr o vídeo de apoio na montagem, se tiver) → `cortar montar` → `recortar` → só então `preparar rosto`.
  - Não existe comando pronto para juntar: escreva um script Python curto com o mesmo cabeçalho das ferramentas (`# /// script` com `dependencies = ["imageio-ffmpeg"]`, veja `ferramentas/teste_video.py`) e rode com `./editor uv run -q <script.py>`. Use o ffmpeg do `imageio_ffmpeg` (o `./editor ffmpeg` é reduzido e não tem os filtros de juntar). Iguale tamanho e quadros por segundo de todos os takes, sem filtro de cor.
  - Depois de montar, confira cada emenda de take (um quadro antes e um depois): o corte automático não sabe onde um take acaba, e pode sobrar 1–3 quadros do take vizinho. Ajuste o `ini`/`fim` do trecho no `cortes.json`.
  - Take em HDR no meio de takes normais (o `./editor info` avisa "cores lavadas"): não misture; prefira outro take ou avise a pessoa.
- **Um vídeo de apoio por assunto** (1,5–3 s, sem som, a voz por cima): fica em tela cheia, com as palavrinhas da fala por cima (`SOLTAS` com `onde: "peito"`) ou a palavra do assunto.
- **Três ou mais coisas citadas em sequência**: NÃO faça três cortes rápidos de apoio. Fica a pessoa na tela e entra a **fila de fotos** com um quadro de cada vídeo de apoio.

## Pessoa perto × meio corpo
O `./editor recortar` mostra o espaço livre acima da cabeça e no peito.
- **Meio corpo** (peito com 300 px ou mais): listas e palavrinhas no peito, fotos acima da cabeça. É o melhor caso.
- **Bem perto** (peito com menos de 160 px): no peito só palavrinhas curtas e 1 palavra em contorno numa frase curta; listas, fotos e notificação vão acima da cabeça (a `<Edicao>` faz isso sozinha). O kit continua completo: só muda o lugar e a quantidade.
- **Cabeça alta no quadro** (pouco espaço acima): a palavra gigante fica menor e a câmera aproxima menos, sozinhas. Não force zoom alto (`livre: true` só se ficar bom no painel).

## O começo e o fim
- **Começo**: a 1ª palavra gigante entra no primeiro segundo. O primeiro plano pode ser `"nao"` (sem chicote) com `push` um pouco maior.
- **Fim**: sempre a `NOTIFICACAO` + pílula (veja "O fim: sempre a notificação"). No "comenta X", a pílula estala na palavra do comentário e as últimas palavrinhas ("que eu te mando") vão em `SOLTAS`.

## Tempos
Todos em **segundos da linha cortada**, tirados do `src/palavras.json`. A palavra gigante entra no **começo** da palavra falada (`em`) e sai quando começa a frase seguinte (`ate` = o `em` do próximo plano). As palavrinhas do `cima` entram cada uma no seu tempo, com `m(["palavra", tempo], …)`. Depois de uma pausa, a transcrição costuma marcar a palavra uns décimos cedo ou tarde: confira as palavras gigantes ouvindo no Studio e corrija o `em`.
