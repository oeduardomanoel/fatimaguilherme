# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Painel de progresso do Editor: uma página (http://127.0.0.1:8795, só neste computador) com cada etapa
da edição andando em barras, para a pessoa ver que nada travou.

  ./editor progresso                      liga o painel e mostra o endereço (o Claude abre no navegador do app)
  ./editor progresso --navegador          … e abre no navegador do computador
  ./editor progresso <projeto> <etapa> [andando|feito|erro] [--detalhe "texto"]
                                           o Claude marca uma etapa à mão (ex.: montar a edição)
  ./editor progresso lote edicao|render <projeto> <projeto> …   vários vídeos de uma vez: todos aparecem desde o começo
  ./editor progresso limpar               esvazia o painel
  ./editor progresso parar                desliga o painel

As etapas demoradas (transcrever, cortar, recortar, quadros, prévia, render) se marcam sozinhas.
Como módulo (as ferramentas em Python): from progresso import evento, etapa, projeto_de
O painel é só para olhar: se ele falhar, nada da edição para. Desligar de vez: variável CAPSULA_SEM_PAINEL=1.
"""
import json, os, subprocess, sys, time, urllib.request
from contextlib import contextmanager

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
LOG = os.path.join(RAIZ, ".motor", "progresso.log")
PORTA = int(os.environ.get("CAPSULA_PORTA_PAINEL") or 8795)
ENDERECO = f"http://127.0.0.1:{PORTA}"
_ultimo = {}


def _ativo():
    return os.environ.get("CAPSULA_SEM_PAINEL") != "1" and os.path.isdir(os.path.join(RAIZ, ".motor"))


def projeto_de(caminho):
    """O nome do projeto a partir de um caminho (projetos/<nome>/…); senão, o nome do arquivo."""
    partes = os.path.normpath(os.path.abspath(caminho)).split(os.sep)
    if "projetos" in partes[:-1]:
        return partes[partes.index("projetos") + 1]
    return os.path.splitext(os.path.basename(caminho))[0]


def _gravar(ev):
    try:
        s = os.stat(LOG)
        if time.time() - s.st_mtime > 6 * 3600 or s.st_size > 5_000_000:
            open(LOG, "w").close()
    except OSError:
        pass
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")


def evento(proj, etapa, estado="andando", tipo="edicao", forcar=False, **dados):
    """Anota o andamento. dados: feito, total, unidade, detalhe, p (0–1), pronto. Nunca levanta erro."""
    if not _ativo():
        return
    try:
        agora = time.time()
        ant = _ultimo.get((proj, etapa))
        if not forcar and ant and ant[0] == estado and agora - ant[1] < 1.0:
            return  # no máximo uma linha por segundo
        _ultimo[(proj, etapa)] = (estado, agora)
        ev = {"t": round(agora, 2), "tipo": os.environ.get("CAPSULA_RUN") or tipo, "proj": proj, "etapa": etapa, "estado": estado}
        ev.update({k: v for k, v in dados.items() if v is not None})
        _gravar(ev)
        if estado == "andando" and (not ant or ant[0] != "andando"):
            garantir_servidor()
    except Exception:
        pass


@contextmanager
def etapa(proj, chave, tipo="edicao", **dados):
    """with etapa(proj, "recortar"): … → andando no começo, feito no fim, erro se a ferramenta parar."""
    evento(proj, chave, "andando", tipo, **dados)
    try:
        yield
    except SystemExit as e:
        evento(proj, chave, "feito" if e.code in (0, None) else "erro", tipo, forcar=True)
        raise
    except BaseException:
        evento(proj, chave, "erro", tipo, forcar=True)
        raise
    evento(proj, chave, "feito", tipo, forcar=True)


def _abrir(url, timeout=0.6):
    sem_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with sem_proxy.open(url, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def servidor_vivo():
    try:
        return _abrir(f"{ENDERECO}/ping") == "editor-progresso"
    except Exception:
        return False


def garantir_servidor(esperar=0.0):
    """Liga o servidor do painel se ainda não estiver ligado (fica rodando sozinho, separado desta ferramenta)."""
    if servidor_vivo():
        return True
    node = os.path.join(RAIZ, ".motor", "node", "node.exe" if os.name == "nt" else os.path.join("bin", "node"))
    if not os.path.exists(node):
        return False
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=RAIZ)
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen([node, os.path.join(AQUI, "progresso", "servidor.mjs")], **kw)
    except Exception:
        return False
    fim = time.time() + esperar
    while time.time() < fim:
        time.sleep(0.15)
        if servidor_vivo():
            return True
    return esperar == 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    navegador = "--navegador" in args
    args = [a for a in args if a != "--navegador"]
    detalhe = None
    if "--detalhe" in args:
        i = args.index("--detalhe")
        detalhe = args[i + 1] if i + 1 < len(args) else None
        del args[i : i + 2]
    if not args or args[0] == "abrir":
        if not garantir_servidor(esperar=4):
            print("aviso: não consegui ligar o painel (a edição segue normal; o andamento aparece aqui no chat).")
            sys.exit(0)
        print(f"painel de progresso: {ENDERECO}")
        print("  no app do Claude: abra esse endereço no navegador do app (painel ao lado do chat; Cmd+Shift+B no Mac, Ctrl+Shift+B no Windows)")
        if navegador:
            if sys.platform == "darwin":
                subprocess.run(["open", ENDERECO])
            elif os.name == "nt":
                os.startfile(ENDERECO)  # type: ignore[attr-defined]
            else:
                subprocess.run(["xdg-open", ENDERECO])
        sys.exit(0)
    if args[0] == "parar":
        try:
            _abrir(f"{ENDERECO}/parar")
            print("painel desligado")
        except Exception:
            print("o painel já estava desligado")
        sys.exit(0)
    if args[0] == "limpar":
        _gravar({"t": round(time.time(), 2), "limpar": True})
        print("painel esvaziado")
        sys.exit(0)
    if args[0] == "lote":
        if len(args) < 3 or args[1] not in ("edicao", "render", "teste"):
            raise SystemExit("uso: ./editor progresso lote edicao|render <projeto> <projeto> …")
        if _ativo():
            _gravar({"t": round(time.time(), 2), "tipo": os.environ.get("CAPSULA_RUN") or args[1], "lote": args[2:]})
            garantir_servidor()
        print(f"painel: {len(args) - 2} vídeo(s) na fila · {ENDERECO}")
        sys.exit(0)
    if len(args) < 2:
        raise SystemExit("uso: ./editor progresso <projeto> <etapa> [andando|feito|erro] [--detalhe \"texto\"]")
    proj, chave = projeto_de(args[0]) if os.sep in args[0] or "/" in args[0] else args[0], args[1]
    estado = args[2] if len(args) > 2 else "andando"
    if estado not in ("andando", "feito", "erro", "esperando"):
        raise SystemExit("estado: andando, feito, erro ou esperando")
    evento(proj, chave, estado, forcar=True, detalhe=detalhe)
    print(f"painel: {proj} · {chave} → {estado}")
