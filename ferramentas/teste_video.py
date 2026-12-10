# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Cria o vídeo do teste do Editor: 4 s em pé (1080×1920, 30 fps), fundo claro e um tom baixo no som.
Não tem pessoa nenhuma: serve só para conferir que cada ferramenta roda.  Uso: teste_video.py <saida.mp4>"""
import os, subprocess, sys
import imageio_ffmpeg

saida = sys.argv[1]
os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", "-y",
                "-f", "lavfi", "-i", "color=c=0xE9E6DF:s=1080x1920:r=30:d=4",
                "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=48000:duration=4",
                "-filter:a", "volume=0.15", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-shortest", saida], check=True)
print("ok:", saida)
