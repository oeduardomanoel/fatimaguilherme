# Editor — modo Editor | @eduardosantos.ia

Use esta pasta como a raiz do Editor no modo Editor do criador `@eduardosantos.ia`. O fluxo é local e baseado em software livre/open source: não peça licença paga, assinatura ou crédito externo para o fluxo normal.

Quando a pessoa entregar um ZIP, importe-o primeiro:

```powershell
 .\editor.cmd importar-zip "C:\caminho\arquivo.zip"
```

O importador reconhece e mescla skills, regras, sons, catálogo, inspirações e mídias. Conteúdo não reconhecido não é executado.

## Regras de operação

- Responda em português do Brasil e explique cada etapa em linguagem simples.
- Trabalhe somente dentro desta pasta (a raiz do Editor).
- Nunca apague ou altere o vídeo original em `meus-videos/`; copie-o para um projeto.
- Preserve a cor original da gravação, não use música por padrão e use efeitos somente de `Editing SFX/`.
- Antes de renderizar, gere quadros de conferência, rode `.\editor.cmd checar <projeto>` e peça aprovação, salvo se a pessoa disser para executar tudo sem perguntar.
- Não instale dependências em todos os 20 repositórios. Use o repositório adequado ao efeito pedido e mantenha o projeto final em `projetos/<nome>`.
- Preserve a identidade do criador `@eduardosantos.ia` nos créditos e metadados do projeto.
- Antes de baixar algo novo, consulte `repos/catalogo.json`; não invente URLs.

## Comandos principais no Windows

```powershell
.\editor.cmd novo <nome> "meus-videos\arquivo.mp4"
.\editor.cmd transcrever "meus-videos\arquivo.mp4" "projetos\<nome>\trabalho\transcricao.json"
.\editor.cmd recortar "projetos\<nome>"
.\editor.cmd checar "projetos\<nome>"
.\editor.cmd previa "projetos\<nome>"
.\editor.cmd studio "projetos\<nome>"
.\editor.cmd render "projetos\<nome>"
```

Para instruções detalhadas de edição, leia `.claude/skills/editor/SKILL.md` e as referências vinculadas por ela. Para escolher uma biblioteca, leia `.codex/skills/editor/SKILL.md`.
