# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["numpy", "pillow", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Começa um projeto de edição.

  ./editor novo <nome> <video>
      → cria projetos/<nome>/ a partir do modelo, guarda de onde veio o vídeo, mostra as informações
        e gera trabalho/painel_bruto.jpg (um quadro a cada 2 s) para a IA olhar o vídeo antes de editar.
  ./editor info <video>
      → só mostra as informações do vídeo (tamanho, fps, duração, HDR).
"""
import argparse, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from midia import RAIZ, copiar_modelo, criar_atalhos, info, salvar_json


def slug(nome):
    n = unicodedata.normalize("NFD", nome.lower())
    n = "".join(c for c in n if unicodedata.category(c) != "Mn")
    n = re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    return n or "video"


def mostrar(m, video):
    print(f"vídeo: {os.path.basename(video)}")
    print(f"  {m['largura']}×{m['altura']} · {m['fps_real']:g} fps · {m['duracao']:.1f} s · {m['codec']}" + (" · HDR" if m["hdr"] else ""))
    if m["largura"] > m["altura"]:
        print("  aviso: vídeo na horizontal. A Editor edita na vertical (9:16): ele vai ser recortado no centro.")
    if m["hdr"]:
        print("  aviso: gravado em HDR. As cores podem ficar lavadas. Para os próximos: desligar 'Vídeo HDR' na câmera do celular.")
    if not m["audio"]:
        print("  aviso: o vídeo não tem som.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["novo", "info"])
    ap.add_argument("args", nargs="+")
    a = ap.parse_args()
    if a.acao == "info":
        mostrar(info(a.args[0]), a.args[0])
        sys.exit(0)
    if len(a.args) != 2:
        ap.error("uso: projeto.py novo <nome> <video>")
    nome, video = slug(a.args[0]), os.path.abspath(a.args[1])
    m = info(video)
    proj = os.path.join(RAIZ, "projetos", nome)
    novo = not os.path.exists(os.path.join(proj, "package.json"))
    copiar_modelo(proj)
    salvar_json({"video": video, **m}, os.path.join(proj, "trabalho", "fonte.json"))
    atalho = criar_atalhos(proj)
    print(("projeto criado: " if novo else "projeto já existia (nada foi apagado): ") + proj)
    mostrar(m, video)
    from painel import montar, quadros_video
    ims, rot, _ = quadros_video(video, 2.0 if m["duracao"] <= 90 else m["duracao"] / 45)
    montar(ims, rot, os.path.join(proj, "trabalho", "painel_bruto.jpg"))
    t = os.path.join("projetos", nome, "trabalho")
    print("\npróximos passos (rodar na pasta do Editor):")
    print(f'  ./editor transcrever "{video}" {t}/transcricao.json')
    print(f'  ./editor cortar analisar "{video}" {t}/transcricao.json {t}/cortes.json')
    print(f'  ./editor cortar montar "{video}" {t}/cortes.json projetos/{nome}')
    print(f"renderizar depois: dois cliques em {atalho}")
