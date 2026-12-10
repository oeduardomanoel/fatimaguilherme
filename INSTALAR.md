# INSTALAR.md — instruções para a IA (Claude Code)

Você vai instalar a **Editor** no computador desta pessoa. Ela não precisa saber nada de programação: faça tudo sozinho, explique cada etapa em uma frase simples em português e só peça algo a ela quando for indispensável.

**Tudo fica DENTRO desta pasta** (`.motor/` guarda Node, uv, Python e o modelo de transcrição; `node_modules/` o Remotion). Nada vai para a pasta do usuário, nada precisa de senha de administrador. Para desinstalar, basta apagar a pasta. Total para baixar: ~2,5 GB. Tempo: 10–25 min.

Antes de começar, crie uma lista de tarefas com os passos abaixo e vá marcando. Só duas coisas precisam da pessoa: as cores da marca (passo 3) e o "pode" para baixar os repositórios que faltarem (passo 5).

## Leia antes
- Rode tudo **na pasta onde está este arquivo**, pelo comando único `./editor …` (no Windows o Claude Code usa o Git Bash, onde `./editor` funciona; se estiver no PowerShell, use `.\editor.cmd …`).
- Comandos demorados (`instalar`, `testar`, `transcrever`, `previa`): rode em segundo plano ou com tempo limite longo (30 min) e acompanhe até terminar.
- Se algo falhar, veja `.claude/skills/editor/referencias/problemas.md`, corrija e rode `./editor instalar` de novo (o que já está pronto é pulado).
- Mac: se aparecer uma janela do sistema pedindo para instalar as "command line developer tools", peça para a pessoa clicar em **Cancel** e continue: o Editor não precisa delas (não espere essa instalação nem mande instalar).
- Não mova a pasta durante a instalação. Depois, pode mover (é só reabrir o Claude Code no lugar novo).

## 1. Preparar
- Mac: `chmod +x editor ferramentas/*.sh` (o arquivo baixado às vezes perde a permissão).
- Confira o sistema: `uname -s` (Darwin = Mac; MINGW/MSYS = Windows no Git Bash) e `uname -m`.

- **Editor antiga neste computador?** Veja se existe a pasta `~/.claude/skills/editor` (no Windows: `%USERPROFILE%\.claude\skills\editor`). Ela é a skill de um Editor antigo, tem o mesmo nome da skill desta e seria carregada no lugar dela. Se existir, **mova (não apague)** para dentro desta pasta e avise a pessoa em uma frase ("achei a skill de um Editor antigo e guardei em `.motor/antigas`"):
  ```
  mkdir -p .motor/antigas && mv ~/.claude/skills/editor ".motor/antigas/skill-editor-$(date +%Y%m%d-%H%M)"
  ```

## 2. Instalar (um comando faz tudo)
```
./editor instalar
```
Ele instala, nesta ordem e dentro da pasta: Node.js (`.motor/node`), uv (`.motor/bin`), o Remotion (`node_modules`), o navegador interno do Remotion, o modelo de transcrição (`.motor/modelos`, ~1,6 GB; se falhar ele tenta o menor) e o recorte da pessoa. No fim mostra ✅/❌ por item. Se algum ❌, leia a mensagem, corrija e rode de novo.

## 3. Cores da marca e painel de progresso
**Antes de ligar o painel, pergunte as cores da marca da pessoa** (é a única pergunta de gosto da instalação). Algo como:
"Antes de ligar o painel: quais são as cores da sua marca? Pode mandar o código (ex.: #D97757), o nome da cor ou um print da sua logo/perfil. Se não tiver, eu uso o verde-limão padrão."
- Código: use como veio. Nome de cor ou print: escolha o código #RRGGBB mais próximo e confirme com a pessoa em uma frase.
- Uma cor principal (a das barras do painel e da palavra gigante dos vídeos) e, se ela tiver, uma segunda.
- Grave com: `./editor marca "#COR1"` ou `./editor marca "#COR1" "#COR2"`. Isso já deixa o painel nessa cor, faz todo projeto novo nascer com a palavra gigante na cor da marca e anota no `CLAUDE.md`.
- Sem marca ("não tenho", "tanto faz"): não rode nada, fica o verde-limão padrão. Para trocar depois: `./editor marca "#…"` (ou `./editor marca padrao`).

