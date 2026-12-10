# Funções comuns de mídia do Editor.
# O ffmpeg vem embutido pelo pacote imageio-ffmpeg (funciona igual no Mac e no Windows, sem instalar nada no sistema).
import json, os, re, shutil, subprocess, sys, wave
import numpy as np

# No Windows, a saída para a IA (pipe) usa cp1252 e quebra com acentos/setas: força UTF-8
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)  # pasta do Editor


def ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args, **kw):
    """Roda o ffmpeg com os argumentos dados (sem o executável)."""
    return subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostdin", *args], check=True, **kw)


def info(video):
    """Duração (s), fps, largura, altura (já considerando a rotação), se tem áudio e se é HDR."""
    if not os.path.exists(video):
        raise SystemExit(f"erro: não achei o arquivo {video}")
    p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostdin", "-i", video], capture_output=True, text=True, encoding="utf-8", errors="replace")
    err = p.stderr
    dur = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", err)
    dur = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3]) if dur else 0.0
    vline = next((l for l in err.splitlines() if "Video:" in l), "")
    if not vline:
        raise SystemExit(f"erro: {video} não parece ser um vídeo")
    wh = re.search(r", (\d{2,5})x(\d{2,5})", vline)
    fps = re.search(r"([\d.]+) fps", vline) or re.search(r"([\d.]+) tbr", vline)
    rot = re.search(r"rotation of (-?[\d.]+)", err) or re.search(r"rotate\s*:\s*(-?\d+)", err)
    w, h = (int(wh[1]), int(wh[2])) if wh else (1080, 1920)
    if rot and abs(float(rot[1])) % 180 == 90:
        w, h = h, w
    fps_real = float(fps[1]) if fps else 30.0
    return {
        "duracao": round(dur, 3),
        "fps_real": fps_real,
        "fps": fps_padrao(fps_real),
        "largura": w,
        "altura": h,
        "audio": any("Audio:" in l for l in err.splitlines()),
        "hdr": ("arib-std-b67" in vline) or ("smpte2084" in vline),
        "codec": (re.search(r"Video: (\w+)", vline) or [None, "?"])[1],
    }


def fps_padrao(f):
    """29,97 → 30; 59,94 → 60; 23,976 → 24 (o Remotion trabalha melhor com fps inteiro)."""
    for p in (24, 25, 30, 48, 50, 60, 120):
        if abs(f - p) < 0.6:
            return p
    return max(1, round(f))


def audio_np(video, sr=16000, ss=None, t=None, canais=1):
    """Áudio do vídeo como numpy float32 (mono por padrão; com canais=2 devolve [amostras, 2])."""
    args = []
    if ss is not None:
        args += ["-ss", f"{ss:.4f}"]
    args += ["-i", video]
    if t is not None:
        args += ["-t", f"{t:.4f}"]
    args += ["-vn", "-ac", str(canais), "-ar", str(sr), "-f", "f32le", "-"]
    p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", *args], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, dtype=np.float32)
    return a.reshape(-1, canais) if canais > 1 else a


def loudness(a, sr=48000):
    """Mede a loudness integrada (LUFS) e o pico real (dBTP) com o filtro ebur128 do ffmpeg."""
    a = np.ascontiguousarray(a, dtype=np.float32)
    canais = a.shape[1] if a.ndim == 2 else 1
    p = subprocess.run(
        [ffmpeg_exe(), "-hide_banner", "-nostdin", "-f", "f32le", "-ar", str(sr), "-ac", str(canais), "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
        input=a.tobytes(), capture_output=True,
    )
    err = p.stderr.decode("utf-8", "replace")
    resumo = err[err.rfind("Summary:"):] if "Summary:" in err else err
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", resumo)
    tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", resumo)
    lufs = float(i[1]) if i and i[1] != "-inf" else -70.0
    pico = float(tp[1]) if tp and tp[1] != "-inf" else -70.0
    return lufs, pico


def limitar(a, sr=48000, teto_db=-1.5):
    """Segura só os picos (limitador transparente do ffmpeg). Não muda o timbre da voz."""
    a = np.ascontiguousarray(a, dtype=np.float32)
    canais = a.shape[1] if a.ndim == 2 else 1
    lim = 10 ** (teto_db / 20)
    for extra in (":latency=1", ""):
        p = subprocess.run(
            [ffmpeg_exe(), "-hide_banner", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(canais), "-i", "-",
             "-af", f"alimiter=limit={lim:.4f}:attack=5:release=60:level=0{extra}", "-f", "f32le", "-ar", str(sr), "-ac", str(canais), "-"],
            input=a.tobytes(), capture_output=True,
        )
        if p.returncode == 0:
            out = np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, canais)
            if a.ndim == 1:
                out = out[:, 0]
            if len(out) >= len(a):
                return out[: len(a)].copy()
            pad = np.zeros_like(a)
            pad[: len(out)] = out
            return pad
    return np.clip(a, -lim, lim)


