# Peças (tudo importado de `./motor` no `src/Video.tsx`)

Tudo em **segundos do vídeo** (linha cortada). Você diz o que aparece e quando; a `<Edicao>` calcula posição e tamanho pela cabeça medida (`src/cabeca.json`) e pelo zoom do plano. Só passe `y`, `cx` ou `tam` se o painel mostrar algo ruim.

```tsx
import { Edicao, m, plano } from "./motor";
import type { FotosDef, ListaDef, NotificacaoDef, Palavra, Plano, Solta } from "./motor";
```
`m(["palavra", tempo], …)` monta uma lista de palavrinhas com o tempo de cada uma.

## `<Edicao>` (a casca)
```tsx
<Edicao planos={PLANOS} atras={ATRAS} frente={FRENTE} soltas={SOLTAS} listas={LISTAS} fotos={FOTOS} notificacao={NOTIFICACAO} guia={guia}
  som={<><Som nome="kids-cheering" em={21.3} /></>} />
```
| prop | o que é |
|---|---|
| `planos` | a câmera (obrigatório) |
| `atras` / `frente` | palavras gigantes atrás da cabeça / em contorno no peito |
| `soltas` | palavrinhas sozinhas |
| `listas`, `fotos`, `notificacao` | as peças de interface |
| `batidas` | tremidas a mais: `[[tempo, força 6–10], …]` (as palavras `forte` já tremem) |
| `som` | efeitos a mais, além dos automáticos (`<Som>`, `<Digitacao>`) |
| `sonsAutomaticos={false}` | desliga os efeitos automáticos (raro) |
| `guia` | mostra a área segura (só para conferir; a composição `Edicao-com-guia` já liga) |

## Planos — `plano(em, zoom, chicote, extra)`
```tsx
const PLANOS: Plano[] = [plano(0, 1, "nao", { push: 0.03 }), plano(1.91, 1.06), plano(3.95, 1.36, "v")];
```
- `em`: quando o plano começa. `zoom`: 1 aberto · 1,06–1,1 médio · 1,3–1,36 fechado (se a cabeça subir demais, aproxima menos sozinho).
- `chicote`: de onde vem o borrão da troca: `"h"` (padrão), `"-h"`, `"v"`, `"-v"`, `"nao"` (só no primeiro).
- `extra`: `push` (aproximação lenta, padrão 0,028 por s), `ox`/`oy` (outro ponto de zoom, em px do quadro), `som` (outro efeito de chicote, ou `false`), `livre: true` (não limita o zoom).

## `ATRAS` e `FRENTE` — a palavra gigante
```tsx
{ palavra: "2011.", em: 1.25, ate: 1.91, cima: m(["eu", 0.59], ["editei", 0.83], ["em", 1.15]), forte: true, raios: [1.47] }
```
| campo | o que é |
|---|---|
| `palavra`, `em`, `ate` | o texto, quando entra (começo da palavra falada) e quando sai |
| `cima` | palavrinhas no canto de cima-esquerda (o começo da frase), cada uma no seu tempo |
| `cimaAte` | quando as do `cima` saem (padrão: junto com a palavra) |
| `baixo`, `baixoAlinha` | palavrinhas embaixo (o resto da frase); `"esq"`, `"dir"`, `"centro"` |
| `forte` | impacto: tremida + efeito de batida |
| `raios` | tempos dos clarões de raios saindo da palavra |
| `tipo` | `"cheia"` (padrão), `"contorno"` (vazada: use na `FRENTE`), `"branca"` |
| `saida` | `"some"` (padrão), `"contorno"` (a palavra cheia vira contorno antes de sair: boa na última do vídeo), `"letras"` (some letra por letra) |
| `pisca` | pisca como neon logo depois de entrar (padrão sim; `false` desliga) |
| `miuda` | tamanho das palavrinhas |
| `som` | outro efeito no lugar do automático, ou `false` |
| `cx`, `y`, `tam` | só se precisar corrigir: centro x, topo da caixa, tamanho da letra (sai sozinho pelo comprimento da palavra: até 260 atrás, até 175 em contorno) |

