# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "pillow", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Prepara arquivos da pessoa para usar na edição (prints, fotos, gravações de tela, takes).

  ./editor preparar imagem <entrada> <saida.jpg|png> [--largura 1600] [--borrar x,y,w,h ...]
      → reduz, converte (HEIC/PNG/WEBP…) e borra só as regiões pedidas (em pixels da imagem ORIGINAL).
        Mostra o tamanho final (use em largura/altura da peça Print).
  ./editor preparar video <entrada> <saida.mp4> [--altura 1920] [--sem-som]
      → converte para MP4 H.264 (abre em qualquer lugar), sem mexer na cor.
  ./editor preparar quadro <video> <saida.jpg> --em 12.4 [--largura 720]
      → tira UM quadro de um vídeo (do vídeo da pessoa ou de um vídeo de apoio dela) para usar na fila de FOTOS.
        Ex.: ./editor preparar quadro projetos/<nome>/public/video.mp4 projetos/<nome>/public/fotos/1.jpg --em 19.4
  ./editor preparar rosto projetos/<nome> projetos/<nome>/public/fotos/perfil.jpg --em 30.2
      → recorta o ROSTO da pessoa num quadro do vídeo do projeto (usa a cabeça já medida pelo recortar): é a foto
        redonda da NOTIFICACAO do fim. Escolha um segundo em que ela olha para a câmera, de preferência sorrindo.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from midia import info, run


