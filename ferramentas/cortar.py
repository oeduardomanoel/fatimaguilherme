# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Corte do vídeo: tira pausas, respiros e tomadas repetidas, sem mexer na cor.

Passo 1 — proposta (não altera nada):
  ./editor cortar analisar <video> <transcricao.json> <cortes.json> [--pausa 0.3]
  → grava os trechos que ficam e os que saem (com o motivo). Mostre a lista para a pessoa antes de montar.
    Para devolver algo que saiu, edite "trechos" no cortes.json (ou rode de novo com outra --pausa).

Passo 2 — monta o projeto:
  ./editor cortar montar <video> <cortes.json> <pasta_do_projeto>
  ./editor cortar montar <video> - <pasta_do_projeto> --sem-corte --transcricao <transcricao.json>
  → public/video.mp4  vídeo cortado (mesmo tamanho e fps, cores originais)
  → public/voz.wav    voz cortada, só com ajuste de volume (−16 LUFS), WAV 24 bits
  → src/projeto.json  fps, duração, tamanho · src/palavras.json (tempos já na linha cortada)
  → rascunho da edição (planos, palavras gigantes, palavrinhas, notificação do "comenta") em trabalho/rascunho.txt
    e no src/Video.tsx, se ele ainda estiver no modelo
  → trabalho/mapa.json de onde veio cada pedaço (tempo original → tempo novo)

--sem-corte: usa o vídeo inteiro (para quem já gravou cortado). O vídeo é sempre regravado (nunca copiado): arquivo que
já passou por outro editor pode ter quadros quebrados que só aparecem no render.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from midia import audio_np, caminho_concat, copiar_modelo, criar_atalhos, ffmpeg_exe, info, ler_json, limitar, loudness, run, salvar_json, salvar_wav
from progresso import evento, projeto_de

PAUSA = 0.30                 # silêncio maior que isso sai
ANTES, DEPOIS = 0.06, 0.10   # folga antes e depois de cada fala
DEPOIS_FRASE = 0.16          # folga um pouco maior quando a frase termina (. ? !)
FIM_EXTRA = 0.35             # respiro no fim do vídeo
HOP = 0.01                   # janelas de 10 ms
MULETAS = {"hum", "hmm", "humm", "hummm", "aã", "ãã", "éé", "ééé", "eee", "ahn", "ah", "uh", "uhm", "eh"}
CURTAS = {"o", "a", "os", "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das", "e", "é", "que", "pra", "pro", "pras", "pros", "para",
          "em", "no", "na", "nos", "nas", "num", "numa", "ao", "aos", "à", "às", "se", "eu", "tu", "você", "vc", "ele", "ela", "eles", "elas",
          "me", "te", "lhe", "nos", "com", "sem", "por", "pelo", "pela", "pelos", "pelas", "mas", "ou", "nem", "já", "não", "tá", "to", "tô",
          "isso", "isto", "esse", "essa", "este", "esta", "aquele", "aquela", "aqui", "lá", "aí", "meu", "minha", "seu", "sua", "teu", "tua",
          "muito", "mais", "bem", "só", "foi", "ser", "ter", "vai", "vou", "tem", "como", "quando", "onde", "então", "tipo"}
# palavras que nunca valem destaque (não carregam a ideia da frase)
FRACAS = CURTAS | {"atrás", "sempre", "daqui", "dali", "disso", "nisso", "assim", "também", "ainda", "agora", "depois", "antes",
          "coisa", "coisas", "gente", "galera", "pessoal", "realmente", "sério", "mesmo", "mesma", "tudo", "todo", "toda", "nada",
          "algum", "alguma", "alguns", "algumas", "dessas", "desses", "daquele", "daquela", "estou", "estava", "era", "fiz", "faz",
          "fazer", "ver", "dar", "ficar", "fica", "pode", "posso", "quero", "queria", "acho", "sei", "sabe", "olha", "né", "aham", "tava",
          "hoje", "pago", "paga", "chamada", "chamado", "chama", "toca", "mostro", "mostra", "coloca", "coloco", "uso", "usa", "vem",
          "deu", "dá", "fala", "falo", "disse", "digo", "acabei", "comecei", "precisa", "preciso", "consegue", "consegui", "fiquei"}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


# as listas são comparadas com palavras já normalizadas (sem acento): "você" → "voce"
CURTAS = {norm(x) for x in CURTAS}
FRACAS = {norm(x) for x in FRACAS}


# ---------------------------------------------------------------- detecção de voz pela energia do áudio
def runs(v):
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def fechar(v, n):  # fecha buracos curtos entre falas
    v = v.copy()
    for s, e in runs(~v):
        if s > 0 and e < len(v) and e - s < n:
            v[s:e] = True
    return v


def abrir(v, n):  # tira estalos curtos
    v = v.copy()
    for s, e in runs(v):
        if e - s < n:
            v[s:e] = False
    return v


def detectar_voz(video):
    a = audio_np(video, 16000)
    hop = 160
    n = len(a) // hop
    if n == 0:
        raise SystemExit("erro: o vídeo não tem áudio")
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    dbs = np.convolve(db, np.ones(3) / 3, mode="same")
    piso = float(np.percentile(dbs, 5))
    alto = float(np.percentile(dbs, 95))
    lim = max(piso + 4, min(piso + 12, alto - 22))
    v = abrir(fechar(dbs > lim, 6), 5)
    # estalos e respiros curtos e fracos, longe da fala, não contam como voz
    rs = runs(v)
    for k, (s, e) in enumerate(rs):
        antes = s - rs[k - 1][1] if k else 999
        depois = rs[k + 1][0] - e if k + 1 < len(rs) else 999
        if e - s < 8 and dbs[s:e].max() < lim + 10 and antes >= 15 and depois >= 15:
            v[s:e] = False
    return v, dbs, lim


