# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["mediapipe>=0.10.14", "numpy", "pillow", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Recorta a pessoa do fundo, quadro a quadro (as palavras gigantes passam ATRÁS da cabeça), e mede a cabeça.

  ./editor recortar <pasta_do_projeto>                 o vídeo inteiro (o normal: no Dynamic Word quase tudo usa)
  ./editor recortar <pasta_do_projeto> 1.2-3.0 12.4-14.2 [--margem 0.15]    só esses trechos (segundos da edição)

Saída: public/mask/<quadro>.png (540×960, alfa = pessoa), src/mascaras.json (quais quadros têm máscara)
e src/cabeca.json: em cada quadro, o TOPO da cabeça, o QUEIXO e o centro do rosto (em 1080×1920). É com isso que
a <Edicao> põe cada peça no lugar sozinha (palavra atrás da cabeça, palavrinhas no peito ou acima, listas).
No fim mostra a área livre deste vídeo: quanto espaço tem ACIMA da cabeça e no PEITO.
Modelo: selfie_multiclass_256x256.tflite (MediaPipe, licença Apache 2.0), roda no computador, sem internet.
"""
import argparse, os, subprocess, sys
os.environ.setdefault("GLOG_minloglevel", "2")  # menos mensagens técnicas do MediaPipe
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from midia import ffmpeg_exe, ler_json, salvar_json
from progresso import evento, projeto_de

MODELO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "selfie_multiclass_256x256.tflite")
W, H = 540, 960


def juntar(faixas):
    faixas = sorted(faixas)
    out = []
    for a, b in faixas:
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def carregar_mediapipe():
    """Carrega o MediaPipe sem o matplotlib.
    O MediaPipe importa o matplotlib só para desenhar gráficos (que o Editor não usa), e o matplotlib, ao abrir,
    pede ao sistema a lista de fontes: em alguns Macs (macOS 27) essa lista volta vazia e ele quebra
    ("ValueError: not enough values to unpack"). Um matplotlib "de mentira" resolve, deixa a 1ª vez ~20 s mais
    rápida e não cria nada fora da pasta. Se um MediaPipe futuro precisar do de verdade, cai no modo normal."""
    import types
    falsos = []
    if "matplotlib" not in sys.modules:
        m = types.ModuleType("matplotlib")
        m.__path__ = []
        m.pyplot = types.ModuleType("matplotlib.pyplot")
        sys.modules["matplotlib"], sys.modules["matplotlib.pyplot"] = m, m.pyplot
        falsos = ["matplotlib", "matplotlib.pyplot"]
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
    except Exception:
        if not falsos:
            raise
        for k in [k for k in sys.modules if k.split(".")[0] in ("matplotlib", "mpl_toolkits", "mediapipe")]:
            del sys.modules[k]
        motor = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".motor")
        os.environ.setdefault("MPLCONFIGDIR", os.path.join(motor, "cache-matplotlib"))
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
    return mp, BaseOptions, vision


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto", nargs="?")
    ap.add_argument("trechos", nargs="*", help="ex.: 1.2-3.0 (segundos da edição)")
    ap.add_argument("--margem", type=float, default=0.15)
    ap.add_argument("--preparar", action="store_true", help="só instala e testa o recorte (usado na instalação)")
    a = ap.parse_args()
    if a.preparar:
        mp, BaseOptions, vision = carregar_mediapipe()
        with vision.ImageSegmenter.create_from_options(
            vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_buffer=open(MODELO, "rb").read()), output_confidence_masks=True)
        ) as seg:
            seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.zeros((H, W, 3), np.uint8)))
        print("ok: recorte pronto")
        return
    if not a.projeto:
        ap.error("informe a pasta do projeto, ex.: projetos/meu-video (e, se quiser, só alguns trechos: 1.2-3.0)")
    pj = ler_json(os.path.join(a.projeto, "src", "projeto.json"))
    fps = pj["fps"]
    video = os.path.join(a.projeto, "public", pj["video"])
    if not os.path.exists(video):
        raise SystemExit(f"erro: não achei {video}. Rode o cortar.py montar antes.")
    total_q = pj.get("frames") or round(pj["duracao"] * fps)
    pedidas = []
    for r in a.trechos:
        x, y = (float(v.replace(",", ".")) for v in r.split("-", 1))
        q0 = max(0, int(np.floor((x - a.margem) * fps)))
        q1 = min(total_q, int(np.ceil((y + a.margem) * fps)))
        if q1 > q0:
            pedidas.append([q0, q1])
    if not a.trechos:
        pedidas = [[0, total_q]]
        print(f"recortando o vídeo inteiro ({total_q} quadros; leva ~{max(1, round(total_q / 1500))} min)...")
    pedidas = juntar(pedidas)
    proj = projeto_de(os.path.join(a.projeto, "src"))
    tot = sum(q1 - q0 for q0, q1 in pedidas)
    evento(proj, "recortar", "andando", feito=0, total=tot, unidade="quadros")
    _gancho = sys.excepthook
    sys.excepthook = lambda *x: (evento(proj, "recortar", "erro", forcar=True), _gancho(*x))
    mp, BaseOptions, vision = carregar_mediapipe()
    with vision.ImageSegmenter.create_from_options(
        vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_buffer=open(MODELO, "rb").read()), output_confidence_masks=True)
    ) as seg:
        feito, medidas = recortar(seg, mp, a.projeto, video, fps, pedidas, lambda n: evento(proj, "recortar", "andando", feito=n, total=tot, unidade="quadros"))
    mj = os.path.join(a.projeto, "src", "mascaras.json")
    antes = ler_json(mj) if os.path.exists(mj) else {"fps": fps, "trechos": []}
    trechos = juntar([list(t) for t in antes.get("trechos", [])] + pedidas) if antes.get("fps") == fps else pedidas
    salvar_json({"fps": fps, "trechos": trechos}, mj, indent=None)
    salvar_cabeca(a.projeto, fps, total_q, medidas)
    evento(proj, "recortar", "feito", forcar=True, feito=tot, total=tot, unidade="quadros")
    print(f"ok: {feito} máscaras em public/mask")


def suavizar(v):
    """mediana de 7 quadros (tira os saltos de 1 quadro) — só onde tem medida"""
    v = np.array(v, float)
    out = v.copy()
    for i in range(len(v)):
        j = v[max(0, i - 3): i + 4]
        j = j[j >= 0]
        out[i] = np.median(j) if len(j) and v[i] >= 0 else -1
    return [int(round(x)) if x >= 0 else -1 for x in out]


def salvar_cabeca(projeto, fps, total_q, medidas):
    """src/cabeca.json: topo, queixo e cx por quadro (−1 = sem medida). Junta com o que já existia."""
    cj = os.path.join(projeto, "src", "cabeca.json")
    antes = ler_json(cj) if os.path.exists(cj) else {}
    base = {k: list(antes.get(k, [])) for k in ("topo", "queixo", "cx")} if antes.get("fps") == fps else {"topo": [], "queixo": [], "cx": []}
    for k in base:
        base[k] = (base[k] + [-1] * total_q)[:total_q]
    for q, (topo, queixo, cx) in medidas.items():
        if 0 <= q < total_q:
            base["topo"][q], base["queixo"][q], base["cx"][q] = topo, queixo, cx
    for k in base:
        base[k] = suavizar(base[k])
    salvar_json({"fps": fps, **base}, cj, indent=None)
    t = [x for x in base["topo"] if x >= 0]
    qx = [x for x in base["queixo"] if x >= 0]
    if t and qx:
        topo, queixo = int(np.median(t)), int(np.median(qx))
        acima, peito = topo - 300, 1470 - queixo
        print(f"cabeça (posição típica, zoom 1,0): topo y {topo} · queixo y {queixo}")
        print(f"  área livre: {max(0, acima)} px ACIMA da cabeça (y 300–{topo}) · {max(0, peito)} px no PEITO (y {queixo}–1470)")
        if peito < 160:
            print("  peito pequeno (a pessoa gravou bem perto): listas e palavrinhas vão sozinhas para cima da cabeça.")
        if acima < 200:
            print("  pouco espaço acima da cabeça (a pessoa está alta no quadro): a palavra gigante fica menor e a câmera não aproxima tanto.")
    else:
        print("aviso: não achei o rosto neste vídeo; as peças vão para as posições padrão (confira no painel de quadros).")


def recortar(seg, mp, projeto, video, fps, pedidas, aviso=lambda n: None):
    pasta = os.path.join(projeto, "public", "mask")
    os.makedirs(pasta, exist_ok=True)
    feito = 0
    medidas = {}
    for q0, q1 in pedidas:
        n = q1 - q0
        p = subprocess.Popen(
            [ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", "-ss", f"{q0 / fps:.6f}", "-i", video, "-frames:v", str(n),
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE,
        )
        anterior = None
        topos = []
        for k in range(n):
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            im = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            cm = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im))).confidence_masks
            m = np.squeeze(1 - cm[0].numpy_view()).astype(np.float32)  # classe 0 = fundo
            # cabeça: classes 1 (cabelo) e 3 (pele do rosto). topo = 1ª linha com cabelo/rosto; queixo = última linha
            # com pele do rosto (o pescoço é outra classe); cx = centro do rosto
            rosto = np.squeeze(cm[3].numpy_view()) > 0.5
            cab = rosto | (np.squeeze(cm[1].numpy_view()) > 0.5)
            lc = np.nonzero(cab.sum(1) > 3)[0]
            lr = np.nonzero(rosto.sum(1) > 6)[0]
            if len(lc) and len(lr):
                cols = np.nonzero(rosto.any(0))[0]
                medidas[q0 + k] = (int(lc[0]) * 1920 // H, int(lr[-1]) * 1920 // H, int(cols.mean()) * 1080 // W)
            m = np.clip((m - 0.15) / 0.7, 0, 1)
            if anterior is not None:
                m = 0.6 * m + 0.4 * anterior  # suaviza no tempo (sem tremer)
            anterior = m
            linhas = np.nonzero((m[:, int(W * 0.3):int(W * 0.7)] > 0.5).mean(1) > 0.08)[0]  # 1ª linha com pessoa no meio da tela
            if len(linhas):
                topos.append(int(linhas[0]) * 1920 // H)
            alfa = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
            rgba = Image.new("RGBA", (W, H), (255, 255, 255, 0))
            rgba.putalpha(alfa)
            rgba.save(os.path.join(pasta, f"{q0 + k}.png"), optimize=True)
            feito += 1
            aviso(feito)
        p.stdout.close()
        p.wait()
        if topos:
            cab = int(np.median(topos))
            print(f"  {q0 / fps:.2f}–{q1 / fps:.2f} s ok ({n} quadros) · topo da pessoa ≈ y {cab}")
        else:
            print(f"  {q0 / fps:.2f}–{q1 / fps:.2f} s ok ({n} quadros)")
    return feito, medidas


if __name__ == "__main__":
    main()