Depois ligue o painel:
```
./editor progresso
```
Ele liga uma página só deste computador (http://127.0.0.1:8795) com cada etapa andando em barras. Abra esse endereço no navegador do app do Claude, ao lado do chat (se você tiver a ferramenta de navegador). Se não tiver, diga à pessoa: "aperte Cmd+Shift+B (Mac) ou Ctrl+Shift+B (Windows) e escolha **Painel de progresso**" (no terminal: `./editor progresso --navegador` abre no navegador do computador). Se o painel não abrir, siga normal: ele é só para olhar.

## 4. Testar
```
./editor testar
```
Em segundo plano (uns 2 min). Ele cria um vídeo de teste **sem pessoa nenhuma** (fundo claro e um tom de áudio), roda de verdade a transcrição, o corte, o recorte, uma edição curta e a prévia com som, mostra ✅/❌ por etapa e apaga o projeto de teste no fim. Precisa terminar em **"6 de 6 etapas ok · Tudo funcionando"**. A transcrição pode inventar uma frase (o vídeo não tem fala): é normal. Se algo der ❌, o projeto de teste fica em `projetos/teste-da-editor` para ver o que houve (veja `.claude/skills/editor/referencias/problemas.md`); corrija e rode `./editor testar` de novo.

## 5. Os 20 repositórios de apoio
O Editor usa 20 repositórios abertos (Remotion, three.js, partículas, transições, física, áudio…; lista em `repos/catalogo.json`) como consulta para criar efeitos melhores. Eles ficam em `repos/`, dentro desta pasta, e não entram nos projetos de vídeo.
```
./editor repos
```
Ele mostra ✅ os que já estão aqui, 📁 os que já estão em outra pasta do computador (outra instalação do Editor: dá para copiar sem baixar) e ⬜ os que faltam.
- Terminou com **"TODOS OS 20 ESTÃO AQUI"**: só avise e siga.
- **Se faltar algum, peça para a pessoa antes de instalar**, dizendo quantos faltam, para que servem em uma frase e o tamanho/tempo que ele mostrou. Por exemplo: "Faltam 20 dos 20 repositórios de apoio: são bibliotecas abertas de animação, 3D, partículas e transições que eu consulto para fazer efeitos melhores. São uns 1,5 a 3 GB e 10 a 30 min de download. Posso instalar?"
- Com o "pode": `./editor repos instalar` em segundo plano (tempo limite longo, 40 min) e acompanhe até terminar. O andamento aparece no painel de progresso. Se faltar algum no fim, rode de novo (o que já está pronto é pulado).
- Se a pessoa não quiser agora: siga sem eles (o Editor edita normalmente) e avise que dá para instalar depois pedindo "instala os repositórios de apoio".

## 6. Anotar e encerrar
No `CLAUDE.md` desta pasta, preencha "Este computador" (sistema, processador, pasta, modelo de transcrição, cor da marca e repositórios: quantos de 20). Não mude as outras preferências do estilo padrão (projeto de outra paleta troca a cor só no próprio projeto).
Termine com um resumo curto, um item por linha com ✅ ou ❌: Node, uv, Remotion, navegador do Remotion, transcrição, recorte, cor da marca, repositórios de apoio, teste. Depois diga:
- "Tudo ficou dentro da pasta **<caminho>**. Para editar, abra o Claude Code nessa pasta."
- "Coloque o seu vídeo em `meus-videos` e me peça, por exemplo: *edita o vídeo X. O CTA é comenta GUIA.*"
- "Enquanto eu edito, o andamento aparece no painel de progresso."