def refinar_palavras(words, v):
    """O Whisper costuma começar a palavra antes da voz (ou esticar por cima de uma pausa).
    Aqui o início e o fim de cada palavra são puxados para onde a voz realmente está."""
    rs = [(s * HOP, e * HOP) for s, e in runs(v)]
    for w in words:
        ov = [(min(w["e"], b) - max(w["s"], a), a, b) for a, b in rs if min(w["e"], b) > max(w["s"], a)]
        if not ov:
            continue
        m = max(o for o, _, _ in ov)
        bons = [(a, b) for o, a, b in ov if o >= 0.3 * m]
        s2, e2 = max(w["s"], bons[0][0]), min(w["e"], bons[-1][1])
        if e2 - s2 >= 0.04:
            w["s"], w["e"] = round(s2, 3), round(e2, 3)
    return words


def ajustar_ponto(t, db, raio=0.12):
    """Puxa um ponto de corte para o momento mais silencioso por perto (não corta no meio de uma sílaba)."""
    i0 = max(0, int((t - raio) / HOP)); i1 = min(len(db), int((t + raio) / HOP) + 1)
    if i1 <= i0:
        return t
    return (i0 + int(np.argmin(db[i0:i1]))) * HOP


# ---------------------------------------------------------------- passo 1: analisar
def analisar(video, transc, saida, pausa=PAUSA):
    meta = info(video)
    dur = meta["duracao"]
    t = ler_json(transc)
    words = [{**w, "ini": j == 0} for f in t["frases"] for j, w in enumerate([x for x in f["words"] if x["w"].strip()])]
    v, db, lim = detectar_voz(video)
    nfr = len(v)
    # palavra que a onda não pegou (fala muito baixa) continua valendo
    for w in words:
        i0, i1 = int(w["s"] / HOP), min(nfr, int(w["e"] / HOP) + 1)
        if i1 > i0 and not v[i0:i1].any():
            v[i0:i1] = True
    refinar_palavras(words, v)
    # 1) trechos de fala (falas separadas por menos que a pausa ficam juntas)
    falas = []
    for s, e in runs(v):
        a, b = s * HOP, min(dur, e * HOP)
        if falas and a - falas[-1][1] < pausa:
            falas[-1][1] = b
        else:
            falas.append([a, b])
    # respiração fraca antes da frase sai (a fala começa já na voz)
    for f in falas:
        i0, i1 = int(round(f[0] / HOP)), int(round(f[1] / HOP))
        if i1 <= i0:
            continue
        forte = np.nonzero(db[i0:i1] > max(lim + 6, db[i0:i1].max() - 20))[0]
        if len(forte) and forte[0] * HOP >= 0.12:
            f[0] = (i0 + forte[0]) * HOP - 0.02
    # 2) palavras que saem: muletas e tomadas repetidas (fica sempre a ÚLTIMA tentativa)
    n = [norm(w["w"]) for w in words]
    sai = [""] * len(words)
    mul = {norm(m) for m in MULETAS}
    for i, x in enumerate(n):
        if x in mul:
            sai[i] = "muleta"
    # a nova tentativa sempre RECOMEÇA a frase: depois de uma pausa, de um ponto ou numa frase nova da transcrição.
    # Sem isso, uma expressão que volta no meio da fala ("um passo a passo… comenta passo a passo") era cortada.
    def recomeca(j):
        return j > 0 and (words[j]["s"] - words[j - 1]["e"] >= 0.25 or bool(words[j].get("ini"))
                          or bool(re.search(r"[.!?…]$", words[j - 1]["w"].strip())))
    i = 0
    while i < len(words):
        achou = False
        for j in range(i + 1, min(len(words), i + 25)):
            if not recomeca(j):
                continue
            k = 0
            while j + k < len(words) and i + k < j and n[i + k] and n[i + k] == n[j + k]:
                k += 1
            if k >= 3 or (k >= 2 and k == j - i):
                for x in range(i, j):
                    if not sai[x]:
                        sai[x] = "tomada repetida"
                i = j
                achou = True
                break
        if not achou:
            i += 1
    # 3) cada palavra pertence ao trecho de fala com mais sobreposição
    dono = []
    for w in words:
        best, bo = -1, -1.0
        for k, (a, b) in enumerate(falas):
            o = min(w["e"], b) - max(w["s"], a)
            if o > bo:
                best, bo = k, o
        dono.append(best)
    ficam, removidos = [], []
    for k, (a, b) in enumerate(falas):
        idx = [i for i in range(len(words)) if dono[i] == k]
        if not idx:
            if b - a < 0.8:
                removidos.append({"ini": a, "fim": b, "motivo": "som sem fala (respiro, estalo)", "texto": ""})
            else:
                ficam.append({"ini": a, "fim": b, "texto": "(trecho sem transcrição — confira)", "duro_ini": False, "duro_fim": False})
            continue
        if all(sai[i] for i in idx):
            removidos.append({"ini": a, "fim": b, "motivo": sai[idx[0]], "texto": " ".join(words[i]["w"] for i in idx)})
            continue
        pedacos = [[a, b, False, False]]
        grupo = []
        for i in idx + [None]:
            if i is not None and sai[i]:
                grupo.append(i)
                continue
            if grupo:
                cs = a if grupo[0] == idx[0] else ajustar_ponto(words[grupo[0]]["s"], db)
                ce = b if grupo[-1] == idx[-1] else ajustar_ponto(words[grupo[-1]]["e"], db)
                novo = []
                for p in pedacos:
                    if ce <= p[0] or cs >= p[1]:
                        novo.append(p)
                        continue
                    if cs > p[0]:
                        novo.append([p[0], cs, p[2], True])
                    if ce < p[1]:
                        novo.append([ce, p[1], True, p[3]])
                pedacos = novo
                removidos.append({"ini": cs, "fim": ce, "motivo": sai[grupo[0]], "texto": " ".join(words[g]["w"] for g in grupo)})
                grupo = []
        pedacos = [p for p in pedacos if p[1] - p[0] >= 0.08]
        textos = [[] for _ in pedacos]
        for i in idx:
            if sai[i] or not pedacos:
                continue
            ov = [min(words[i]["e"], p[1]) - max(words[i]["s"], p[0]) for p in pedacos]
            textos[int(np.argmax(ov))].append(words[i]["w"])
        for p, tx in zip(pedacos, textos):
            ficam.append({"ini": p[0], "fim": p[1], "texto": " ".join(tx), "duro_ini": p[2], "duro_fim": p[3]})
    ficam.sort(key=lambda x: x["ini"])
    # 4) folgas em volta de cada fala, sem encostar na vizinha
    out = []
    for k, f in enumerate(ficam):
        ini = f["ini"] if f["duro_ini"] else max(0.0, f["ini"] - ANTES)
        folga = FIM_EXTRA if k == len(ficam) - 1 else (DEPOIS_FRASE if re.search(r"[.!?…]$", f["texto"]) else DEPOIS)
        fim = f["fim"] if f["duro_fim"] else min(dur, f["fim"] + folga)
        if out and ini < out[-1]["fim"] + 0.02:
            if f["duro_ini"] or ini <= out[-1]["fim"]:
                out[-1]["fim"] = max(out[-1]["fim"], fim)
                out[-1]["texto"] = (out[-1]["texto"] + " " + f["texto"]).strip()
                continue
            ini = out[-1]["fim"] + 0.02
        out.append({"ini": round(ini, 3), "fim": round(fim, 3), "texto": f["texto"]})
    removidos.sort(key=lambda r: r["ini"])
    for r in removidos:
        r["ini"], r["fim"] = round(r["ini"], 3), round(r["fim"], 3)
    total = sum(x["fim"] - x["ini"] for x in out)
    pausas = max(0, len(out) - 1)
    salvar_json({
        "video": os.path.abspath(video), "transcricao": os.path.abspath(transc),
        "duracao_original": round(dur, 3), "duracao_final": round(total, 3),
        "parametros": {"pausa": pausa, "limiar_db": round(lim, 1)},
        "trechos": out, "removidos": removidos,
        "palavras": [{"w": w["w"], "s": w["s"], "e": w["e"], **({"ini": True} if w.get("ini") else {})} for w in words],
    }, saida)
    print(f"{len(out)} trechos · {dur:.1f} s → {total:.1f} s ({dur - total:.1f} s a menos, {pausas} pausas cortadas)")
    for r in removidos:
        print(f"  sai {r['ini']:6.2f}–{r['fim']:6.2f}  {r['motivo']}" + (f": \"{r['texto']}\"" if r["texto"] else ""))
    print("trechos que ficam:")
    for x in out:
        print(f"  {x['ini']:6.2f}–{x['fim']:6.2f}  {x['texto']}")
    print("ok:", saida)


