# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Prepara efeitos sonoros para o Editor: volume padronizado por tipo + onde fica o pico (para o efeito cair no tempo certo).

Todo efeito vem da pasta Editing SFX/ (com subpastas). A Editor não tem efeitos próprios e não aceita arquivos de fora dela.

  ./editor sons todos <projeto>       (ou --modelo)
      → prepara de uma vez TODOS os efeitos da Editing SFX (os 198, e qualquer um que a pessoa puser lá depois),
        em public/sons/<nome>.mp3, com volume padronizado, o pico marcado e o papel de cada um (ferramentas/catalogo_sfx.py).
        A <Edicao> sorteia sozinha entre TODOS os do papel de cada acontecimento (troca de plano, palavra gigante, ✓, foto…),
        sem repetir; o resto (riso, suspense, erro, festa, dinheiro, relógio…) o Claude põe nos momentos certos da fala.
        Projeto novo já nasce com eles (vêm do modelo). "paleta" é o nome antigo do mesmo comando.
  ./editor sons usar <projeto> "<arquivo ou busca>" <nome> [--tipo whoosh] [--de 0.0 --ate 1.2]
      → o jeito normal: prepara UM efeito da Editing SFX só para aquele projeto:
        <projeto>/public/sons/<nome>.wav + o pico/volume no src/motor/sons.json + a origem em trabalho/audios.json.
        O original fica intacto. Depois use <Som nome="<nome>" em={…} />.
        --tipo: se não disser, vem do nome do arquivo (veja o "tipo provável" no ./editor biblioteca efeitos).
        --de/--ate: pega só um pedaço do arquivo (para arquivos longos, com vários sons).
  ./editor sons adicionar "<arquivo ou busca>" <nome> [--tipo whoosh] [--projeto projetos/x]
      → prepara um efeito da Editing SFX e guarda no modelo (vale para TODOS os próximos projetos).
        Só quando a pessoa pedir um efeito fixo.
  ./editor sons lista [--projeto projetos/x] [--tag riso]
      → os efeitos já preparados, agrupados por papel e por assunto (tag), com o nome para usar no <Som>.

