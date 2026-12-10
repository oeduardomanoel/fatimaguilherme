# CELULAR.md — instruções para a IA (Editor no celular)

A pessoa mandou este zip pelo **Claude Code do app no celular**. A sessão roda numa máquina Linux na nuvem, não no aparelho dela. Ela não escolhe pasta nem vê arquivos ou terminal: só o chat. Fale em português simples, uma frase por etapa, e faça tudo sozinho.

Esta é a **versão celular** do Editor (menos de 30 MB). Diferenças da versão de computador:
- Os 198 efeitos sonoros vêm **já preparados** em `modelo/public/sons/` (MP3). A pasta `Editing SFX/` é criada a partir deles no passo 2. **Não rode `./editor sons todos`**: os projetos já nascem com os 198 prontos.
- As inspirações (`assets/Inspiracoes/`) vêm em JPG menor.
- Não existe painel de progresso nem Remotion Studio para ela abrir. Você mostra o resultado mandando o **arquivo MP4 no chat**.

Antes de começar, crie uma lista de tarefas com os passos abaixo e vá marcando.

## 1. Abrir o pacote
- Descompacte o zip **na pasta onde a sessão já começou** (`unzip -o <zip> -d .`) e rode tudo dali. Não crie outra pasta e não peça pasta nenhuma à pessoa.
- `chmod +x editor ferramentas/*.sh`
- Veja o que já existe na máquina: `uname -sm`, `node --version`, `python3 --version`, `ffmpeg -version | head -1`, `df -h .`.

## 2. Biblioteca de efeitos
```
mkdir -p "Editing SFX" && cp modelo/public/sons/*.mp3 "Editing SFX/"
```

## 3. Instalar
```
./editor instalar
```
Rode com tempo limite longo (30 min) e acompanhe. Ele instala dentro da pasta: Node.js, uv, Remotion, o navegador do Remotion, o modelo de transcrição e o recorte da pessoa.
- **Transcrição:** no celular use o modelo menor, que baixa mais rápido. Se o grande demorar ou falhar, rode `./editor transcrever --preparar --modelo small`.
- **Download bloqueado:** se algum download for recusado pela rede, use a ferramenta equivalente que já existe na máquina (node, python, ffmpeg, `pip install uv`), anote o que trocou e siga. Se nada baixar, diga à pessoa: "a execução de código do seu Claude está sem acesso à internet. Nas configurações do app, libere o acesso à rede da execução de código e me chame de novo."
- Se algo der ❌, veja `.claude/skills/editor/referencias/problemas.md`, corrija e rode de novo (o que já está pronto é pulado).

## 4. Cores da marca
Pergunte: "Quais são as cores da sua marca? Pode mandar o código (ex.: #D97757), o nome da cor ou um print da sua logo. Se não tiver, uso o verde-limão padrão."
Grave com `./editor marca "#COR1"` (ou `"#COR1" "#COR2"`). Sem marca: não rode nada.
**Pule** o `./editor progresso` (painel): no celular ninguém abre.

## 5. Testar
```
./editor testar
```
Precisa terminar em **"6 de 6 etapas ok · Tudo funcionando"**.

## 6. Repositórios de apoio (opcional)
`./editor repos` mostra quais dos 20 faltam. No celular **pergunte antes** e ofereça só os que o vídeo precisar (`./editor repos instalar <ids>`): os 20 juntos são 1,5 a 3 GB. O Editor edita normalmente sem eles.

## 7. Editar no celular
- O vídeo bruto chega como anexo do chat. Copie para `meus-videos/` e siga o fluxo normal da skill `editor`.
- **Prévia:** no lugar do Remotion Studio, renderize uma prévia rápida e mande o MP4 no chat. Peça os ajustes e só faça o render final depois do "ok".
- **Entrega:** mande o vídeo final no chat como arquivo. Se existir a pasta `/mnt/user-data/outputs/`, copie o MP4 para lá, porque é dela que o app oferece o download.
- **Anexo grande:** o app aceita arquivos de até uns 30 MB. Se o vídeo da pessoa não couber, peça para ela gravar em 1080p (não 4K) e mandar trechos mais curtos, ou mandar um link de download direto.

## 8. Encerrar
Resumo curto, um item por linha com ✅ ou ❌: Node, uv, Remotion, navegador do Remotion, transcrição, recorte, efeitos, cor da marca, teste. Depois diga:
- "Pronto. Me manda o seu vídeo aqui no chat e me diz o CTA, por exemplo: *edita esse vídeo. O CTA é comenta GUIA.*"
- "Se essa sessão for fechada, a máquina da nuvem pode ser apagada. Aí é só mandar o zip de novo numa sessão nova e pedir para instalar."