# ---------------------------------------------------------------- passo 2: montar
def mapear_palavras(words, mapa):
    """Leva os tempos das palavras para a linha do tempo cortada. Palavras de trechos que saíram ficam de fora."""
    out = []
    for w in words:
        if not w["w"].strip():
            continue
        best, bo = None, 0.0
        for m in mapa:
            o = min(w["e"], m["fim"]) - max(w["s"], m["ini"])
            if o > bo:
                best, bo = m, o
        if best is None or bo < min(0.05, 0.4 * max(0.01, w["e"] - w["s"])):
            continue
        s = best["novo_ini"] + max(w["s"], best["ini"]) - best["ini"]
        e = best["novo_ini"] + min(w["e"], best["fim"]) - best["ini"]
        out.append({"w": w["w"].strip(), "s": round(s, 3), "e": round(max(e, s + 0.05), 3), **({"ini": True} if w.get("ini") else {})})
    return out


def escrever_video(video, meta, segs, fps, pub, sem_corte=False, aviso=None):
    """Grava public/video.* com os pedaços (quadro inicial, quadro final) do vídeo original. Devolve o nome do arquivo.
    Usado pelo montar e pelo refazer (o modo limpeza apaga o vídeo cortado; ele é refeito igual a partir do original)."""
    for velho in ("video.mp4", "video.mov", "video.m4v"):
        p = os.path.join(pub, velho)
        if os.path.exists(p):
            os.remove(p)
    ext = os.path.splitext(video)[1].lower()
    if False:  # v3: nunca copia (vídeo vindo de outro editor quebrava quadros no render); sempre regrava igual
        nome_video = "video" + ext
        shutil.copy2(video, os.path.join(pub, nome_video))
        print("vídeo copiado sem recompressão")
    else:
        nome_video = "video.mp4"
        tmp = tempfile.mkdtemp(prefix="editor_")
        lista = os.path.join(tmp, "lista.txt")
        cor = [] if meta["hdr"] else ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
        total_q = sum(f1 - f0 for f0, f1 in segs)
        base = 0
        with open(lista, "w", encoding="utf-8") as L:
            for i, (f0, f1) in enumerate(segs):
                seg = os.path.join(tmp, f"v{i:04d}.mp4")
                args = ["-v", "error", "-y", "-ss", f"{f0 / fps:.6f}", "-i", video, "-frames:v", str(f1 - f0), "-an", "-map", "0:v:0",
                        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-preset", "faster", "-crf", "14", "-pix_fmt", "yuv420p",
                        *cor, "-r", str(fps), "-fps_mode", "cfr", seg]
                if aviso:  # mesmo comando, contando os quadros para o painel de progresso
                    p = subprocess.Popen([ffmpeg_exe(), "-hide_banner", "-nostdin", "-nostats", "-progress", "pipe:1", *args],
                                         stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                    for l in p.stdout:
                        if l.startswith("frame="):
                            try:
                                aviso(base + int(l.split("=", 1)[1]), total_q)
                            except ValueError:
                                pass
                    if p.wait() != 0:
                        raise subprocess.CalledProcessError(p.returncode, "ffmpeg")
                else:
                    run(args)
                base += f1 - f0
                L.write(caminho_concat(seg) + "\n")
                print(f"  trecho {i + 1}/{len(segs)} ok")
        run(["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", "-movflags", "+faststart", os.path.join(pub, nome_video)])
        shutil.rmtree(tmp, ignore_errors=True)
    return nome_video


def montar(video, cortes, proj, sem_corte=False, transcricao=None, normalizar=True, refazer_legendas=False):
    nome_proj = projeto_de(os.path.join(proj, "src"))
    evento(nome_proj, "cortar", "andando", detalhe="montando o vídeo cortado")
    _gancho = sys.excepthook
    sys.excepthook = lambda *x: (evento(nome_proj, "cortar", "erro", forcar=True), _gancho(*x))
    meta = info(video)
    fps = meta["fps"]
    if meta["largura"] > meta["altura"]:
        print("aviso: o vídeo está na horizontal. O modelo do Editor é vertical (9:16); ele vai ser recortado no centro.")
    if meta["hdr"]:
        print("aviso: o vídeo foi gravado em HDR. As cores podem ficar um pouco lavadas. Para os próximos, desligue 'Vídeo HDR' nos ajustes da câmera.")
    if not os.path.exists(os.path.join(proj, "package.json")):
        copiar_modelo(proj)
        print("projeto criado a partir do modelo:", proj)
    pub, src, trab = (os.path.join(proj, p) for p in ("public", "src", "trabalho"))
    for p in (pub, src, trab):
        os.makedirs(p, exist_ok=True)
    if sem_corte:
        trechos = [{"ini": 0.0, "fim": meta["duracao"]}]
    else:
        c = ler_json(cortes)
        trechos = c["trechos"]
        transcricao = transcricao or c.get("transcricao")
    # alinha cada trecho na grade de quadros
    segs = []
    for tr in trechos:
        f0, f1 = round(tr["ini"] * fps), round(tr["fim"] * fps)
        if f1 - f0 < 1:
            continue
        if segs and f0 <= segs[-1][1]:
            segs[-1] = (segs[-1][0], max(segs[-1][1], f1))
        else:
            segs.append((f0, f1))
    total = sum(f1 - f0 for f0, f1 in segs)
    # ---- vídeo
    nome_video = escrever_video(video, meta, segs, fps, pub, sem_corte,
                                aviso=lambda q, t: evento(nome_proj, "cortar", "andando", feito=q, total=t, unidade="quadros do vídeo"))
    evento(nome_proj, "cortar", "andando", forcar=True, p=0.95, detalhe="acertando o volume da voz")
    # ---- áudio (mesmos pedaços, com micro-fades para não estalar)
    SR = 48000
    a = audio_np(video, SR, canais=2) if meta["audio"] else np.zeros((int(meta["duracao"] * SR) + SR, 2), np.float32)
    partes, acc, mapa = [], 0, []
    fade = int(0.010 * SR)
    rampa = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fade))).astype(np.float32)[:, None]
    for f0, f1 in segs:
        d0, d1 = round(acc / fps * SR), round((acc + f1 - f0) / fps * SR)
        s0 = round(f0 / fps * SR)
        pedaco = np.zeros((d1 - d0, 2), np.float32)
        x = a[s0 : s0 + (d1 - d0)]
        pedaco[: len(x)] = x
        if len(pedaco) > 2 * fade:
            pedaco[:fade] *= rampa
            pedaco[-fade:] *= rampa[::-1]
        partes.append(pedaco)
        mapa.append({"ini": round(f0 / fps, 4), "fim": round(f1 / fps, 4), "novo_ini": round(acc / fps, 4), "novo_fim": round((acc + f1 - f0) / fps, 4)})
        acc += f1 - f0
    voz = np.concatenate(partes) if partes else np.zeros((SR, 2), np.float32)
    if normalizar and meta["audio"]:
        lufs, pico = loudness(voz, SR)
        if lufs > -60:
            ganho = max(-12.0, min(15.0, -16.0 - lufs))
            voz = voz * np.float32(10 ** (ganho / 20))
            if pico + ganho > -1.5:
                voz = limitar(voz, SR, -1.5)
            l2, p2 = loudness(voz, SR)
            print(f"voz: {lufs:.1f} → {l2:.1f} LUFS (só volume; picos seguros em {p2:.1f} dB)")
    salvar_wav(voz, os.path.join(pub, "voz.wav"), SR, 24)
    duracao = total / fps
    pj = os.path.join(src, "projeto.json")
    antigo = ler_json(pj) if os.path.exists(pj) else {}
    salvar_json({**antigo, "fps": fps, "frames": total, "duracao": round(duracao, 4), "largura_original": meta["largura"], "altura_original": meta["altura"],
                 "video": nome_video, "audio": antigo.get("audio") if antigo.get("audio") not in (None, "") else "voz.wav", "fonte": os.path.abspath(video)}, pj)
    salvar_json({"fonte": os.path.abspath(video), "fps": fps, "pedacos": mapa}, os.path.join(trab, "mapa.json"))
    # ---- palavras e rascunho das legendas
    palavras = []
    ws = None
    if not sem_corte and c.get("palavras"):
        ws = c["palavras"]
    elif transcricao and os.path.exists(transcricao):
        ws = [{**w, "ini": j == 0} for f in ler_json(transcricao)["frases"] for j, w in enumerate([x for x in f["words"] if x["w"].strip()])]
        try:
            v, _, _ = detectar_voz(video)
            refinar_palavras(ws, v)
        except SystemExit:
            pass
    if ws:
        palavras = mapear_palavras(ws, mapa)
    salvar_json(palavras, os.path.join(src, "palavras.json"))
    if palavras:
        rascunho_automatico(proj, palavras, mapa, duracao, refazer_legendas)
    else:
        print("aviso: sem palavras (vídeo sem fala?): o rascunho da edição não foi feito")
    atalho = criar_atalhos(proj)
    evento(nome_proj, "cortar", "feito", forcar=True)
    print(f"ok: {duracao:.2f} s ({total} quadros a {fps} fps) em {proj}")
    print(f"para renderizar depois: dois cliques em {atalho}")


