# Pedidos comuns (e onde mexer no `src/Video.tsx`)

| A pessoa pede | Faça |
|---|---|
| "troca essa palavra grande" | `palavra` daquela linha em `ATRAS` (e o `em` = começo da nova palavra falada) |
| "palavra grande maior/menor" | `tam` naquela palavra (o tamanho sai sozinho pelo comprimento: até 260 atrás, até 175 em contorno) |
| "a palavra está cobrindo meu rosto" / "está escondida atrás da cabeça" | `y` naquela palavra (menor = sobe) ou `zoom` menor no `plano` daquele trecho |
| "mais zoom aqui" / "menos zoom" | o `zoom` do `plano` daquele tempo (1,0 aberto · 1,1 médio · 1,36 fechado) |
| "mais rápido / mais dinâmico" | mais `planos` (dividir frases longas), mais palavras `forte`, cortar mais pausas (`cortar analisar … --pausa 0.25`) |
| "mais calmo" | menos planos, `push` menor, menos `forte` e `raios` |
| "tira o tremido" | `forte: false` naquela palavra (ou apague a `batida`) |
| "tira esse raio / esse pisca" | apague o `raios` / `pisca: false` |
| "troca a cor" / "esse projeto é de outra marca" | `cor` no `src/projeto.json` daquele projeto: `"limao"`, `"champanhe"`, `"dourado"` ou `"#RRGGBB"` |
| "põe uma lista aqui" | uma linha em `LISTAS` com os itens no tempo da fala (`pecas.md`) |
| "põe minhas fotos" | as fotos em `public/fotos/` + uma linha em `FOTOS` (só fotos dela) |
| "muda a palavra do comentário" | `titulo` da `NOTIFICACAO` + as palavrinhas do fim em `SOLTAS` |
| "não gostei do som quando eu falo X" / "teve um som estranho ali" | `./editor sons onde <nome> <segundo>` mostra o nome de cada efeito daquele momento (automático ou à mão). Automático: `som: "outro-nome"` na peça daquele tempo, ou `som: false`. À mão: troque ou apague o `<Som>`. Diga à pessoa qual era o som e o que pôs no lugar |
| "troca esse efeito" / "usa o som X" | `som: "nome"` na peça (automático) ou `nome` do `<Som>` (manual); nomes em `./editor sons lista` |
| "tira esse efeito" | `som: false` na peça, ou apague o `<Som>` |
| "o efeito X está alto" | `db={-4}` no `<Som>` (ou troque por outro mais suave) |
| "põe um som de risada / suspense / erro…" | `<Som nome="…" em={…} />` no `som` (nomes por assunto em `./editor sons lista`) |
| "põe música" | o Editor não põe música: ela escolhe no app na hora de postar |
| "o texto saiu da tela / está em cima dos botões" | confira na `Edicao-com-guia`; `onde: "cima"`/`"peito"` ou `y` na peça |
