# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Confere se os efeitos estão MESMO no som do vídeo renderizado (e em que volume).

  ./editor conferir-som <video.mp4> <pasta_do_projeto>

Tira a voz (public/voz.wav) do som final e mede o que sobra: os efeitos (o Editor v3 não usa música). O render e a prévia já rodam isto no fim.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from midia import audio_np

if len(sys.argv) < 3:
    raise SystemExit(__doc__)
video, proj = sys.argv[1], sys.argv[2]
voz_arq = os.path.join(proj, "public", "voz.wav")
if not os.path.exists(voz_arq):
    raise SystemExit(f"erro: não achei {voz_arq}")
SR = 16000
mix = audio_np(video, SR)
voz = audio_np(voz_arq, SR)
n = min(len(mix), len(voz))
mix, voz = mix[:n], voz[:n]
g = float(np.dot(mix, voz) / max(1e-9, np.dot(voz, voz)))  # o render só muda o volume da voz (masterização)
resto = mix - g * voz
h = int(0.05 * SR)
k = n // h
db = lambda x: 20 * np.log10(np.sqrt((x[: k * h].reshape(k, h) ** 2).mean(1)) + 1e-7)
ev, ev_voz = db(resto), db(g * voz)
falando = ev_voz > -45
if not len(ev) or ev.max() < -50:
    print("ATENÇÃO: o som final está SEM efeitos (só a voz). Confira o som={…} do Video.tsx e renderize de novo.")
    sys.exit(0)
# um efeito = o que sobra (sem a voz) sobe ≥ 6 dB acima do fundo daquele trecho (±1 s)
fundo = np.array([np.median(ev[max(0, i - 20): i + 21]) for i in range(len(ev))])
sobe = ev - fundo
picos = []
for i in np.argsort(-sobe):
    if sobe[i] < 6:
        break
    if ev[i] < -50:
        continue
    t = i * 0.05
    if all(abs(t - p) > 0.2 for p in picos):
        picos.append(t)
picos.sort()
dif = float(np.median(ev_voz[falando]) - np.median(ev[falando])) if falando.any() else 0.0
print(f"som: {len(picos)} efeitos que se destacam do fundo" + (f" (em {', '.join(f'{p:.1f}' for p in picos[:24])}{' …' if len(picos) > 24 else ''} s)" if picos else ""))
aviso = " ATENÇÃO: efeitos altos demais, brigando com a voz: baixe com db={-6} ou tire algum." if dif < 8 else ""
print(f"     durante a fala, os efeitos ficam ~{dif:.0f} dB abaixo da voz (normal no Editor, que não tem música: 15 a 35 dB; não precisa mexer).{aviso}")