def refazer(proj, video=None):
    """Refaz o public/video.mp4 de um projeto (depois do modo limpeza), igual ao do montar, sem mexer em mais nada
    (voz, palavras, legendas e edição ficam como estão). Usa o vídeo original e os pedaços do trabalho/mapa.json."""
    proj = os.path.abspath(proj)
    mapa = ler_json(os.path.join(proj, "trabalho", "mapa.json")) if os.path.exists(os.path.join(proj, "trabalho", "mapa.json")) else {}
    pj_arq = os.path.join(proj, "src", "projeto.json")
    pj = ler_json(pj_arq) if os.path.exists(pj_arq) else {}
    if not mapa.get("pedacos"):
        sys.exit("erro: esse projeto não tem o trabalho/mapa.json (não foi montado pelo ./editor cortar montar); não dá para refazer o vídeo.")
    video = video or mapa.get("fonte") or pj.get("fonte")
    if video and not os.path.isfile(video):  # a pasta do Editor mudou de lugar? procura o original pelo nome aqui dentro
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        nome = os.path.basename(video.replace("\\", "/"))
        for pasta in ("meus-videos", "teste"):
            if os.path.isfile(os.path.join(raiz, pasta, nome)):
                video = os.path.join(raiz, pasta, nome)
                break
    if not video or not os.path.isfile(video):
        sys.exit(f"erro: o vídeo original não está mais em {video}. Coloque ele de volta nesse lugar, ou diga onde ele está:\n"
                 f"  ./editor refazer {os.path.basename(proj)} <caminho do vídeo original>")
    meta = info(video)
    fps = mapa.get("fps") or pj.get("fps") or meta["fps"]
    segs = [(round(p["ini"] * fps), round(p["fim"] * fps)) for p in mapa["pedacos"]]
    segs = [(a, b) for a, b in segs if b > a]
    total = sum(b - a for a, b in segs)
    if pj.get("frames") and abs(total - pj["frames"]) > 1:
        print(f"aviso: os pedaços somam {total} quadros e o projeto tem {pj['frames']}.")
    # foi copiado sem recompressão no montar? (vídeo inteiro, H.264, mesmo fps)
    inteiro = len(segs) == 1 and segs[0][0] == 0 and abs(segs[0][1] - round(meta["duracao"] * fps)) <= 1
    pub = os.path.join(proj, "public")
    os.makedirs(pub, exist_ok=True)
    print(f"refazendo o vídeo cortado de {os.path.basename(proj)} a partir do original (leva 1 a 2 minutos)...")
    nome = escrever_video(video, meta, segs, fps, pub, sem_corte=inteiro)
    if pj.get("video") and pj["video"] != nome:
        pj["video"] = nome
        salvar_json(pj, pj_arq)
    print(f"ok: public/{nome} refeito")


