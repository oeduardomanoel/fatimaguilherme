# Editor · @eduardosantos.ia — edição de vídeo com IA

Esta pasta é a **Editor**: um kit para editar vídeos verticais (Reels, TikTok, Shorts) de pessoa falando para a câmera,
no estilo **Dynamic Word** (palavras que entram uma por uma e a palavra-chave gigante atrás da cabeça), só com a voz e
efeitos sonoros (sem música), renderizando em até 4K no computador.

- **Versão celular**: este pacote veio pelo Claude Code do app no celular (sessão na nuvem, sem pasta para escolher). Instale pelo `CELULAR.md` (não pelo `INSTALAR.md`). No celular não há painel de progresso nem Remotion Studio: mostre cada prévia e o vídeo final como arquivo MP4 no chat, e onde as regras abaixo falam em painel ou Studio, faça isso no lugar.
- Para editar, cortar, pôr efeitos ou renderizar: use a skill **editor** DESTA pasta (`.claude/skills/editor/SKILL.md`). Leia também as duas edições de exemplo em `.claude/skills/editor/referencias/` (`exemplo-meio-corpo-Video.tsx` e `exemplo-Video.tsx`; só o código: nenhum vídeo de exemplo vem no Editor).
- **Skill antiga**: se a skill `editor` que carregar vier de FORA desta pasta (por exemplo `~/.claude/skills/editor`; ela fala em `npm run`, `~/Editor`, "5 estilos"), é de um Editor antigo: não siga, leia e siga o `.claude/skills/editor/SKILL.md` desta pasta.
- **Toda edição sai com o kit completo do estilo**: palavra gigante atrás da cabeça, palavra em contorno no peito, fila de 3 fotos acima da cabeça, lista ✓/✕, palavras fortes com raios e notificação + pílula no fim. O `./editor checar` mostra o que falta ("FALTANDO DO ESTILO"): complete antes de mostrar a edição.
- **Painel de progresso** (barras com cada etapa andando, para a pessoa ver que nada travou): antes de uma etapa demorada (transcrever, cortar montar, recortar, quadros, prévia, render, `testar`), rode `./editor progresso` e abra o endereço que ele mostra (http://127.0.0.1:8795) no navegador do app do Claude, ao lado do chat (se você tiver a ferramenta de navegador; senão, diga à pessoa: Cmd+Shift+B no Mac, Ctrl+Shift+B no Windows, e escolher "Painel de progresso"; ou `./editor progresso --navegador`). As ferramentas marcam o andamento sozinhas; marque só a sua parte: `./editor progresso <projeto> montar` ao começar a escrever a edição e `… montar feito` ao terminar. Vários vídeos: `./editor progresso lote edicao <p1> <p2> …` antes. Se o painel falhar, siga normal (o andamento continua no chat).
- Se ainda não foi instalada (não existe a pasta `.motor/`): siga o `INSTALAR.md`.
- **Repositórios de apoio** (`repos/`, 20 no `repos/catalogo.json`): `./editor repos` mostra quais faltam. Se faltar algum e a pessoa pedir, ou antes de um efeito que dependa deles, pergunte antes de baixar (`./editor repos instalar`, uns 1,5 a 3 GB).
- **Cores da marca**: `./editor marca` mostra; `./editor marca "#RRGGBB"` troca (painel e vídeos novos).
- Comando único: `./editor <comando>` (no PowerShell: `.\editor.cmd <comando>`). `./editor ajuda` lista tudo.
- **Tudo fica dentro desta pasta** (ferramentas em `.motor/`, vídeos prontos em `prontos/`). Não instale nada fora dela.
- **Som**: os efeitos ficam em `Editing SFX/` (198, com subpastas) e são a **única** fonte de efeitos; cada projeto já nasce com os 198 preparados. Sem música. Regras em `.claude/skills/editor/referencias/som.md`.

## Regras
- Nunca mexer na cor do vídeo da pessoa.
- Tudo em português do Brasil, explicando em frases simples.
- Mostrar o painel de quadros e o Remotion Studio e pedir aprovação antes do render final.
- Avisar o custo antes de usar qualquer serviço pago.
- Não apagar vídeos da pessoa. (O modo limpeza, `./editor limpar`, só apaga cópias de trabalho que dão para refazer, e só depois do "pode": veja o passo 10 da skill.)
- Render final: dois cliques no `Renderizar` do projeto (o vídeo vai para `prontos/`).
- Efeitos SÓ da `Editing SFX` (nenhum outro, nem como alternativa), variados e sem cobrir a fala; nunca alterar os originais.

## Estilo padrão
Vale para todo projeto, a não ser que quem pediu o vídeo diga outra coisa (o pedido da pessoa sempre prevalece).
Na instalação, só a cor da marca é perguntada (`./editor marca`, que grava a cor abaixo e a do painel); o resto do padrão já está aqui. Projeto com outra marca: troque SÓ naquele projeto,
no `cor` de `projetos/<nome>/src/projeto.json`. Não mude este padrão por causa de um projeto.
(atualize esta lista quando ficar claro um gosto novo que deva valer para todos os vídeos)
- Cor da palavra gigante: `"limao"` (verde-limão claro). Outras prontas: `"champanhe"`, `"dourado"`; ou a cor da marca em `"#RRGGBB"`.
- Fonte única: Inter. Palavrinhas brancas, palavra gigante na cor, segunda palavra em contorno.
- Um plano por frase, chicote em toda troca, push-in lento; tremida só nas palavras fortes.
- A palavra gigante ATRÁS da cabeça; nada na frente do rosto; tudo dentro da área segura do Reels.
- Em todo vídeo: palavras em contorno no peito (a frase que continua) e pelo menos uma fila de 3 fotos entrando acima da cabeça quando a pessoa cita coisas. São o diferencial do estilo.
- Nome e @ da pessoa (o `sub` da notificação do fim): pergunte se não souber. Foto da notificação: o rosto dela tirado do próprio vídeo (`./editor preparar rosto`) ou a foto que ela mandar.
- Todo vídeo fecha com a notificação + pílula, mesmo sem "comenta" (aí é o resumo da oferta/ideia + a ação).
- Palavra do CTA ("comenta …"): muda a cada vídeo; pergunte qual é.
- Nunca quadro congelado nem câmera lenta com a pessoa na tela (parece que o vídeo travou): pausa = cortar.
- Nada de emoji, selos, estrelinhas, crachás ou ícones soltos (deixa com cara de IA). O motion sai da fala.
- Os vídeos costumam chegar com os cortes grandes já feitos: mostre o resumo do `cortar analisar` e só tire o que for respiro/pausa (na dúvida, `--sem-corte`).
- Efeitos sonoros são a parte mais importante do som: confira sempre o fim da prévia (efeitos aparecendo; "SEM efeitos" = erro).
- Render final: igual à gravação, qualidade máxima (o padrão do `render.json`). Só depois da aprovação no Remotion Studio.
- Outras: —

## Este computador
(preenchido na instalação)
- Sistema: Linux x86_64 (sessão do Claude Code na nuvem; a máquina pode ser apagada ao fechar a sessão)
- Processador: Intel Xeon 2.10GHz, 4 núcleos
- Instalado em: /home/user/fatimaguilherme
- Modelo de transcrição: turbo
- Cor da marca: padrão (verde-limão)
- Repositórios de apoio (repos/): 0 de 20 (opcionais, instalar só se pedir)
- Obs.: nessa máquina o recorte precisou de `apt-get install -y libegl1 libgles2` (faltava libEGL.so.1).
