# Render (o vídeo final)

## Como a pessoa renderiza
1. Grave as escolhas em `projetos/<nome>/trabalho/render.json`:
```json
{ "resolucao": "auto", "fps": "auto", "qualidade": "maxima" }
```
2. Ela dá **dois cliques** em `projetos/<nome>/Renderizar.command` (Mac) ou `Renderizar.bat` (Windows). Abre um terminal, renderiza, masteriza o som e no fim mostra o arquivo em `prontos/<nome>_<resolução><fps>.mp4` (dentro da pasta do Editor).
   - O arquivo de dois cliques é criado pelo próprio Editor no computador da pessoa (por isso o Mac não bloqueia). Se sumir: `./editor novo <nome> "<video>"` recria sem apagar nada.
   - No Mac, o computador não dorme durante o render (mas fechar a tampa trava: deixe aberto e na tomada).
3. Daqui da conversa (em segundo plano, tempo limite longo): `./editor render <nome>` · prévia leve 720p para conferir com som: `./editor previa <nome>` (vai para `trabalho/previa.mp4`) · só um trecho: `./editor render <nome> --de 0 --ate 4 --saida trabalho/trecho.mp4`.

## Opções
| opção | valores | padrão |
|---|---|---|
| resolução | `auto`, `720`, `1080`, `1440`, `4k` | `auto` = igual à gravação |
| fps | `auto`, `24`, `25`, `30`, `50`, `60` | `auto` = igual à gravação |
| qualidade | `maxima` (quadros PNG, CRF 12–14, AAC 320k) · `alta` (JPEG, CRF 18) · `leve` (720p, só para conferir) | `maxima` |

Forçar 4K num vídeo gravado em 1080p deixa os textos mais nítidos, mas a imagem da câmera não melhora e o arquivo fica ~4× maior: avise.

## Tempo esperado (vídeo de 30 s gravado a 60 quadros por segundo; a 30 qps, mais ou menos a metade)
| computador | 1080p | 4K |
|---|---|---|
| Mac com chip M | 3–5 min | 15–20 min |
| PC bom (8+ núcleos) | 5–8 min | 25–40 min |
| notebook simples | 10–20 min | 1 h ou mais |

Medido num Mac M5 de 16 GB: 25 s em 1080p60 = 3 min 16 s; 12 s em 4K60 = 6 min 28 s (os outros são estimativa). Diga o tempo à pessoa ANTES do render 4K; se ela tiver pressa ou o computador for simples, sugira 1080p (`"resolucao": "1080"`), que no celular quase não se nota.

## O render se recupera sozinho
O vídeo é desenhado em blocos de alguns segundos. Se o navegador interno cair ou travar (acontece em 4K ou com o computador ocupado), aparece `o trecho … caiu: refazendo só ele` e o render segue: **não interrompa**. O som é montado inteiro no fim (sem emenda). Se cair muitas vezes, ele para com uma mensagem: feche outros programas e rode de novo, ou use 1080p.

## Conferir o vídeo final
`./editor painel video "prontos/<arquivo>.mp4" projetos/<nome>/trabalho/final.jpg` e olhe o painel.