# ---------------------------------------------------------------- rascunho da edição (Dynamic Word)
MARCAS = {
    "planos": 'const PLANOS: Plano[] = [plano(0, 1, "nao")]; // PLANOS_AUTOMATICOS',
    "atras": "const ATRAS: Palavra[] = []; // ATRAS_AUTOMATICAS",
    "soltas": "const SOLTAS: Solta[] = []; // SOLTAS_AUTOMATICAS",
    "notif": "const NOTIFICACAO: NotificacaoDef | undefined = undefined; // NOTIFICACAO_AUTOMATICA",
}
UNIDADES = {"ano", "anos", "mil", "milhao", "milhoes", "bilhao", "bilhoes", "real", "reais", "dia", "dias", "hora", "horas", "minuto",
            "minutos", "segundo", "segundos", "mes", "meses", "semana", "semanas", "vez", "vezes", "pessoa", "pessoas", "seguidores",
            "videos", "views", "clientes", "k", "kg", "km", "dolares", "reels"}
# zoom e chicote de cada plano (o ciclo da edição aprovada: aberto, médio e fechado se alternando)
CICLO = [(1.06, "h"), (1.36, "v"), (1.1, "-h"), (1.0, "h"), (1.1, "-h"), (1.06, "v"), (1.0, "h"), (1.06, "-h"), (1.36, "v"),
         (1.0, "h"), (1.1, "-h"), (1.0, "v"), (1.08, "h"), (1.0, "-h")]


