# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""A biblioteca de efeitos sonoros do Editor (a pasta Editing SFX, DENTRO desta pasta). A Editor v3 não usa música.

  ./editor biblioteca                       → resumo: onde estão e quantos arquivos têm
  ./editor biblioteca efeitos [busca]       → cada efeito: duração, onde fica o pico, forma (ataque, subida, longo) e o tipo provável
  ./editor biblioteca achar "<busca>"       → o caminho exato de um arquivo (aceita parte do nome, sem acento)

Pasta (com subpastas, qualquer extensão de áudio: .mp3 .MP3 .m4a .wav .aif .flac …):
  Editing SFX/              efeitos sonoros (a ÚNICA fonte de efeitos do Editor)

Aqui nada é convertido nem copiado: só lê (as medidas ficam guardadas em .motor/biblioteca.json para a próxima vez).
Os 198 já vêm preparados em cada projeto (./editor sons lista). Um arquivo novo que a pessoa pôs na pasta:
  ./editor sons usar <projeto> "<arquivo ou busca>" <nome>
"""
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from midia import RAIZ, audio_np

PASTAS = {
    "efeitos": ["Editing SFX"],
}
EXT = {".mp3", ".m4a", ".mp4", ".aac", ".wav", ".wave", ".aif", ".aiff", ".aifc", ".caf", ".flac", ".ogg", ".oga", ".opus", ".wma", ".webm"}
CACHE = os.path.join(RAIZ, ".motor", "biblioteca.json")

# palavras do nome do arquivo → tipo do efeito (o volume alvo de cada tipo está no sons.py). Primeira regra que bater vale.
TIPOS = [
    ("subida", r"riser|rise|build ?up|buildup|swell|ascend|uplift|suction 5|drum ?roll|reverse|subida|crescendo"),
    ("ambiente", r"suspense|heart ?beat|beating|choir|ambien|drone|cinematic sounds|heavenly|myst|msyst|sneaky|projector|gears|dial ?up|loading|transfer|processing|coracao|tensao|fundo"),
    ("contagem", r"tick|clock|count|digits|timer|relogio|contador"),
    ("tecla", r"keyboard|typing|typewriter|\bkeys?\b|teclad|digita"),
    ("obturador", r"shutter|camera|flash|photo|foto"),
    ("papel", r"paper|papel|page|crumpl|flip|folha"),
    ("caneta", r"\bpen\b|pencil|marker|scribbl|draw|writing sound|caneta"),
    ("risco", r"glitch|scratch|erase|static|hacking|error|denied|disconnect|wrong|line break|intermodulation|switcher|terminal|termainal"),
    ("whoosh", r"whoosh|swoosh|swish|swipe|swing|transition|throw|arrow|fast forward|rewind|portal|jump swish|lens flare|transicao|vento"),
    ("pop", r"\bpop|bubble|boing|cork|duck|suction pop|bolha"),
    ("clique", r"click|clique|mouse|select|switch|menu|restart|botao"),
    ("ting", r"\bting|\bding|bell|chime|correct|coin|success|granted|cash register|good ?idea|\bsino|acerto"),
    ("enviar", r"notification|receive|message|discord|send|sent|iphone|mensagem|notificacao|enviar"),
    ("impacto", r"boom|\bhit|impact|slam|punch|thud|crash|struck|toong|subsonic|\bsub\b|drop|dun dun|slap|brass|bass|shatter|batida|pancada|soco|explosao|impacto"),
]


def chave(s):
    """Texto para comparar nomes: sem acento, minúsculo, só letras e números (NFC/NFD não importam)."""
    n = unicodedata.normalize("NFD", str(s)).lower()
    n = "".join(c for c in n if unicodedata.category(c) != "Mn")
    return " ".join(re.findall(r"[a-z0-9]+", n))


def pasta(nome):
    """Caminho real da pasta `nome` dentro do Editor (acha mesmo se o acento estiver gravado de outro jeito)."""
    p = os.path.join(RAIZ, nome)
    if os.path.isdir(p):
        return p
    k = chave(nome)
    for n in os.listdir(RAIZ):
        if chave(n) == k and os.path.isdir(os.path.join(RAIZ, n)):
            return os.path.join(RAIZ, n)
    return None


def arquivos(tipo):
    """Todos os arquivos de áudio das pastas daquele tipo (com subpastas), em ordem."""
    out = []
    for nome in PASTAS[tipo]:
        base = pasta(nome)
        if not base:
            continue
        for r, ds, fs in os.walk(base):
            ds[:] = sorted(d for d in ds if not d.startswith("."))
            for f in sorted(fs, key=chave):
                if f.startswith(".") or os.path.splitext(f)[1].lower() not in EXT:
                    continue
                out.append(os.path.join(r, f))
    return out


def rel(p):
    """Caminho relativo à pasta do Editor, com barras normais (o mesmo no Mac e no Windows)."""
    try:
        r = os.path.relpath(os.path.abspath(p), RAIZ)
    except ValueError:  # Windows: outro disco
        r = os.path.abspath(p)
    if r.startswith(".."):
        r = os.path.abspath(p)
    return unicodedata.normalize("NFC", r.replace("\\", "/"))


def achar_projeto(p):
    """Pasta do projeto: nome (projetos/<nome>) ou caminho."""
    for c in (p, os.path.join(RAIZ, "projetos", p), os.path.join(RAIZ, p)):
        if os.path.isdir(os.path.join(c, "src")):
            return os.path.abspath(c)
    raise SystemExit(f'erro: não achei o projeto "{p}" (ele fica em projetos/<nome>)')


def resolver(busca, tipo):
    """Acha o arquivo: caminho (com ou sem acento do jeito certo) ou parte do nome dentro das bibliotecas do tipo."""
    cands = [busca, unicodedata.normalize("NFC", busca), unicodedata.normalize("NFD", busca)]
    for c in cands:
        for base in ("", RAIZ):
            p = os.path.join(base, c) if base else c
            if os.path.isfile(p):
                return os.path.abspath(p)
    # caminho com o acento gravado diferente: compara pasta por pasta
    partes = re.split(r"[\\/]+", busca.strip())
    if len(partes) > 1:
        atual = RAIZ
        for i, parte in enumerate(partes):
            k = chave(parte)
            nomes = os.listdir(atual) if os.path.isdir(atual) else []
            achou = next((n for n in nomes if n == parte or chave(n) == k), None)
            if not achou:
                break
            atual = os.path.join(atual, achou)
            if i == len(partes) - 1 and os.path.isfile(atual):
                return atual
    # busca pelo nome
    k = chave(os.path.splitext(busca)[0] if os.path.splitext(busca)[1].lower() in EXT else busca)
    palavras = k.split()
    if not palavras:
        raise SystemExit("erro: diga o arquivo ou parte do nome")
    todos = arquivos(tipo)
    achados = [a for a in todos if all(w in chave(rel(a)) for w in palavras)]
    exatos = [a for a in achados if chave(os.path.splitext(os.path.basename(a))[0]) == k]
    if len(exatos) == 1:
        return exatos[0]
    if len(achados) == 1:
        return achados[0]
    onde = " e ".join(f'"{n}/"' for n in PASTAS[tipo])
    if tipo == "efeitos" and achados:
        achados = [a for a in achados if dentro(a, "efeitos")]
    if not achados:
        raise SystemExit(f'erro: não achei "{busca}" em {onde}. Veja a lista: ./editor biblioteca {tipo}')
    print(f'achei {len(achados)} arquivos com "{busca}":')
    for a in achados[:20]:
        print(f'  "{rel(a)}"')
    raise SystemExit("erro: seja mais específico (mais uma palavra do nome) ou passe o caminho entre aspas")


def dentro(p, tipo):
    """O arquivo está dentro de uma das pastas daquele tipo?"""
    ap = os.path.normcase(os.path.realpath(p))
    for n in PASTAS[tipo]:
        b = pasta(n)
        if b and ap.startswith(os.path.normcase(os.path.realpath(b)) + os.sep):
            return True
    return False


def resolver_efeito(busca):
    """Só aceita efeitos da pasta Editing SFX (nenhum outro)."""
    p = resolver(busca, "efeitos")
    if not dentro(p, "efeitos"):
        raise SystemExit(f'erro: "{rel(p)}" não está na pasta "Editing SFX/". A Editor só usa efeitos de lá: '
                         "copie o arquivo para Editing SFX/ (pode ser numa subpasta) e prepare de novo.")
    return p


def registrar(proj, grupo, nome, info):
    """Anota no projeto (trabalho/audios.json) de onde veio cada trilha/efeito preparado — o checar usa isso."""
    p = os.path.join(proj, "trabalho", "audios.json")
    d = {}
    if os.path.exists(p):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            d = {}
    d.setdefault("trilhas", {})
    d.setdefault("efeitos", {})
    d[grupo][nome] = info
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def tipo_provavel(nome):
    k = chave(nome)
    for t, rx in TIPOS:
        if re.search(rx, k):
            return t
    return "efeito"


# ---------- medidas (com cache) ----------
def _cache():
    try:
        return json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        return {}


def _guardar(c):
    if not os.path.isdir(os.path.dirname(CACHE)):
        return
    try:
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False)
    except Exception:
        pass


def _id(p):
    s = os.stat(p)
    return f"{s.st_size}:{int(s.st_mtime)}"


def medir_musica(p):
    from trilha import analisar
    a = analisar(p, mostrar=False)
    e = a["energia"]
    ini = float(np.mean(e[:5])) if len(e) >= 5 else (float(np.mean(e)) if e else -60.0)
    corpo = float(np.median(e[5:])) if len(e) > 6 else ini
    return {
        "dur": round(a["dur"], 1),
        "calma": bool(ini < corpo - 6),
        "drops": [[round(d, 1), t] for d, t in a["drops"][:4]],  # (mudança de energia sustentada em dB, segundo)
        "entradas": a["entradas"][:3],
    }


def medir_efeito(p):
    x = audio_np(p, 16000)
    if not len(x):
        return {"dur": 0.0, "pico": 0.0}
    m = np.abs(x)
    nz = np.nonzero(m > m.max() * 0.004)[0]
    x = x[nz[0]:] if len(nz) else x
    e = np.convolve(np.abs(x), np.ones(160) / 160, "same")
    return {"dur": round(len(x) / 16000, 2), "pico": round(float(np.argmax(e)) / 16000, 2)}


def medir(lista, fn, tipo):
    c = _cache()
    mudou = False
    falta = [p for p in lista if c.get(f"{tipo}|{rel(p)}", {}).get("id") != _id(p)]
    if len(falta) > 3:
        print(f"(medindo {len(falta)} arquivos: só na primeira vez)", flush=True)
    res = {}
    for p in lista:
        k = f"{tipo}|{rel(p)}"
        if c.get(k, {}).get("id") != _id(p):
            try:
                c[k] = {"id": _id(p), **fn(p)}
            except Exception as ex:
                c[k] = {"id": _id(p), "erro": str(ex)[:120]}
            mudou = True
        res[p] = c[k]
    if mudou:
        _guardar(c)
    return res


def forma(m):
    if "erro" in m:
        return "não consegui ler"
    d, pk = m["dur"], m["pico"]
    if d > 6:
        return "longo (pode ter vários sons: use --de/--ate)"
    if pk <= 0.05:
        return "ataque (o som já começa forte)"
    if d > 0.8 and pk >= 0.7 * d:
        return "subida (o pico fica no fim)"
    return f"pico em {pk:.2f} s"


def tempo(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def listar_musicas(busca):
    lista = [a for a in arquivos("musicas") if not busca or all(w in chave(rel(a)) for w in chave(busca).split())]
    if not lista:
        print("nenhuma música" + (f' com "{busca}"' if busca else " em " + " / ".join(PASTAS["musicas"])))
        return
    med = medir(lista, medir_musica, "m")
    print(f"MÚSICAS ({len(lista)})  — escolha pelo assunto, emoção e ritmo do vídeo; os tempos valem para ESTES arquivos")
    for a in lista:
        m = med[a]
        if "erro" in m:
            print(f'  "{rel(a)}"  · não consegui ler ({m["erro"]})')
            continue
        txt = [tempo(m["dur"]), "começa calma" if m["calma"] else "começa cheia"]
        fortes = [(d, t) for d, t in m["drops"] if d >= 6]
        if fortes:
            txt.append("muda de energia em " + ", ".join(f"{t:.2f} s (+{d:.0f} dB)" for d, t in fortes[:3]))
        else:
            txt.append("energia contínua (sem drop marcado)")
        if m["entradas"]:
            txt.append("entra depois de silêncio em " + ", ".join(f"{t:.2f}" for t in m["entradas"][:2]) + " s")
        print(f'  "{rel(a)}"\n      ' + " · ".join(txt))
    print('\npreparar só a escolhida: ./editor trilha usar <projeto> "<arquivo ou busca>"   (detalhes: ./editor trilha analisar "<arquivo>")')


def listar_efeitos(busca):
    lista = [a for a in arquivos("efeitos") if not busca or all(w in chave(rel(a)) for w in chave(busca).split())]
    if not lista:
        print("nenhum efeito" + (f' com "{busca}"' if busca else " em " + " / ".join(PASTAS["efeitos"])))
        return
    med = medir(lista, medir_efeito, "e")
    print(f"EFEITOS ({len(lista)})  — duração · forma · tipo provável (o tipo define o volume; mude com --tipo)")
    for a in lista:
        m = med[a]
        dur = f'{m["dur"]:.2f} s' if "dur" in m else "?"
        print(f'  "{rel(a)}"  · {dur} · {forma(m)} · {tipo_provavel(os.path.basename(a))}')
    print('\npreparar só os escolhidos: ./editor sons usar <projeto> "<arquivo ou busca>" <nome-curto> [--tipo …]')
    print("(os efeitos vêm SÓ desta pasta: o Editor não tem efeitos próprios)")


def resumo():
    print("Bibliotecas de áudio (dentro da pasta do Editor):")
    for tipo, nomes in PASTAS.items():
        for n in nomes:
            p = pasta(n)
            if not p:
                print(f'  {n + "/":<26} (não existe)')
                continue
            q = 0
            for r, ds, fs in os.walk(p):
                ds[:] = [d for d in ds if not d.startswith(".")]
                q += sum(1 for f in fs if not f.startswith(".") and os.path.splitext(f)[1].lower() in EXT)
            print(f'  {n + "/":<26} {q} arquivo(s) de áudio  (efeitos)')
    print("\n  ./editor biblioteca efeitos [busca]   ·   ./editor sons lista   (o Editor v3 não usa música)")


if __name__ == "__main__":
    args = sys.argv[1:]
    acao = args[0] if args else ""
    resto = " ".join(args[1:]).strip()
    if acao in ("musicas", "músicas", "musica", "trilhas"):
        print("A Editor v3 não usa música de fundo: o som é a voz e os efeitos da Editing SFX. A pessoa escolhe a música no app na hora de postar.")
    elif acao in ("efeitos", "efeito", "sons", "sfx"):
        listar_efeitos(resto)
    elif acao == "achar":
        if not resto:
            raise SystemExit('uso: ./editor biblioteca achar "<busca>"')
        print(rel(resolver(resto, "efeitos")))
    elif acao in ("", "resumo"):
        resumo()
    else:
        raise SystemExit(__doc__)