Tipos (volume alvo): impacto, whoosh, pop, clique, tecla, ting, papel, risco, caneta, contagem, obturador, enviar, subida,
ambiente (sons longos de fundo: suspense, coração, coro), efeito (qualquer outro).
"""
import argparse, concurrent.futures, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from midia import RAIZ, audio_np, ffmpeg_exe, salvar_wav
from biblioteca import achar_projeto, registrar, rel, resolver_efeito, tipo_provavel

SR = 48000
# volume médio (dB RMS da parte com som) de cada tipo, o mesmo equilíbrio da edição de referência
ALVO = {"impacto": -30, "whoosh": -33, "pop": -32, "clique": -31, "tecla": -36, "ting": -33, "papel": -32, "risco": -34,
        "caneta": -34, "contagem": -37, "obturador": -32, "enviar": -30, "subida": -33, "ambiente": -38, "efeito": -32}
INICIO = {"impacto", "ambiente"}  # esses alinham pelo começo (o ataque já é o pico; o som de fundo começa no `em`)


def preparar(arq, tipo, de=None, ate=None):
    t = (ate - de) if (de is not None and ate is not None) else (ate if ate is not None else None)
    x = audio_np(arq, SR, ss=de, t=t, canais=2)
    if not len(x):
        raise SystemExit(f"erro: {arq} está vazio" + (" nesse trecho (--de/--ate)" if de is not None or ate is not None else ""))
    m = np.abs(x).max(1)
    # tira silêncio do começo (para o pico/começo ficar certo)
    nz = np.nonzero(m > m.max() * 0.004)[0]
    x = x[nz[0]:] if len(nz) else x
    m = np.abs(x).max(1)
    e = np.convolve(np.abs(x).mean(1), np.ones(480) / 480, "same")
    pico = float(np.argmax(e)) / SR
    ativo = m > m.max() * 0.03
    rms = float(np.sqrt((x[ativo] ** 2).mean())) if ativo.any() else 1e-3
    x = x * (10 ** (-1 / 20) / max(1e-9, m.max()))  # pico em −1 dB no arquivo
    rms_db = float(20 * np.log10(rms * 10 ** (-1 / 20) / max(1e-9, m.max())))
    g = ALVO.get(tipo, -32) - rms_db  # ganho até o volume alvo (negativo)
    return x, {"pico": round(0.0 if tipo in INICIO else pico, 4), "dur": round(len(x) / SR, 3), "g": round(float(min(0.0, g)), 2), "tipo": tipo}


# ---------- todos os efeitos da Editing SFX (catalogo_sfx.py diz o papel e o assunto de cada um) ----------
LIXO = [r"\b20\d\d-\d\d-\d\dt\d+(-\d+)?\b", r"\b\d{5,}\b", r"\bsound-effects?\b", r"\bsfx-producer\b", r"\bsfx\b",
        r"\bno-copyright\b", r"\b256kbps-cbr\b", r"\b256k\b", r"\bmp3-160k\b", r"\bfull-hd\b", r"\bhd\b", r"\bmp3\b",
        r"\bmost-viewed-video\b", r"\bmeme-templates?\b", r"\btrending\b", r"\bcrying-scene\b", r"\bby-techno\b",
        r"^es-", r"\beffect\b"]
MAX_SEG = 12.0  # efeito mais longo que isso fica só com os primeiros 12 s (arquivos de 2 a 5 min são coletâneas)


def nome_efeito(arq):
    base = os.path.basename(arq)
    while os.path.splitext(base)[1].lower() in (".mp3", ".wav", ".wave", ".m4a", ".aif", ".aiff", ".flac", ".ogg", ".aac"):
        base = os.path.splitext(base)[0]  # "Grand Hit B.wav.wav" → "Grand Hit B" (o ".658" de "…T224805.658" não é extensão)
    k = nome_ok(base)
    curto = k
    for rx in LIXO:
        curto = re.sub(rx, "", curto)
    curto = re.sub(r"-{2,}", "-", curto).strip("-")
    return curto or k or "efeito"


def preparar_mp3(arq, tipo, papeis):
    """Prepara um efeito: corta o silêncio, padroniza o volume, grava MP3 256k e mede o pico NO MP3 (o que vai tocar)."""
    x, info = preparar(arq, tipo, None, MAX_SEG + 2)
    m = np.abs(x).max(1)
    ult = np.nonzero(m > m.max() * 10 ** (-50 / 20))[0]
    x = x[: min(len(x), (ult[-1] if len(ult) else len(x)) + int(0.08 * SR))]
    if len(x) > MAX_SEG * SR:
        x = x[: int(MAX_SEG * SR)].copy()
        n = int(0.3 * SR)
        x[-n:] *= np.linspace(1, 0, n)[:, None]
    tmp = tempfile.mkdtemp(prefix="editor_sfx_")
    try:
        wav = os.path.join(tmp, "a.wav")
        mp3 = os.path.join(tmp, "a.mp3")
        salvar_wav(x, wav, SR, 24)
        subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "256k", mp3], check=True)
        y = audio_np(mp3, SR, canais=2)
        dados = open(mp3, "rb").read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    my = np.abs(y).max(1)
    nz = np.nonzero(my > my.max() * 0.004)[0]
    ini = float(nz[0]) / SR if len(nz) else 0.0
    if tipo == "ambiente":
        pico = ini  # som de fundo: alinha pelo começo (no MP3, depois do atraso do codificador, se houver)
    else:
        # o pico do PRIMEIRO som do arquivo (arquivo com vários sons não pode alinhar por um que vem 5 s depois);
        # impacto: o ataque (até 0,6 s depois do começo), o resto: até 1,5 s
        e = np.convolve(np.abs(y).mean(1), np.ones(480) / 480, "same")
        a = int(ini * SR)
        b = a + int((0.6 if tipo == "impacto" else 1.5) * SR)
        pico = (a + float(np.argmax(e[a:b]))) / SR if b > a + 1 else ini
    info.update({"pico": round(pico, 4), "dur": round(len(y) / SR, 3), "papeis": papeis})
    return dados, info


def preparar_todos(destino, eh_modelo):
    from catalogo_sfx import PAPEIS, TAGS, TIPO
    from biblioteca import arquivos, chave
    arqs = arquivos("efeitos")
    if not arqs:
        raise SystemExit("erro: a pasta Editing SFX está vazia ou não existe")
    papel_de, tag_de, conhecidos = {}, {}, set()
    for p, lista in PAPEIS.items():
        for a in lista:
            papel_de.setdefault(chave(a), []).append(p)
            conhecidos.add(chave(a))
    for t, lista in TAGS.items():
        for a in lista:
            tag_de.setdefault(chave(a), t)
            conhecidos.add(chave(a))
    achados = {chave(os.path.basename(a)) for a in arqs}
    faltam = sorted(conhecidos - achados)
    if faltam:
        print(f"  aviso: {len(faltam)} efeito(s) do catálogo não estão na Editing SFX (tudo bem, só não entram): " + ", ".join(faltam[:6]))
    # nomes únicos
    nomes, usados = {}, set()
    for a in arqs:
        n = nome_efeito(a)
        base, i = n, 2
        while n in usados:
            n = f"{base}-{i}"
            i += 1
        usados.add(n)
        nomes[a] = n
    # limpa o que veio de uma preparação anterior (os efeitos de `sons usar` ficam)
    pub = os.path.join(destino, "public", "sons")
    js = os.path.join(destino, "src", "motor", "sons.json")
    os.makedirs(pub, exist_ok=True)
    antigo = json.load(open(js, encoding="utf-8")) if os.path.exists(js) else {}
    ANTIGOS = re.compile(r"^(abre|notificacao|risco|tecla|(chicote|impacto|pop|clique|ting|foto)-\d+)$")
    novo = {}
    for k, v in antigo.items():
        if v.get("todos") or ANTIGOS.match(k):
            for ext in (".wav", ".mp3"):
                f = os.path.join(pub, k + ext)
                if os.path.exists(f):
                    os.remove(f)
        else:
            novo[k] = v

    def um(a):
        k = chave(os.path.basename(a))
        papeis = list(dict.fromkeys(papel_de.get(k, [])))
        tipo = TIPO.get(papeis[0]) if papeis and papeis[0] in TIPO else tipo_provavel(os.path.basename(a))
        tag = tag_de.get(k) or (papeis[0] if papeis else tipo)
        dados, info = preparar_mp3(a, tipo, papeis)
        info.update({"tag": tag, "arq": f"sons/{nomes[a]}.mp3", "origem": rel(a), "todos": True})
        with open(os.path.join(pub, nomes[a] + ".mp3"), "wb") as f:
            f.write(dados)
        return nomes[a], info

    feitos, erros = 0, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(2, min(8, (os.cpu_count() or 4)))) as ex:
        fut = {ex.submit(um, a): a for a in arqs}
        for f in concurrent.futures.as_completed(fut):
            try:
                n, info = f.result()
                novo[n] = info
                feitos += 1
                if feitos % 20 == 0 or feitos == len(arqs):
                    print(f"  {feitos}/{len(arqs)} efeitos preparados", flush=True)
            except Exception as e:  # um arquivo estragado não para os outros
                erros.append(f"{rel(fut[f])}: {e}")
    with open(js, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(novo.items())), f, ensure_ascii=False, indent=1)
    if not eh_modelo:
        for n, v in novo.items():
            if v.get("todos"):
                registrar(destino, "efeitos", n, {"origem": v["origem"], "tipo": v["tipo"], "de": None, "ate": None})
    tam = sum(os.path.getsize(os.path.join(pub, f)) for f in os.listdir(pub)) / 1e6
    auto = sum(1 for v in novo.values() if v.get("papeis"))
    print(f"ok: {feitos} efeitos da Editing SFX preparados ({tam:.0f} MB) · {auto} entram sozinhos na edição, "
          f"os outros {feitos - auto} ficam para os momentos especiais (./editor sons lista)")
    for e in erros:
        print("  erro:", e)


def gravar(x, info, nome, proj):
    pub = os.path.join(proj, "public", "sons")
    js = os.path.join(proj, "src", "motor", "sons.json")
    os.makedirs(pub, exist_ok=True)
    salvar_wav(x, os.path.join(pub, nome + ".wav"), SR, 24)
    d = json.load(open(js, encoding="utf-8")) if os.path.exists(js) else {}
    d[nome] = info
    with open(js, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(d.items())), f, ensure_ascii=False, indent=1)


def nome_ok(n):
    import re, unicodedata
    n = unicodedata.normalize("NFD", n.lower())
    n = "".join(c for c in n if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["usar", "adicionar", "lista", "todos", "paleta"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--tipo", choices=sorted(ALVO))
    ap.add_argument("--projeto")
    ap.add_argument("--modelo", action="store_true", help="todos: prepara no modelo (vale para os próximos projetos)")
    ap.add_argument("--tag", help="lista: só os efeitos desse assunto (riso, suspense, erro, festa, dinheiro, tempo…)")
    ap.add_argument("--de", type=float)
    ap.add_argument("--ate", type=float)
    a = ap.parse_args()
    modelo = os.path.join(RAIZ, "modelo")
    if a.acao == "lista":
        base = achar_projeto(a.projeto) if a.projeto else modelo
        d = json.load(open(os.path.join(base, "src", "motor", "sons.json"), encoding="utf-8"))
        if not d:
            print("  nenhum efeito preparado" + (" neste projeto" if a.projeto else " no modelo") + " (./editor sons todos --modelo)")
            sys.exit(0)
        if a.tag:
            d = {k: v for k, v in d.items() if a.tag in (v.get("tag"), *v.get("papeis", []))}
        papeis = {}
        for k, v in d.items():
            for p in v.get("papeis", []):
                papeis.setdefault(p, []).append(k)
        if papeis and not a.tag:
            print("ENTRAM SOZINHOS (a <Edicao> sorteia entre todos do papel, sem repetir):")
            for p, ks in papeis.items():
                print(f"  {p:<12} {len(ks):>2}  " + ", ".join(sorted(ks)))
            print()
        tags = {}
        for k, v in d.items():
            tags.setdefault(v.get("tag") or v["tipo"], []).append(k)
        print("POR ASSUNTO (para os momentos especiais: <Som nome=\"…\" em={…} />):")
        for t in sorted(tags):
            print(f"  {t:<12} " + "  ".join(f"{k} ({d[k]['dur']:.1f} s)" for k in sorted(tags[t])))
        sys.exit(0)
    if a.acao in ("todos", "paleta"):
        if not a.modelo and len(a.args) != 1:
            ap.error("uso: ./editor sons todos <projeto>   (ou --modelo)")
        destino = modelo if a.modelo else achar_projeto(a.args[0])
        preparar_todos(destino, a.modelo)
        sys.exit(0)
    if a.acao == "usar":
        if len(a.args) != 3:
            ap.error('uso: ./editor sons usar <projeto> "<arquivo ou busca>" <nome> [--tipo whoosh] [--de 0 --ate 1.2]')
        proj_arg, busca, nome = a.args
    else:
        if len(a.args) != 2:
            ap.error('uso: ./editor sons adicionar "<arquivo ou busca>" <nome> [--tipo whoosh] [--projeto projetos/x]')
        busca, nome = a.args
        proj_arg = a.projeto
    nome = nome_ok(nome)
    if not nome:
        ap.error("o nome precisa ter letras ou números (ex.: whoosh-rapido)")
    arq = resolver_efeito(busca)
    tipo = a.tipo or tipo_provavel(os.path.basename(arq))
    x, info = preparar(arq, tipo, a.de, a.ate)
    info["origem"] = rel(arq) + (f" [{a.de}–{a.ate} s]" if a.de is not None or a.ate is not None else "")
    proj = achar_projeto(proj_arg) if proj_arg else None
    if a.acao == "adicionar":
        gravar(x, info, nome, modelo)
    if proj:
        gravar(x, info, nome, proj)
        registrar(proj, "efeitos", nome, {"origem": rel(arq), "tipo": tipo, "de": a.de, "ate": a.ate})
    onde = "modelo (próximos projetos)" + (" e o projeto" if proj else "") if a.acao == "adicionar" else "só este projeto"
    print(f'ok: {nome}  ←  "{rel(arq)}"' + (f" [{a.de}–{a.ate} s]" if a.de is not None or a.ate is not None else ""))
    print(f"    tipo {tipo}{'' if a.tipo else ' (pelo nome do arquivo; mude com --tipo)'} · {info['dur']:.2f} s · "
          + ("alinha pelo começo" if info["pico"] == 0 else f"pico em {info['pico']:.2f} s") + f" · {onde}")
    if info["dur"] > 6 and a.de is None and a.ate is None:
        print("    aviso: arquivo longo — se tiver vários sons, pegue só um com --de/--ate (ou use max={…} no <Som>)")
    print(f'    no Video.tsx: <Som nome="{nome}" em={{…}} />   (o original não muda)')