A entrada é um rastro horizontal (borrão esticado com linhas de luz) que assenta; a saída acompanha o chicote da troca de plano.

**`FRENTE` = a palavra em contorno no peito** (toda edição tem; `roteiro.md`, "A dupla"):
```tsx
const FRENTE: Palavra[] = [
  { palavra: "encantado?", em: 4.08, ate: 5.23, tipo: "contorno", cima: m(["que", 2.32], ["todo", 2.5], ["mundo", 2.74], ["chega", 2.98], ["e", 3.54], ["fica", 3.89]) },
];
```
Fica abaixo do queixo, com as palavrinhas do `cima` no canto de cima dela; some sozinha para caber (mínimo 100 px). Palavra na `FRENTE` sem `tipo: "contorno"` sai cheia: só use assim em vídeo de apoio sem pessoa.

## `SOLTAS` — palavrinhas sem palavra gigante
```tsx
{ lista: m(["Meu", 0.0], ["primeiro", 0.03], ["vídeo", 0.23]), ate: 0.57 }
```
Vão sozinhas para cima da cabeça, ou para o peito quando em cima já tem outra peça. `onde: "cima" | "peito"` força o lugar; `y` e `tam` só para corrigir.

## `LISTAS` — checklist de vidro
```tsx
{ itens: [{ txt: "cortando", a: 6.11, m: 6.29 }, { txt: "editar", a: 11.99, m: 12.17, tipo: "x" }], ate: 9.18 }
```
Cada item entra em `a` (cinza) e marca em `m`: `tipo` `"v"` (✓, padrão), `"x"` (✕ + risco no texto) ou `"nada"` (sem marca, para a resposta). Os itens empilham. `onde`, `y`, `cx`, `larg`, `alt`, `gap`, `tam` só para corrigir; `som: false` tira os efeitos.

## `FOTOS` — até 3 fotos em fila acima da cabeça, atrás da pessoa
```tsx
{ srcs: ["fotos/1.jpg", "fotos/2.jpg", "fotos/3.jpg"], em: 14.25, ate: 15.15 }
```
Arquivos em `projetos/<nome>/public/fotos/`. **Só material da pessoa**: fotos que ela mandou (`./editor preparar imagem <foto> projetos/<nome>/public/fotos/1.jpg --largura 720`) ou **quadros dos vídeos dela** (`./editor preparar quadro <video> projetos/<nome>/public/fotos/1.jpg --em 12.4`; vale o vídeo de apoio e o próprio `projetos/<nome>/public/video.mp4`). As palavrinhas da fala ficam logo embaixo das fotos com uma `SOLTAS` de `onde: "cima"`. `leque: true` deixa os cartões em leque 3D; `y`, `alt`, `larg` só para corrigir.

## `NOTIFICACAO` — o fim
```tsx
{ em: 22.59, titulo: "comenta “passo a passo”", sub: "Seu Nome · agora", avatar: "fotos/perfil.jpg", botao: { txt: "te mando no direct", em: 24.06 } }
```
Cartão branco com a foto redonda e a pílula na cor da paleta que estala em `botao.em`. `ate`, `onde`, `y` opcionais. **Toda edição fecha com ela.** Sem "comenta": `titulo` = o resumo ("40% off na decoração"), `sub` = quando/quem ("Semana da Black · Nome da Loja"), `botao.txt` = a ação ("Vem pra loja").
A foto (`avatar`): o rosto da pessoa tirado do próprio vídeo, `./editor preparar rosto projetos/<nome> projetos/<nome>/public/fotos/perfil.jpg --em 30.2` (um segundo em que ela olha para a câmera; abra a imagem para conferir), ou a foto que ela mandar. Sem `avatar`, aparece a inicial do nome.

## Cor
`"cor"` no `src/projeto.json`: `"limao"` (padrão), `"champanhe"`, `"dourado"` ou `"#RRGGBB"` (a paleta inteira sai dessa cor). Vale para o vídeo todo.
