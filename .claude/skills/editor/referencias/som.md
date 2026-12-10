# Som

O som do vídeo = **a voz** (`public/voz.wav`, já cortada e no volume certo) + **efeitos da `Editing SFX`**. **Sem música.** No render, o som é masterizado sozinho (−14 LUFS, picos até −1,5 dB, padrão do Instagram). Se a pessoa quiser música, ela escolhe no app na hora de postar.

## De onde vêm os efeitos
- **Só da pasta `Editing SFX/`** (198 efeitos, com subpastas). Nenhum efeito de fora dela, nem como alternativa.
- Os 198 já vêm **preparados em cada projeto novo** (`public/sons/`, volume normalizado por tipo), cada um com um **papel** (o acontecimento em que ele entra sozinho) e um **assunto**. Para ver: `./editor sons lista` (ou `./editor sons lista --tag meme`).
- Os originais da `Editing SFX/` nunca mudam. Se a pessoa puser um arquivo novo lá: `./editor sons usar projetos/<nome> "<arquivo ou busca>" <nome-curto>` (um pedaço de um arquivo longo: `--de 3.2 --ate 4.0`).

## Os automáticos (você não precisa escrever)
A `<Edicao>` põe **um efeito em cada acontecimento**, sorteando entre **todos** os efeitos daquele papel, sem repetir o anterior (a ordem muda de vídeo para vídeo):
| acontecimento | papel |
|---|---|
| começo do vídeo | `abre` |
| troca de plano (chicote) | `chicote` |
| palavra gigante entrando | `entra` — ou o som do assunto: dinheiro (R$, pix, preço…), tempo (horas, noite, anos…), acerto ("pronto", "feito"), ideia |
| palavra `forte` | `impacto` |
| raio | `brilho` |
| item da lista marcando ✓ / ✕ | `marca` / `risco` |
| cada foto | `foto` |
| notificação / pílula | `notificacao` / `botao` |

Para trocar um automático: `som: "outro-nome"` na própria peça (no `plano`, na palavra, na lista…); para tirar: `som: false`.
Para saber **qual efeito caiu em qual momento** (o sorteio muda de vídeo para vídeo): `./editor sons onde <nome>` ou `./editor sons onde <nome> <segundo>`.
Cada automático toca só o começo (o corte nunca cai antes do pico do som), então a cauda longa de um boom não "atrasa".

## Os especiais (você escolhe)
Momentos que pedem um som próprio, ligados ao que a pessoa diz ou faz: piada (`meme`), suspense, erro, festa, dinheiro entrando, digitação, algo ligando/desligando, glitch, papel. Use **poucos** (0–3 por vídeo), só onde a fala pede de forma óbvia, e nunca em cima de uma palavra `forte` nem nos 0,6 s depois dela (ali já tocam impacto, raio e chicote). Som de desenho ou meme (`toong`, `cartoon-boing`, `vine-boom`…) só em vídeo de humor. Na dúvida, não ponha:
```tsx
som={<>
  <Som nome="kids-cheering" em={21.3} />            {/* o pico do som cai em `em` */}
  <Som nome="boom-big" em={4.6} max={0.45} />       {/* corta a cauda longa: vira só a batida */}
  <Som nome="sudden-suspense" em={8.2} db={-4} />   {/* db: −6 = metade */}
  <Digitacao de={2.9} ate={3.5} />                  {/* teclas sendo digitadas */}
</>}
```
Os nomes estão em `./editor sons lista` (por assunto, com a duração). Arquivo longo (5 s ou mais) quase sempre precisa de `max`.

## Regras
- Um efeito por acontecimento; nada em cima de uma palavra importante (coloque na pausa ou baixe o `db`).
- Varie: o `checar` avisa efeito repetido demais.
- Confira o fim da `./editor previa`: ela diz quantos efeitos se destacam e quantos dB eles ficam abaixo da voz (no Editor, sem música, o normal é 15 a 35 dB: **não aumente os efeitos por causa desse número**; só menos de 8 é problema). "SEM efeitos" = o som não entrou (erro).
