# Problemas comuns

| Sintoma | O que fazer |
|---|---|
| `./editor: Permission denied` (Mac) | `chmod +x editor ferramentas/*.sh` e rode de novo. |
| `node`/`uv`/`npx` "não encontrado" | Sempre rode pelo `./editor …` (ele aponta para `.motor/`). Se `.motor/` não existe ou falta algo: `./editor instalar`. |
| Mac: janela "The install_name_tool command requires the command line developer tools" | Não é erro e o Editor não precisa disso: peça para a pessoa clicar em **Cancel** (em todas as janelas iguais, se houver várias) e siga. O `./editor instalar` cria um substituto em `.motor/bin` que evita a janela; se ela ainda aparecer, a instalação é de uma versão antiga: rode `./editor instalar` de novo. Não mande instalar as ferramentas da Apple. |
| Recorte: `ValueError: not enough values to unpack` em `matplotlib/font_manager.py` (Mac) | O macOS devolveu a lista de fontes vazia e o matplotlib (que o MediaPipe importa sem usar) quebra. O `ferramentas/recortar_pessoa.py` atual carrega o MediaPipe sem o matplotlib (`carregar_mediapipe`); se o arquivo for de uma versão antiga, troque pelo da versão nova do Editor. Não mexa nas fontes do sistema. |
| Windows: `./editor` não roda | O Claude Code no Windows usa o Git Bash: `./editor …` funciona nele. No PowerShell: `.\editor.cmd …`. |
| `Cannot find module 'remotion'` | `./editor instalar` (instala o Remotion em `node_modules/` do Editor). Os projetos precisam estar dentro de `projetos/`. |
| Erro de navegador no render/quadros | `./editor npx remotion browser ensure`. Se a rede bloquear: `export CAPSULA_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"` antes do comando (Windows: `C:\Program Files\Google\Chrome\Application\chrome.exe`). |
| `checar` diz "efeito X não existe" / "não veio da pasta Editing SFX" / "sem recorte" | Veja o nome certo em `./editor sons lista` (os 198 já vêm preparados em cada projeto). Arquivo novo que a pessoa pôs na `Editing SFX`: `./editor sons usar projetos/<nome> "<arquivo ou busca>" <nome-curto>`. Sem recorte ou sem medida da cabeça: `./editor recortar projetos/<nome>`. |
| `sons usar` diz "não está na pasta Editing SFX" | A Editor só usa efeitos de lá: copie o arquivo para `Editing SFX/` (pode ser numa subpasta) e prepare de novo. |
| Não acha o arquivo da biblioteca (acento, espaço, maiúscula) | Passe só parte do nome, sem acento: `./editor sons usar <projeto> "swoosh 03" swoosh-curto`. Para ver o caminho exato: `./editor biblioteca achar "<busca>"`. |
| Busca acha mais de um arquivo | Ele lista os candidatos: use mais uma palavra do nome ou o caminho entre aspas. |
| Efeito da biblioteca com vários sons dentro (arquivo longo) | `./editor sons usar … --de 2.1 --ate 3.0` (só aquele pedaço) ou `max={…}` no `<Som>`. |
| Efeito da biblioteca alto/baixo demais | `db` no `<Som>`; se o tipo foi adivinhado errado, prepare de novo com `--tipo …` (o volume padrão muda). |
| Pessoa quer música | A Editor não põe música (só voz e efeitos). Ela escolhe a música dentro do app na hora de postar. |
| `./editor checar` mostra erro | Leia a linha indicada no `src/Video.tsx` e corrija. Erro apontando para `src/motor/…` quase sempre é uso errado de uma peça no `Video.tsx` (prop faltando/tipo errado): não edite a biblioteca. |
| Studio não abre / porta ocupada | `PORTA=3001 ./editor studio <nome>`. |
| Vídeo preto no Studio | O navegador não toca aquele formato: rode `./editor cortar montar … --sem-corte` de novo (gera H.264) ou abra o Studio no Chrome/Safari. |
| Palavra "atrás da cabeça" fica na frente | Falta recorte naquele trecho: `./editor recortar projetos/<nome>` (o vídeo inteiro). Confira `src/mascaras.json`. |
| "Fantasma" da cabeça no recorte, ou peças fora do lugar | O vídeo foi montado de novo depois do recorte: rode `./editor recortar projetos/<nome>` de novo (a medida da cabeça também muda). |
| Texto na frente do rosto, cortado na borda ou fora da área segura | Confira na composição `Edicao-com-guia`. Palavra gigante grande demais: `tam` menor; peça no lugar errado: `onde: "cima"` ou `"peito"` (listas, soltas, notificação), ou `y`. Zoom alto demais naquele plano: diminua o `zoom` do `plano`. |
| Efeito fora do tempo ou que não combina | Os automáticos seguem o `em` de cada peça: corrija o `em`. Trocar um automático: `som: "outro-nome"` na peça (ou `som: false` para nenhum). `<Som>` manual alinha pelo pico do som em `em`. |
| Efeito alto demais / cobrindo a fala | `db={-4}` no `<Som>` manual; num automático, troque por outro com `som: "…"` ou tire com `som: false`. |
| Corte comendo começo/fim de palavra | Ajuste o trecho no `cortes.json` (±0,1 s) e rode `montar` de novo. Ritmo mais calmo: `analisar … --pausa 0.5`. |
| Cores lavadas | Vídeo gravado em HDR: desligue "Vídeo HDR" na câmera para os próximos (não corrigimos cor). |
| Download do modelo de transcrição lento | `./editor transcrever --preparar --modelo small` (menor). |
| Mac: "não é possível abrir o Renderizar.command" | Botão direito → Abrir. Ou `chmod +x projetos/<nome>/Renderizar.command`. |
| Render para no meio ("SIGKILL", memória) | Feche outros programas e rode de novo; em 8 GB use `--qualidade alta` ou `--resolucao 1080`. |
| Disco cheio, Editor pesada | `./editor limpar` mostra quanto dá para liberar dos vídeos já renderizados; `--sim` apaga (só com o "pode"). Passo 10 da skill. |
| Painel de progresso não abre | É só para olhar: a edição segue normal. `./editor progresso` liga de novo (porta ocupada: `CAPSULA_PORTA_PAINEL=8796 ./editor progresso`). Desligar de vez: `CAPSULA_SEM_PAINEL=1`. |
| Render mostra "o trecho … caiu / ficou parado: refazendo só ele" | Normal: o navegador interno caiu (acontece em 4K ou com o computador ocupado) e o render refez só aquele bloco, sozinho. Não interrompa. Se cair muitas vezes: feche outros programas (navegador com muitas abas, outros Studios) ou use `--resolucao 1080`. |
| Não dá para mover, renomear ou apagar a pasta do Editor (Windows: "arquivo em uso") | O painel de progresso ou o Studio ainda estão ligados dentro dela. Feche a aba do painel e do Studio, espere o painel desligar (20 min parado) ou feche o terminal/app do Claude, e tente de novo. |
| "Não gostei de um som" / som estranho num momento | `./editor sons onde <nome> <segundo>` mostra o nome do efeito; troque com `som: "outro"` na peça ou tire com `som: false` (`pedidos.md`). |
