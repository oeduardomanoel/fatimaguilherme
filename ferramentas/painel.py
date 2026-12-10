# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "pillow", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Painel de quadros (para a IA "ver" o vídeo de uma vez só).

  ./editor painel video <video> <saida.jpg> [--a-cada 2] [--colunas 5] [--largura 216]
      → um quadro a cada N segundos, com o tempo em cima de cada um (vídeo bruto, prévia ou vídeo final)
  ./editor painel imagens <saida.jpg> img1.jpg img2.jpg ...
      → junta imagens já prontas (ex.: os quadros do quadros.mjs), com o nome em cima
"""
import argparse, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from midia import ffmpeg_exe, info

FONTE = None
for f in ("../modelo/public/fonts/inter-latin-600-normal.woff2",):
    try:
        FONTE = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 16)
    except Exception:
        pass
if FONTE is None:
    FONTE = ImageFont.load_default()


def montar(imagens, rotulos, saida, colunas=5):
    w, h = imagens[0].size
    linhas = (len(imagens) + colunas - 1) // colunas
    S = Image.new("RGB", (w * colunas, (h + 24) * linhas), "white")
    d = ImageDraw.Draw(S)
    for i, (im, r) in enumerate(zip(imagens, rotulos)):
        x, y = (i % colunas) * w, (i // colunas) * (h + 24)
        S.paste(im.resize((w, h)), (x, y + 24))
        d.text((x + 6, y + 4), r, fill="black", font=FONTE)
    S.save(saida, quality=85)
    print(f"ok: {saida} ({len(imagens)} quadros, {S.size[0]}×{S.size[1]})")


def quadros_video(video, a_cada=2.0, largura=216):
    m = info(video)
    alt = int(round(largura * m["altura"] / m["largura"] / 2) * 2)
    tempos = list(np.arange(0.2, max(0.3, m["duracao"] - 0.05), a_cada))
    ims = []
    for t in tempos:
        p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                            "-vf", f"scale={largura}:{alt}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        if len(p.stdout) >= largura * alt * 3:
            ims.append(Image.fromarray(np.frombuffer(p.stdout[: largura * alt * 3], np.uint8).reshape(alt, largura, 3)))
        else:
            ims.append(Image.new("RGB", (largura, alt), "gray"))
    return ims, [f"{t:.1f}s" for t in tempos], m


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["video", "imagens"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--a-cada", type=float, default=2.0)
    ap.add_argument("--colunas", type=int, default=5)
    ap.add_argument("--largura", type=int, default=216)
    a = ap.parse_args()
    if a.modo == "video":
        if len(a.args) != 2:
            ap.error("uso: painel.py video <video> <saida.jpg>")
        ims, rot, m = quadros_video(a.args[0], a.a_cada, a.largura)
        print(f"vídeo: {m['largura']}×{m['altura']} · {m['fps']} fps · {m['duracao']:.1f} s" + (" · HDR" if m["hdr"] else ""))
        montar(ims, rot, a.args[1], a.colunas)
    else:
        saida, arquivos = a.args[0], a.args[1:]
        ims = [Image.open(f).convert("RGB") for f in arquivos]
        rot = [re.sub(r"^[a-z]+_", "", os.path.splitext(os.path.basename(f))[0]) for f in arquivos]
        montar(ims, rot, saida, a.colunas)