def salvar_wav(a, caminho, sr=48000, bits=24):
    """Grava numpy float32 ([amostras] ou [amostras, canais]) em WAV PCM 16 ou 24 bits."""
    a = np.clip(np.asarray(a, dtype=np.float32), -1.0, 1.0)
    if a.ndim == 1:
        a = a[:, None]
    canais = a.shape[1]
    if bits == 16:
        dados = (a * 32767.0).round().astype("<i2").tobytes()
    else:
        i32 = (a * 8388607.0).round().astype("<i4")
        dados = i32.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(caminho, "wb") as w:
        w.setnchannels(canais)
        w.setsampwidth(bits // 8)
        w.setframerate(sr)
        w.writeframes(dados)


def ler_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def salvar_json(obj, p, indent=1):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)


def caminho_concat(p):
    """Caminho para a lista do concat do ffmpeg (barras normais, aspas simples escapadas) — funciona no Windows."""
    p = os.path.abspath(p).replace("\\", "/")
    return "file '" + p.replace("'", "'\\''") + "'"


def copiar_modelo(destino):
    """Cria a pasta do projeto a partir de modelo/ (sem node_modules). Não apaga nada que já exista."""
    modelo = os.path.join(RAIZ, "modelo")
    if not os.path.isdir(modelo):
        raise SystemExit(f"erro: não achei a pasta do modelo em {modelo}")
    for raiz, pastas, arquivos in os.walk(modelo):
        pastas[:] = [d for d in pastas if d not in ("node_modules", "out", ".remotion")]
        rel = os.path.relpath(raiz, modelo)
        alvo = os.path.join(destino, rel) if rel != "." else destino
        os.makedirs(alvo, exist_ok=True)
        for a in arquivos:
            d = os.path.join(alvo, a)
            if not os.path.exists(d):
                shutil.copy2(os.path.join(raiz, a), d)
    os.makedirs(os.path.join(destino, "trabalho"), exist_ok=True)


ATALHO_MAC = """#!/bin/bash
# Dê dois cliques para renderizar este vídeo (Editor · @eduardosantos.ia). O vídeo pronto vai para a pasta prontos/ do Editor.
# As escolhas (resolução, fps, qualidade) ficam em trabalho/render.json — peça para a IA mudar.
cd "$(dirname "$0")" || exit 1
clear
ACORDADO=""; command -v caffeinate >/dev/null && ACORDADO="caffeinate -i"   # o Mac não dorme enquanto renderiza
$ACORDADO ../../editor render "$PWD"
echo
read -n 1 -s -r -p "Aperte qualquer tecla para fechar."
"""

ATALHO_WIN = """@echo off
rem De dois cliques para renderizar este video (Editor - @eduardosantos.ia). O video pronto vai para a pasta prontos do Editor.
rem As escolhas (resolucao, fps, qualidade) ficam em trabalho\\render.json - peca para a IA mudar.
chcp 65001 >nul
cd /d "%~dp0"
set "PATH=%~dp0..\\..\\.motor\\node;%PATH%"
title Editor - renderizando
where node >nul 2>nul || (echo Nao achei o Node.js do Editor. Peca para a sua IA rodar: ./editor instalar & pause & exit /b 1)
node ..\\..\\ferramentas\\renderizar.mjs %*
echo.
pause
"""


def criar_atalhos(proj):
    """Cria o arquivo de dois cliques para renderizar (Renderizar.command no Mac, Renderizar.bat no Windows).
    Criado aqui no computador (e não baixado), o Mac não bloqueia com o aviso de "desenvolvedor não identificado"."""
    import stat, sys
    if sys.platform == "win32":
        p = os.path.join(proj, "Renderizar.bat")
        with open(p, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(ATALHO_WIN)
    else:
        nome = "Renderizar.command" if sys.platform == "darwin" else "renderizar.sh"
        p = os.path.join(proj, nome)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(ATALHO_MAC)
        os.chmod(p, os.stat(p).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return p
