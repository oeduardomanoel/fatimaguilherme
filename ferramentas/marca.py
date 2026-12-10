# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = []
# ///
"""As cores da marca da pessoa: valem para o painel de progresso e para os vídeos novos.

  ./editor marca                         → mostra as cores salvas
  ./editor marca "#D97757"               → cor principal (a palavra gigante dos vídeos e as barras do painel)
  ./editor marca "#D97757" "#FFFFFF"     → principal + segunda cor (fica anotada; o painel usa no detalhe)
  ./editor marca padrao                  → volta para o verde-limão padrão do Editor

Grava em ferramentas/marca.json, troca o "cor" do modelo (modelo/src/projeto.json: todo projeto novo nasce com a
cor da marca) e a linha "Cor da palavra gigante" do CLAUDE.md. Projetos que já existem não mudam.
"""
import json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ARQ = os.path.join(AQUI, "marca.json")
MODELO = os.path.join(RAIZ, "modelo", "src", "projeto.json")
CLAUDE = os.path.join(RAIZ, "CLAUDE.md")
LINHA = "- Cor da palavra gigante:"
PADRAO = '- Cor da palavra gigante: `"limao"` (verde-limão claro). Outras prontas: `"champanhe"`, `"dourado"`; ou a cor da marca em `"#RRGGBB"`.'


def hexa(c):
    c = c.strip()
    if re.fullmatch(r"#?[0-9a-fA-F]{6}", c):
        return "#" + c.lstrip("#").upper()
    if re.fullmatch(r"#?[0-9a-fA-F]{3}", c):
        c = c.lstrip("#")
        return "#" + "".join(x * 2 for x in c).upper()
    sys.exit(f'erro: "{c}" não é uma cor em código (#RRGGBB). Ex.: ./editor marca "#D97757". '
             "Se a pessoa disse o nome da cor, converta para o código antes.")


def trocar_cor_modelo(cor):
    try:
        with open(MODELO, encoding="utf8") as f:
            txt = f.read()
    except FileNotFoundError:
        return False
    novo, n = re.subn(r'("cor"\s*:\s*)"[^"]*"', lambda m: f'{m.group(1)}"{cor}"', txt, count=1)
    if n:
        with open(MODELO, "w", encoding="utf8") as f:
            f.write(novo)
    return bool(n)


def trocar_linha_claude(linha):
    try:
        with open(CLAUDE, encoding="utf8") as f:
            linhas = f.read().split("\n")
    except FileNotFoundError:
        return False
    for i, l in enumerate(linhas):
        if l.startswith(LINHA):
            linhas[i] = linha
            with open(CLAUDE, "w", encoding="utf8") as f:
                f.write("\n".join(linhas))
            return True
    return False


def mostrar():
    try:
        with open(ARQ, encoding="utf8") as f:
            m = json.load(f)
        print(f"cor da marca: {m['cor']}" + (f" · segunda cor: {m['cor2']}" if m.get("cor2") else ""))
    except FileNotFoundError:
        print('sem cor da marca salva: o painel e os vídeos usam o verde-limão padrão ("limao").')


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        mostrar()
        sys.exit(0)
    if args[0] in ("padrao", "padrão", "limao"):
        if os.path.exists(ARQ):
            os.remove(ARQ)
        trocar_cor_modelo("limao")
        trocar_linha_claude(PADRAO)
        print("pronto: voltou para o verde-limão padrão (painel e vídeos novos).")
        sys.exit(0)
    cor = hexa(args[0])
    cor2 = hexa(args[1]) if len(args) > 1 else None
    dados = {"cor": cor, "atualizado": time.strftime("%Y-%m-%d %H:%M")}
    if cor2:
        dados["cor2"] = cor2
    with open(ARQ, "w", encoding="utf8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    modelo = trocar_cor_modelo(cor)
    extra = f" Segunda cor da marca: `{cor2}`." if cor2 else ""
    claude = trocar_linha_claude(f'- Cor da palavra gigante: `"{cor}"` (a cor da marca, salva na instalação com `./editor marca`).{extra} '
                                 'Outras prontas: `"limao"`, `"champanhe"`, `"dourado"`.')
    print(f"pronto: cor da marca {cor}" + (f" + {cor2}" if cor2 else ""))
    print("  - painel de progresso: já sai com essa cor (se estiver aberto, atualiza em até 2 s)")
    print("  - vídeos novos: palavra gigante nessa cor" + ("" if modelo else " (aviso: não achei modelo/src/projeto.json)"))
    print("  - CLAUDE.md: estilo padrão anotado" + ("" if claude else " (aviso: não achei a linha da cor no CLAUDE.md)"))
