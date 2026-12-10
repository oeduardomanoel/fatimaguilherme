# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = []
# ///
"""Modo limpeza: libera espaço apagando só o que dá para refazer, dos vídeos que já foram renderizados.

  ./editor limpar                    → só MOSTRA quanto dá para liberar (não apaga nada)
  ./editor limpar --sim              → apaga (use só depois que a pessoa disser "pode")
  ./editor limpar <projeto> [--sim]  → só esse projeto (mesmo que ainda não tenha sido renderizado)

O que sai (de cada vídeo já renderizado, ou do projeto pedido):
  - public/video.mp4: o vídeo cortado. Se um dia a pessoa reabrir o projeto, ele é refeito sozinho
    a partir do vídeo original (./editor refazer <projeto>; o studio, os quadros e o render já fazem isso).
    Só sai se o vídeo original ainda estiver no computador; senão ele é a única cópia e fica.
  - trabalho/previa*.mp4, trabalho/quadros, trabalho/paineis: prévias e painéis de conferência.
  - trabalho/render-partes: blocos de um render que foi interrompido.
  - node_modules/.cache do projeto: arquivos temporários do Remotion.
E, de todos: sobras de renders interrompidos na pasta temporária do sistema.

O que fica sempre: o vídeo final (prontos/), a edição (src/), a voz, os efeitos, os recortes
e o vídeo original. Projetos ainda não renderizados não são tocados (a não ser que a pessoa peça pelo nome).
"""
import json, os, re, shutil, sys, tempfile, time
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PROJETOS = os.path.join(RAIZ, "projetos")
PRONTOS = os.path.join(RAIZ, "prontos")


def tamanho(p):
    if not os.path.exists(p) or os.path.islink(p):
        return 0
    if os.path.isfile(p):
        return os.path.getsize(p)
    t = 0
    for d, _, fs in os.walk(p):
        for f in fs:
            try:
                fp = os.path.join(d, f)
                if not os.path.islink(fp):
                    t += os.path.getsize(fp)
            except OSError:
                pass
    return t


def fmt(b):
    if b >= 1e9:
        return f"{b / 1e9:.1f} GB".replace(".", ",")
    if b >= 1e6:
        return f"{b / 1e6:.0f} MB"
    return f"{b / 1e3:.0f} KB"


