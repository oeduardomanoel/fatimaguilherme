# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper>=1.1", "numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Transcreve a fala palavra por palavra (pt-BR), no próprio computador.

Uso:
  ./editor transcrever <video> <saida.json> [--modelo turbo|small] [--termos "Claude, Remotion"]
  ./editor transcrever --preparar [--modelo small]   (só baixa o modelo; usado na instalação)

O modelo escolhido no --preparar vira o padrão deste computador (fica em ferramentas/config.json).
Grava um JSON com: duracao, fps, largura, altura e a lista de frases com as palavras e seus tempos.
"""
import argparse, json, os, re, sys
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from midia import audio_np, info, salvar_json
from progresso import evento, projeto_de

MODELOS = {"turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "small": "small"}
CONFIG = os.path.join(AQUI, "config.json")

# Windows com nome de usuário com acento: guarda os modelos num caminho sem acento
if sys.platform == "win32":
    hf = os.environ.get("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface")
    if not hf.isascii():
        os.environ["HF_HOME"] = os.path.join(os.environ.get("PUBLIC", r"C:\Users\Public"), "editor-modelos")


def config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


ap = argparse.ArgumentParser()
ap.add_argument("video", nargs="?")
ap.add_argument("saida", nargs="?")
ap.add_argument("--modelo", default=None, help="turbo (melhor), small (mais leve) ou o caminho de uma pasta de modelo. Padrão: o da instalação")
ap.add_argument("--termos", default="Claude, Claude Code, Instagram, Reels, YouTube")
ap.add_argument("--idioma", default="pt")
ap.add_argument("--preparar", action="store_true")
a = ap.parse_args()
nome_modelo = a.modelo or config().get("modelo_transcricao", "turbo")

from faster_whisper import WhisperModel
try:
    modelo = WhisperModel(MODELOS.get(nome_modelo, nome_modelo), device="cpu", compute_type="int8")
except Exception as e:
    print(f"erro: não consegui carregar/baixar o modelo de transcrição '{nome_modelo}'.")
    print(f"  motivo: {str(e).splitlines()[0][:200] if str(e) else type(e).__name__}")
    if nome_modelo == "turbo":
        print("  tente o modelo menor: ./editor transcrever --preparar --modelo small")
    sys.exit(1)
if a.preparar:
    c = config()
    c["modelo_transcricao"] = nome_modelo
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    print(f"ok: modelo de transcrição pronto ({nome_modelo}) — agora é o padrão deste computador")
    sys.exit(0)
if not a.video or not a.saida:
    ap.error("informe o vídeo e o arquivo de saída")

meta = info(a.video)
PROJ = projeto_de(a.saida)
total_s = max(1, round(meta.get("duracao") or 0))
evento(PROJ, "transcrever", "andando", feito=0, total=total_s, unidade="s de fala")
_gancho = sys.excepthook
sys.excepthook = lambda *x: (evento(PROJ, "transcrever", "erro", forcar=True), _gancho(*x))
audio = audio_np(a.video, 16000)
segs, _ = modelo.transcribe(
    audio, language=a.idioma, word_timestamps=True, beam_size=5,
    vad_filter=False, initial_prompt=a.termos,
)
def juntar_numeros(ps):
    """'R' '$47' ',00' → 'R$ 47' · '1.' '500' → '1.500' (o Whisper quebra dinheiro e milhar em pedaços)."""
    out = []
    for w in ps:
        t = w["w"]
        if out and re.fullmatch(r"[,.]0{2}[.,!?]?", t):  # ",00" solto: some (fica no fim da palavra anterior)
            out[-1]["e"] = w["e"]
            out[-1]["w"] += t[3:] if len(t) > 3 else ""
            continue
        if out and out[-1]["w"] == "R" and t == "$":
            out[-1]["w"] = "R$"
            out[-1]["e"] = w["e"]
            continue
        if out and out[-1]["w"] in ("R", "R$") and re.match(r"^\$?\d", t):
            out[-1]["w"] = "R$ " + t.lstrip("$")
            out[-1]["e"] = w["e"]
            out[-1]["p"] = min(out[-1]["p"], w["p"])
            continue
        if out and re.fullmatch(r"\d{1,3}[.,]", out[-1]["w"]) and re.match(r"^\d{3}", t):
            out[-1]["w"] += t
            out[-1]["e"] = w["e"]
            continue
        out.append(dict(w))
    return out


frases = []
for s in segs:
    palavras = juntar_numeros([{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 2)} for w in (s.words or [])])
    frases.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": palavras})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
    evento(PROJ, "transcrever", "andando", feito=min(total_s, round(s.end)), total=total_s, unidade="s de fala")
salvar_json({**meta, "frases": frases}, a.saida)
evento(PROJ, "transcrever", "feito", forcar=True, feito=total_s, total=total_s, unidade="s de fala")
duvidosas = [w for f in frases for w in f["words"] if w["p"] < 0.5]
if duvidosas:
    print("palavras com baixa confiança (confira):", ", ".join(f'{w["w"]}@{w["s"]}' for w in duvidosas[:30]))
print("ok:", a.saida)
print("(os tempos acima são aproximados: os tempos que valem para a edição ficam em src/palavras.json depois do cortar montar)")