def imagem(ent, sai, largura, regioes):
    from PIL import Image, ImageDraw, ImageFilter
    try:
        im = Image.open(ent)
    except Exception:
        tmp = sai + ".tmp.png"  # HEIC e afins: converte com o ffmpeg
        run(["-v", "error", "-y", "-i", ent, "-frames:v", "1", tmp])
        im = Image.open(tmp)
        os.remove(tmp)
    im = im.convert("RGB")
    for r in regioes:
        x, y, w, h = (int(float(v)) for v in r.split(","))
        folga = max(8, h // 4)  # a borda suave fica para fora do texto
        x, y, w, h = x - folga, y - folga, w + 2 * folga, h + 2 * folga
        raio = max(8, min(w, h) // 3)
        borrada = im.filter(ImageFilter.GaussianBlur(max(12, h // 2)))
        mascara = Image.new("L", im.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle((x, y, x + w, y + h), radius=raio, fill=255)
        mascara = mascara.filter(ImageFilter.GaussianBlur(4))
        im = Image.composite(borrada, im, mascara)
    if im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(sai)), exist_ok=True)
    if sai.lower().endswith(".png"):
        im.save(sai, optimize=True)
    else:
        im.save(sai, quality=90)
    print(f"ok: {sai} ({im.width}×{im.height} px)" + (f" · {len(regioes)} região(ões) borrada(s)" if regioes else ""))
    if regioes and largura < 10000:
        print("  confira o borrão abrindo a imagem (nada pode ficar legível)")


def video(ent, sai, altura, sem_som):
    m = info(ent)
    os.makedirs(os.path.dirname(os.path.abspath(sai)), exist_ok=True)
    escala = f"scale=-2:{altura}" if m["altura"] > altura else "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    som = ["-an"] if sem_som or not m["audio"] else ["-c:a", "aac", "-b:a", "192k"]
    run(["-v", "error", "-y", "-i", ent, "-vf", escala, "-c:v", "libx264", "-preset", "faster", "-crf", "16", "-pix_fmt", "yuv420p",
         "-r", str(m["fps"]), *som, "-movflags", "+faststart", sai])
    m2 = info(sai)
    print(f"ok: {sai} ({m2['largura']}×{m2['altura']} · {m2['fps']} fps · {m2['duracao']:.1f} s)")


def quadro(ent, sai, em, largura):
    """Um quadro do vídeo, sem mexer na cor."""
    from PIL import Image
    if em is None:
        sys.exit("erro: diga o segundo do quadro: --em 12.4")
    m = info(ent)
    if em < 0 or em > m["duracao"]:
        sys.exit(f"erro: o vídeo tem {m['duracao']:.1f} s; --em {em} fica fora dele")
    os.makedirs(os.path.dirname(os.path.abspath(sai)), exist_ok=True)
    tmp = sai + ".tmp.png"
    run(["-v", "error", "-y", "-ss", f"{em:.3f}", "-i", ent, "-frames:v", "1", tmp])
    im = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    if im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    im.save(sai, quality=90)
    print(f"ok: {sai} ({im.width}×{im.height} px, quadro em {em:.2f} s)")
    return im


def rosto(proj, sai, em):
    """Recorte quadrado do rosto num quadro do vídeo do projeto, pela cabeça medida (src/cabeca.json, em 1080×1920)."""
    import json
    from PIL import Image
    if em is None:
        sys.exit("erro: diga o segundo do quadro: --em 30.2 (um momento em que a pessoa olha para a câmera)")
    try:
        cab = json.load(open(os.path.join(proj, "src", "cabeca.json"), encoding="utf-8"))
        pj = json.load(open(os.path.join(proj, "src", "projeto.json"), encoding="utf-8"))
    except Exception:
        sys.exit("erro: não achei src/cabeca.json nesse projeto: rode ./editor recortar <projeto> antes")
    vid = os.path.join(proj, "public", pj.get("video", "video.mp4"))
    if not os.path.exists(vid):
        sys.exit(f"erro: não achei {vid} (projeto limpo? ./editor refazer <projeto>)")
    q = round(em * (cab.get("fps") or pj.get("fps") or 30))
    topo, queixo, cxs = cab.get("topo") or [], cab.get("queixo") or [], cab.get("cx") or []
    if not (0 <= q < len(topo)) or topo[q] < 0 or queixo[q] <= topo[q]:
        if not any(v >= 0 for v in topo):
            sys.exit("erro: a cabeça ainda não foi medida neste projeto: rode ./editor recortar <projeto> antes do preparar rosto")
        sys.exit(f"erro: em {em} s a cabeça não foi medida (a pessoa não aparece nesse quadro?): escolha outro segundo")
    tmp = sai + ".tmp.png"
    os.makedirs(os.path.dirname(os.path.abspath(sai)), exist_ok=True)
    run(["-v", "error", "-y", "-ss", f"{em:.3f}", "-i", vid, "-frames:v", "1", tmp])
    im = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    k = im.width / 1080  # a medida da cabeça é no quadro 1080×1920
    h = (queixo[q] - topo[q]) * k
    lado = max(120, min(1.9 * h, im.width, im.height))
    cx, cy = cxs[q] * k, (topo[q] + queixo[q]) / 2 * k
    x0 = min(max(0, cx - lado / 2), im.width - lado)
    y0 = min(max(0, cy - lado / 2), im.height - lado)
    im = im.crop((round(x0), round(y0), round(x0 + lado), round(y0 + lado))).resize((400, 400), Image.LANCZOS)
    im.save(sai, quality=92)
    print(f"ok: {sai} (400×400 px, rosto em {em:.2f} s)" + ("  · a pessoa está longe neste quadro: prefira um plano mais perto" if h < 110 * k else ""))
    print("  abra a imagem e confira: rosto inteiro, olhando para a câmera, sem olho fechado")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["imagem", "video", "quadro", "rosto"])
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--largura", type=int, default=None)
    ap.add_argument("--em", type=float, default=None, help="segundo do quadro (quadro, rosto)")
    ap.add_argument("--altura", type=int, default=1920)
    ap.add_argument("--borrar", action="append", default=[], help="x,y,largura,altura em px da imagem original")
    ap.add_argument("--sem-som", action="store_true")
    a = ap.parse_args()
    if a.tipo == "imagem":
        imagem(a.entrada, a.saida, a.largura or 1600, a.borrar)
    elif a.tipo == "quadro":
        quadro(a.entrada, a.saida, a.em, a.largura or 720)
    elif a.tipo == "rosto":
        rosto(a.entrada, a.saida, a.em)
    else:
        video(a.entrada, a.saida, a.altura, a.sem_som)