def _txt(w):
    return w["w"].strip().replace('"', "").replace("“", "").replace("”", "")


def _forte(w):
    n = norm(w["w"])
    return bool(re.search(r"\d", n)) or (n not in FRACAS and len(n) > 3)


def _frases(pal):
    """quebra a fala em frases: ponto, pausa, frase nova da transcrição; vírgula só se já tiver 3+ palavras.
    Frase com mais de 9 palavras (a transcrição às vezes não põe ponto) é dividida na maior respiração entre as palavras."""
    grupos, g = [], []
    for i, w in enumerate(pal):
        g.append(w)
        t = w["w"].strip()
        prox = pal[i + 1] if i + 1 < len(pal) else None
        fim = bool(re.search(r"[.!?…]$", t)) or (bool(re.search(r"[,;:]$", t)) and len(g) >= 3)
        pausa = prox is not None and (prox["s"] - w["e"] > 0.3 or bool(prox.get("ini")))
        if fim or pausa or prox is None:
            grupos.append(g)
            g = []

    def pode(g, k):  # não separa "passo | a passo" nem "passo a | passo"
        n = [norm(w["w"]) for w in g]
        return not (n[k - 1] == "a" and k >= 2 and k < len(n) and n[k - 2] == n[k]) and not (n[k] == "a" and k + 1 < len(n) and n[k - 1] == n[k + 1])

    def dividir(g):
        if len(g) <= 9:
            return [g]
        ks = [k for k in range(3, len(g) - 2) if pode(g, k)] or list(range(3, len(g) - 2))
        # a maior respiração; empate: depois de uma palavra forte (ela vira a palavra gigante da 1ª parte)
        k = max(ks, key=lambda k: (g[k]["s"] - g[k - 1]["e"]) + (0.03 if _forte(g[k - 1]) else 0))
        return dividir(g[:k]) + dividir(g[k:])
    return [p for g in grupos for p in dividir(g)]


def _escolher(g):
    """a palavra forte da frase: um número (com a unidade: "15 anos", "30%") ou a última palavra com sentido.
    Devolve (índice inicial, índice final) dentro do grupo, ou None."""
    for k, w in enumerate(g):
        if re.search(r"\d", w["w"]):
            fim = k
            if k + 1 < len(g) and norm(g[k + 1]["w"]) in UNIDADES:
                fim = k + 1
            elif k + 2 < len(g) and norm(g[k + 1]["w"]) == "por" and norm(g[k + 2]["w"]).startswith("cento"):
                fim = k + 2
            return k, fim
    for k in range(len(g) - 1, -1, -1):
        if _forte(g[k]):
            if k >= 2 and norm(g[k - 1]["w"]) == "a" and norm(g[k - 2]["w"]) == norm(g[k]["w"]):
                return k - 2, k  # "passo a passo", "dia a dia", "lado a lado"
            return k, k
    return None


def _caixa_gigante(ws):
    partes = [_txt(w) for w in ws]
    if len(ws) >= 3 and norm(ws[1]["w"]) == "por" and norm(ws[2]["w"]).startswith("cento"):
        partes = [partes[0] + "%"] + ([re.sub(r"^cento", "", partes[2])] if norm(ws[2]["w"]) != "cento" else [])
    t = " ".join(x for x in partes if x)
    t = re.sub(r"[,;:]+$", "", t)
    if ws[0].get("ini") and t[1:] == t[1:].lower():
        t = t[:1].lower() + t[1:]
    return t