def ler(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def achar_original(fonte):
    """O caminho do original fica gravado inteiro no projeto; se a pasta do Editor mudou de lugar, procura pelo nome aqui dentro."""
    if not fonte:
        return None
    if os.path.isfile(fonte):
        return fonte
    nome = os.path.basename(fonte.replace("\\", "/"))
    for pasta in ("meus-videos", "teste"):
        p = os.path.join(RAIZ, pasta, nome)
        if os.path.isfile(p):
            return p
    return None


def renders(nome):
    """Vídeos finais desse projeto na pasta prontos/ (nome_4k60.mp4, nome_1080p30.mp4…)."""
    if not os.path.isdir(PRONTOS):
        return []
    padrao = re.compile(r"^" + re.escape(nome) + r"_(4k|\d+p)\d+\.mp4$", re.I)
    return [f for f in os.listdir(PRONTOS) if padrao.match(f)]


def itens_do_projeto(proj):
    """O que dá para apagar nesse projeto: lista de (caminho, motivo) e avisos."""
    itens, avisos = [], []
    pj = ler(os.path.join(proj, "src", "projeto.json"))
    mapa = ler(os.path.join(proj, "trabalho", "mapa.json"))
    video = os.path.join(proj, "public", pj.get("video") or "video.mp4")
    fonte_gravada = mapa.get("fonte") or pj.get("fonte")
    fonte = achar_original(fonte_gravada)
    if os.path.isfile(video):
        if mapa.get("pedacos") and fonte:
            itens.append((video, "vídeo cortado (refeito sozinho se você reabrir o projeto)"))
        elif mapa.get("pedacos"):
            avisos.append(f"o vídeo cortado ({fmt(tamanho(video))}) fica: o original não está mais em {fonte_gravada}, então ele é a única cópia")
    trab = os.path.join(proj, "trabalho")
    if os.path.isdir(trab):
        for f in sorted(os.listdir(trab)):
            if re.match(r"^previa.*\.mp4$", f, re.I) or f.endswith(".master.mp4"):
                itens.append((os.path.join(trab, f), "prévia"))
        for pasta in ("quadros", "paineis"):
            if os.path.isdir(os.path.join(trab, pasta)):
                itens.append((os.path.join(trab, pasta), "quadros de conferência"))
        if os.path.isdir(os.path.join(trab, "render-partes")):
            itens.append((os.path.join(trab, "render-partes"), "blocos de um render interrompido"))
    cache = os.path.join(proj, "node_modules", ".cache")
    if os.path.isdir(cache):
        itens.append((cache, "temporários do Remotion"))
    return [(p, m, tamanho(p)) for p, m in itens], avisos, fonte


def sobras_temporarias():
    """Pastas que o Remotion/Editor deixam na pasta temporária quando um render é interrompido (mais de 6 h)."""
    tmp = tempfile.gettempdir()
    limite = time.time() - 6 * 3600
    out = []
    try:
        for f in os.listdir(tmp):
            p = os.path.join(tmp, f)
            # só o que é do Editor: as pastas editor_* e os pacotes do Remotion que levam o public/ de um projeto dela
            pub = os.path.join(p, "public")
            da_editor = f.startswith("editor_") or (f.startswith("remotion-webpack-bundle-") and (
                os.path.isfile(os.path.join(pub, "grao.png"))  # Editor v2
                or (os.path.isdir(os.path.join(pub, "sons")) and os.path.isfile(os.path.join(pub, "fonts", "inter-latin-400-normal.woff2")))))  # Editor v3
            if da_editor:
                try:
                    if os.path.isdir(p) and os.path.getmtime(p) < limite:
                        out.append((p, "sobra de render interrompido", tamanho(p)))
                except OSError:
                    pass
    except OSError:
        pass
    return out


def apagar(p):
    try:
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
        return True
    except OSError as e:
        print(f"  não consegui apagar {p}: {e}")
        return False


def main():
    args = [a for a in sys.argv[1:]]
    sim = "--sim" in args
    args = [a for a in args if a != "--sim"]
    if not os.path.isdir(PROJETOS):
        print("erro: não achei a pasta projetos/ do Editor.")
        sys.exit(1)

    if args:
        nomes = []
        for a in args:
            p = a if os.path.isdir(os.path.join(a, "src")) else os.path.join(PROJETOS, a)
            if not os.path.isdir(os.path.join(p, "src")):
                print(f'erro: não achei o projeto "{a}" (ele fica em projetos/<nome>)')
                sys.exit(1)
            nomes.append(os.path.abspath(p))
        pedidos = True
    else:
        nomes = sorted(os.path.join(PROJETOS, d) for d in os.listdir(PROJETOS) if os.path.isdir(os.path.join(PROJETOS, d, "src")))
        pedidos = False

    print("Editor · modo limpeza" + ("" if sim else " (só mostrando; nada foi apagado)"))
    print("")
    total, originais, fila, intocados = 0, {}, [], []
    for proj in nomes:
        nome = os.path.basename(proj)
        prontos = renders(nome)
        if not prontos and not pedidos:
            intocados.append(nome)
            continue
        itens, avisos, fonte = itens_do_projeto(proj)
        soma = sum(t for _, _, t in itens)
        estado = "já renderizado" if prontos else "pedido pelo nome"
        print(f"  {nome} · {estado} · dá pra liberar {fmt(soma)}")
        for a in avisos:
            print(f"     ({a})")
        if fonte and os.path.isfile(fonte):
            originais[fonte] = tamanho(fonte)
        total += soma
        fila.append((proj, itens, soma))

    temps = sobras_temporarias()
    t_temps = sum(t for _, _, t in temps)
    if temps:
        print(f"  sobras de renders interrompidos · {fmt(t_temps)}")
    total += t_temps

    if intocados:
        print("")
        print(f"  ainda não renderizados (não mexo): {', '.join(intocados)}")
    print("")
    if total >= 1e6:
        print(f"  Total que dá pra liberar: {fmt(total)}")
    else:
        print("  Nada para limpar agora (menos de 1 MB).")
    if originais:
        print(f"  Os vídeos originais desses projetos ocupam mais {fmt(sum(originais.values()))}. Esses eu não apago:")
        print("  se você já tem eles guardados (no celular, por exemplo), pode apagar você mesmo.")
    t_prontos = tamanho(PRONTOS)
    if t_prontos > 50e6:
        print(f"  Os vídeos finais (pasta prontos) ocupam {fmt(t_prontos)}. Depois de postar, dá pra mover eles para outro lugar.")

    if total < 1e6:
        return
    if not sim:
        print("")
        print("Para apagar: ./editor limpar --sim" + (" " + " ".join(args) if args else "") + "  (só depois que a pessoa disser \"pode\")")
        return

    print("")
    liberado = 0
    for proj, itens, _ in fila:
        apagados = []
        for p, motivo, t in itens:
            if apagar(p):
                liberado += t
                apagados.append({"arquivo": os.path.relpath(p, proj), "motivo": motivo, "tamanho": t})
        if apagados:
            reg = os.path.join(proj, "trabalho", "limpeza.json")
            os.makedirs(os.path.dirname(reg), exist_ok=True)
            hist = ler(reg) if os.path.exists(reg) else {}
            hist.setdefault("limpezas", []).append({"quando": datetime.now().isoformat(timespec="seconds"), "apagado": apagados})
            with open(reg, "w", encoding="utf-8") as f:
                json.dump(hist, f, ensure_ascii=False, indent=1)
    for p, _, t in temps:
        if apagar(p):
            liberado += t
    print(f"ok: {fmt(liberado)} liberados.")
    print("Se reabrir um desses vídeos, o vídeo cortado é refeito sozinho (leva 1 a 2 minutos).")


if __name__ == "__main__":
    main()
