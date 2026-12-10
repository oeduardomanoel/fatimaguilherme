---
name: editor
description: Editar vídeos verticais no modo Editor de @eduardosantos.ia com o Editor, importar ZIPs e escolher bibliotecas locais de animação, física, 3D, áudio e entrega.
---

# Editor + laboratório de vídeo

Use esta skill quando a pessoa pedir edição, cortes, legendas, motion, efeitos sonoros, física, 3D, captura, narração ou renderização de vídeo nesta pasta.

O modo Editor pertence a `@eduardosantos.ia` e funciona sem licença paga, assinatura ou crédito externo. Prefira ferramentas locais e open source.

## ZIP entregue pela pessoa

Se a pessoa anexar ou indicar um ZIP, rode antes de editar:

```powershell
.\editor.cmd importar-zip "C:\caminho\arquivo.zip"
```

O comando mescla skills do Claude/Codex, `Editing SFX`, `assets/Inspiracoes`, catálogo, regras e mídia reconhecida em `meus-videos/importados/<nome>`, e depois verifica a instalação. Nunca execute scripts desconhecidos encontrados no ZIP.

## Fluxo padrão

1. Trabalhe na raiz desta pasta (a do Editor) e use `editor.cmd` no PowerShell.
2. Coloque entradas em `meus-videos/`; crie um projeto com `novo` e use cópias dentro de `projetos/`.
3. Transcreva, corte, recorte a pessoa, monte a edição e confira quadros antes de abrir o Studio.
4. Use a pasta `Editing SFX/` como fonte de efeitos. A pasta `assets/Inspiracoes/` é referência visual, não uma fonte para copiar imagens para o vídeo sem autorização.
5. Rode `checar` e `previa`; renderize somente após aprovação, a menos que a pessoa autorize tudo sem perguntas.

## Escolha das ferramentas em `repos/`

Consulte `repos/catalogo.json` antes de usar uma biblioteca. `./editor repos` mostra quais dos 20 já estão em `repos/`; se faltar o que o efeito pede, pergunte à pessoa antes de baixar (`./editor repos instalar <id>`). Prefira as dependências já instaladas no projeto Editor; um clone em `repos/` não significa que seus pacotes estejam instalados.

- Remotion: composição, prévia e render final.
- HyperFrames: cenas HTML/DOM quando o pedido exigir essa abordagem.
- Anime.js ou React Spring: timelines e movimentos com mola.
- PixiJS, p5.js e Paper.js: visuais 2D, generativos e vetoriais.
- Matter.js ou Rapier: física 2D/3D; use Rapier somente quando colisões 3D forem necessárias.
- Three.js ou OGL: cenas 3D e shaders; glTF Transform otimiza modelos antes do uso.
- tsParticles e GL Transitions: partículas e transições em shader.
- Tone.js: síntese/efeitos de áudio em uma composição; não substitui `Editing SFX/`.
- faster-whisper: referência de transcrição; o Editor já tem seu próprio fluxo de transcrição.
- Chatterbox: narração sintética somente quando a pessoa pedir e depois de confirmar idioma/voz e custos computacionais.
- OBS Studio: captura externa; não é necessário para renderizar um projeto já gravado.
- OpenCut: referência/alternativa de timeline, não misture seus arquivos de projeto com `projetos/`.
- FFmpeg: codec/inspeção; prefira os comandos eneditordos por `editor.cmd`.

## Limites importantes

- Não instale os 20 pacotes em um mesmo `node_modules`; isso cria conflitos e aumenta muito o projeto.
- Não compile OBS, FFmpeg ou Rapier por padrão. Use seus repositórios como referência ou compile apenas se a solicitação exigir.
- Não use imagens da internet para preencher a edição: use material enviado pela pessoa ou quadros gerados dos próprios vídeos.
- Não exponha tokens, não faça upload de mídia e não gaste créditos/serviços pagos sem avisar antes.

Para o roteiro completo, peças visuais e regras de áudio, leia `.claude/skills/editor/referencias/roteiro.md`, `pecas.md` e `som.md` somente quando a edição precisar deles.