def rascunho_dw(pal, mapa, duracao):
    """O rascunho da edição: um plano por frase (chicote em toda troca e em todo corte), a palavra forte de cada frase
    gigante ATRÁS da cabeça com o começo da frase em palavrinhas em cima, frases sem palavra forte em palavrinhas soltas,
    e o "comenta …" do fim virando a notificação. É um ponto de partida: a IA revisa frase por frase (referencias/roteiro.md)."""
    frases = _frases(pal)
    # CTA: a frase com "comenta"/"comente" na segunda metade (e a anterior, se for "se você quiser…")
    cta = None
    for k, g in enumerate(frases):
        ns = [norm(w["w"]) for w in g]
        if any(n in ("comenta", "comente", "comentem") for n in ns) and g[0]["s"] > duracao * 0.45:
            cta = k
            if k > 0 and norm(frases[k - 1][0]["w"]) == "se" and g[0]["s"] - frases[k - 1][0]["s"] < 2.5:
                cta = k - 1
            break
    cta_t = frases[cta][0]["s"] - 0.01 if cta is not None else 1e9
    itens = []  # (tipo, grupo, (a, b) da palavra forte, cauda = palavras depois dela, que ficam soltas junto)
    fila = list(frases)
    while fila:
        g = fila.pop(0)
        eh_cta = g[0]["s"] >= cta_t
        esc = None if eh_cta else _escolher(g)
        cauda = []
        if esc:
            resto = g[esc[1] + 1:]
            g = g[: esc[1] + 1]
            if len(resto) > 4:
                fila.insert(0, resto)  # o resto da frase é comprido: vira a próxima frase
            else:
                cauda = resto  # "virando a NOITE · pra terminar um vídeo": palavrinhas enquanto a gigante continua
        if esc and esc[0] > 7:  # começo comprido demais: as primeiras palavras vão soltas
            itens.append(("solta", g[: esc[0] - 6], None, []))
            g = g[esc[0] - 6:]
            esc = (6, 6 + esc[1] - esc[0])
        itens.append(("atras" if esc else "solta", g, esc, cauda))
    # fim de cada peça = começo da próxima frase; a palavra gigante fica pelo menos ~0,25 s na tela
    out = []
    for i, (tipo, g, esc, cauda) in enumerate(itens):
        ini = g[0]["s"]
        prox = itens[i + 1][1][0]["s"] if i + 1 < len(itens) else min(duracao, (cauda or g)[-1]["e"] + 0.6)
        prox = round(min(prox, duracao), 2)
        if prox - ini < 0.15:
            continue  # sobra no fim (um "e aí" depois da última frase): fica de fora
        if tipo == "atras" and prox - g[esc[0]]["s"] < 0.25:
            tipo, g, cauda = "solta", g + cauda, []
        out.append({"tipo": tipo, "g": g, "esc": esc, "ini": ini, "ate": prox})
        if cauda:
            out.append({"tipo": "cauda", "g": cauda, "esc": None, "ini": cauda[0]["s"], "ate": prox})
    # palavrinhas que piscariam (menos de 0,45 s) logo antes de uma palavra gigante entram no começo dela
    for i in range(len(out) - 2, -1, -1):
        o, nx = out[i], out[i + 1]
        if (o["tipo"] in ("solta", "cauda") and nx["tipo"] == "atras" and o["ate"] - o["ini"] < 0.45 and abs(nx["ini"] - o["ate"]) < 0.05
                and nx["esc"][0] + len(o["g"]) <= 8):
            nx["g"] = o["g"] + nx["g"]
            nx["esc"] = (nx["esc"][0] + len(o["g"]), nx["esc"][1] + len(o["g"]))
            nx["ini"] = o["ini"]
            if o["tipo"] == "cauda" and i > 0:
                out[i - 1]["ate"] = round(o["ini"], 2)  # a gigante de antes sai quando a frase nova começa
            del out[i]
    # planos: um por frase, nunca a menos de 0,7 s do anterior; todo corte do vídeo ganha um plano (esconde o pulo)
    cortes = [m["novo_ini"] for m in mapa[1:]] if len(mapa) > 1 else []
    tempos = []
    for o in out:
        t0 = max(0.0, round(o["ini"] - 0.04, 2))
        if o["tipo"] != "cauda" and 0.3 < t0 < duracao - 0.5:
            tempos.append((t0, o))
    planos = [(0.0, None)]
    for t0, o in tempos:
        perto = [c for c in cortes if -0.45 <= c - t0 <= 0.25]
        if perto:
            t0 = perto[0]
        if t0 - planos[-1][0] >= 0.9:
            planos.append((t0, o))
    for c in cortes:
        if all(abs(c - p[0]) > 0.02 for p in planos):
            planos.append((c, None))
    planos.sort(key=lambda x: x[0])
    linhas_pl = ['    plano(0, 1, "nao"), // abertura']
    for n, (t0, o) in enumerate(planos[1:]):
        z, ch = CICLO[n % len(CICLO)]
        if o is not None and cta is not None and o is out[-1]:
            z = 1.0
        rot = " ".join(_txt(w) for w in o["g"][:5]) + ("…" if len(o["g"]) > 5 else "") if o else "corte"
        linhas_pl.append(f'    plano({t0:.2f}, {z}, "{ch}"), // {rot}')
    pal_m = lambda ws: "m(" + ", ".join(f'["{_txt(w)}", {w["s"]:.2f}]' for w in ws) + ")"
    linhas_at, linhas_so = [], []
    primeiro = True
    for o in out:
        g = o["g"]
        if o["tipo"] == "atras":
            a, b = o["esc"]
            ws = g[a: b + 1]
            num = bool(re.search(r"\d", ws[0]["w"]))
            em = ws[0]["s"]
            extra = ""
            if num or (primeiro and em < 3.0):
                extra += ", forte: true"
            if num:
                extra += f", raios: [{em + 0.22:.2f}]"
            primeiro = False
            cima = f", cima: {pal_m(g[:a])}" if a > 0 else ""
            linhas_at.append(f'    {{ palavra: "{_caixa_gigante(ws)}", em: {em:.2f}, ate: {o["ate"]:.2f}{cima}{extra} }},')
        else:
            linhas_so.append(f'    {{ lista: {pal_m(g)}, ate: {o["ate"]:.2f} }},')
    notif = None
    if cta is not None:
        todas = [w for f in frases[cta:] for w in f]
        kc = next(i for i, w in enumerate(todas) if norm(w["w"]) in ("comenta", "comente", "comentem"))
        chave = []
        for w in todas[kc + 1:]:
            n = norm(w["w"])
            if chave and n in ("que", "pra", "para", "e", "eu", "aqui", "ai"):
                break
            chave.append(w)
            if re.search(r"[.!?,;:]$", w["w"].strip()) or len(chave) >= 3:
                break
        palavra = re.sub(r"[.!?,;:]+$", "", " ".join(_txt(w) for w in chave)).lower()
        manda = any(norm(w["w"]) in ("mando", "envio", "mandar", "enviar", "mandei") for w in todas[kc:])
        em_n = frases[cta][0]["s"] + 0.06
        botao = chave[0]["s"] if chave else todas[kc]["s"] + 0.3
        notif = (f'const NOTIFICACAO: NotificacaoDef | undefined = {{ em: {em_n:.2f}, titulo: "comenta “{palavra}”", '
                 f'botao: {{ txt: "{"te mando no direct" if manda else "comentar"}", em: {botao:.2f} }} }};')
    return linhas_pl, linhas_at, linhas_so, notif, len(planos)


def rascunho_automatico(proj, pal, mapa, duracao, refazer=False):
    """Escreve o rascunho em trabalho/rascunho.txt e, se o src/Video.tsx ainda está no modelo (ou com --refazer-rascunho),
    direto nele."""
    pl, at, so, notif, n_pl = rascunho_dw(pal, mapa, duracao)
    blocos = {
        "planos": "const PLANOS: Plano[] = [\n" + "\n".join(pl) + "\n];",
        "atras": "const ATRAS: Palavra[] = [\n" + "\n".join(at) + "\n];",
        "soltas": "const SOLTAS: Solta[] = [\n" + "\n".join(so) + "\n];",
        "notif": notif or MARCAS["notif"],
    }
    txt = os.path.join(proj, "trabalho", "rascunho.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("// rascunho automático da edição (revise frase por frase: referencias/roteiro.md)\n\n" + "\n\n".join(blocos.values()) + "\n")
    rt = os.path.join(proj, "src", "Video.tsx")
    resumo = f"{n_pl} planos, {len(at)} palavras gigantes, {len(so)} linhas de palavrinhas" + (", notificação do fim" if notif else "")
    if os.path.exists(rt):
        s = open(rt, encoding="utf-8").read()
        if refazer and MARCAS["planos"] not in s:
            modelo = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modelo", "src", "Video.tsx")
            shutil.copy2(rt, os.path.join(proj, "trabalho", "Video_antes_do_rascunho.tsx.txt"))
            s = open(modelo, encoding="utf-8").read()
        if all(MARCAS[k] in s for k in ("planos", "atras", "soltas")):
            for k, v in blocos.items():
                s = s.replace(MARCAS[k], v)
            open(rt, "w", encoding="utf-8").write(s)
            print(f"rascunho da edição no src/Video.tsx: {resumo} (cópia em trabalho/rascunho.txt)")
            return
    print(f"rascunho da edição em trabalho/rascunho.txt ({resumo}); o src/Video.tsx já foi editado e ficou como está")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "refazer":
        if len(sys.argv) < 3:
            sys.exit("uso: ./editor refazer <projeto> [vídeo original]")
        refazer(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
        sys.exit(0)
    ap = argparse.ArgumentParser(description="Corte de pausas e repetições (Editor)")
    ap.add_argument("acao", choices=["analisar", "montar"])
    ap.add_argument("video")
    ap.add_argument("arq", help="analisar: transcricao.json · montar: cortes.json (ou - com --sem-corte)")
    ap.add_argument("saida", help="analisar: cortes.json · montar: pasta do projeto")
    ap.add_argument("--pausa", type=float, default=PAUSA, help="silêncio mínimo que sai (s). Padrão 0,3")
    ap.add_argument("--sem-corte", action="store_true")
    ap.add_argument("--transcricao", help="o transcricao.json (com --sem-corte, para gerar palavras e legendas)")
    ap.add_argument("--sem-normalizar", action="store_true", help="não ajusta o volume da voz")
    ap.add_argument("--refazer-rascunho", "--refazer-legendas", dest="refazer_legendas", action="store_true",
                    help="refaz o rascunho no src/Video.tsx mesmo já editado (guarda o anterior em trabalho/)")
    a = ap.parse_args()
    if a.acao == "analisar":
        evento(projeto_de(a.saida), "cortar", "andando", detalhe="procurando pausas e repetições")
        analisar(a.video, a.arq, a.saida, a.pausa)
        evento(projeto_de(a.saida), "cortar", "andando", forcar=True, p=0.3, detalhe="pausas encontradas: falta montar o vídeo")
    else:
        montar(a.video, a.arq, a.saida, a.sem_corte, a.transcricao, not a.sem_normalizar, a.refazer_legendas)
