#!/usr/bin/env python3
"""Desenha telas no Google Stitch: guarda a chave, envia referências, gera e baixa.

A chave fica em um arquivo pessoal, fora do projeto. Só vai para stitch.googleapis.com e nunca é exibida.
"""

import argparse
import base64
import getpass
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

URL = "https://stitch.googleapis.com/mcp/v2"
TIPOS = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
LIMITE = 10 * 1024 * 1024
DESTINO = Path(".stitch")
PROJETO = DESTINO / "projeto.json"
CHAVE = Path.home() / ".config" / "blueprint" / "stitch-chave"
AVISO = ("Sua chave fica guardada só neste computador. Ela não aparece na conversa nem entra no projeto "
         "ou no GitHub. É enviada apenas ao Google, para usar o Stitch.")
PEDIDO = "Cole a chave de API do Stitch:"


class Erro(Exception):
    pass


class SemRedirecionar(urllib.request.HTTPRedirectHandler):
    """Um redirecionamento levaria a chave para outro endereço."""

    def redirect_request(self, *args):
        return None


class SemChave(Erro):
    pass


def ler_chave():
    try:
        return CHAVE.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        raise SemChave("nenhuma chave do Stitch neste computador; use o comando guardar")


def chamar(ferramenta, _chave=None, **argumentos):
    chave = _chave or ler_chave()
    corpo = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": ferramenta, "arguments": argumentos}}
    req = urllib.request.Request(URL, json.dumps(corpo).encode(), {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "X-Goog-Api-Key": chave,
    })
    try:
        with urllib.request.build_opener(SemRedirecionar()).open(req, timeout=60) as r:
            texto = r.read().decode("utf-8")
        if not texto.lstrip().startswith("{"):
            texto = [l[5:] for l in texto.splitlines() if l.startswith("data:")][-1]
        resposta = json.loads(texto)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise SemChave("o Stitch recusou a chave; confira se ela foi copiada inteira")
        detalhe = e.read().decode("utf-8", "replace")[:300].replace(chave, "***")
        raise Erro(f"{ferramenta}: HTTP {e.code} {detalhe}")
    except (OSError, ValueError, IndexError) as e:
        raise Erro(f"{ferramenta}: {type(e).__name__}")
    resultado = resposta.get("result", {})
    if "error" in resposta or resultado.get("isError"):
        detalhe = json.dumps(resposta.get("error") or resultado.get("content"), ensure_ascii=False)
        raise Erro(f"{ferramenta}: {detalhe[:300].replace(chave, '***')}")
    return resultado


def testar(chave=None):
    chamar("project_list", _chave=chave, pageSize=1)


def verificar(args):
    testar()
    print("[OK] já há uma chave válida neste computador")


def janela():
    """Pede a chave em uma janela com o texto escondido. Devolve None se não der para abrir."""
    texto = f"{AVISO}\n\n{PEDIDO}"
    if sys.platform == "darwin":
        r = subprocess.run(["osascript", "-e", f'display dialog "{texto}" default answer "" with hidden answer '
                            'with title "Google Stitch"', "-e", "text returned of result"],
                           capture_output=True, text=True)
        return r.stdout.strip()
    if sys.platform != "win32" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return None
    try:
        import tkinter
        from tkinter import simpledialog
        raiz = tkinter.Tk()
        raiz.withdraw()
        raiz.attributes("-topmost", True)
        valor = simpledialog.askstring("Google Stitch", texto, show="*", parent=raiz)
        raiz.destroy()
        return (valor or "").strip()
    except Exception:  # sem tkinter ou sem acesso à tela
        pass
    if shutil.which("zenity"):
        comando = ["zenity", "--entry", "--hide-text", "--title=Google Stitch", f"--text={texto}"]
    elif shutil.which("kdialog"):
        comando = ["kdialog", "--title", "Google Stitch", "--password", texto]
    else:
        return None
    return subprocess.run(comando, capture_output=True, text=True).stdout.strip()


def guardar(args):
    if args.arquivo:
        chave = args.arquivo.read_text(encoding="utf-8").strip()
    elif args.terminal:
        print(AVISO)
        chave = getpass.getpass(f"{PEDIDO} (o texto não aparece) ").strip()
    else:
        chave = janela()
        if chave is None:
            print("[TERMINAL] não dá para abrir uma janela aqui. O usuário deve rodar no terminal dele:\n"
                  f'python3 "{Path(__file__).resolve()}" guardar --terminal')
            return 4
    if not chave:
        raise Erro("nenhuma chave informada. Nada foi guardado.")
    if not re.fullmatch(r"[!-~]+", chave):
        raise Erro("isso não parece uma chave: há espaços ou acentos. Nada foi guardado.")
    testar(chave)
    CHAVE.parent.mkdir(parents=True, exist_ok=True)
    CHAVE.unlink(missing_ok=True)
    with os.fdopen(os.open(CHAVE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        f.write(chave + "\n")
    print(f"[OK] chave testada e guardada em {CHAVE}")


def apagar(args):
    CHAVE.unlink(missing_ok=True)
    print("[OK] chave apagada deste computador. Para cancelá-la de vez, apague-a também no site do Stitch.")


def projeto_atual():
    try:
        return json.loads(PROJETO.read_text(encoding="utf-8"))["projectId"]
    except FileNotFoundError:
        raise Erro("este projeto ainda não tem telas no Stitch; use o comando criar")
    except (ValueError, KeyError, TypeError):
        raise Erro(f"{PROJETO} está inválido")


def criar(args):
    if PROJETO.exists():
        raise Erro(f"já existe um projeto do Stitch em {PROJETO}")
    dados = chamar("project_create", title=args.titulo).get("structuredContent", {})
    projeto = dados["name"].removeprefix("projects/")
    DESTINO.mkdir(exist_ok=True)
    PROJETO.write_text(json.dumps({"projectId": projeto}) + "\n", encoding="utf-8")
    print(f"[OK] https://stitch.withgoogle.com/projects/{projeto}")


def enviar(args):
    projeto = projeto_atual()
    tipo = TIPOS.get(args.imagem.suffix.lower())
    if not tipo:
        raise Erro(f"use uma imagem {', '.join(TIPOS)}")
    if not args.imagem.is_file():
        raise Erro(f"imagem não encontrada: {args.imagem}")
    if args.imagem.stat().st_size > LIMITE:
        raise Erro("a imagem passa de 10 MB; reduza antes de enviar")
    nome = re.sub(r"[^a-z0-9]+", "-", args.imagem.stem.lower()).strip("-") or "referencia"
    caminho = f"referencias/{nome}{args.imagem.suffix.lower()}"
    dados = base64.b64encode(args.imagem.read_bytes()).decode()
    chamar("file_save", projectId=projeto,
           files=[{"path": caminho, "mimeType": tipo, "data": dados}])
    chamar("canvas_add", projectId=projeto, sourceUri=caminho, sourceType="IMAGE", title="Referência")
    print(f"[OK] enviada. Use em gerar: --referencia {caminho}")


def paginas(ferramenta, campo, projeto):
    itens, token = [], None
    while True:
        extra = {"pageToken": token} if token else {}
        dados = chamar(ferramenta, projectId=projeto, **extra).get("structuredContent", {})
        itens += dados.get(campo, [])
        token = dados.get("nextPageToken")
        if not token:
            return itens


def ler_arquivo(projeto, caminho):
    dados = chamar("file_get", projectId=projeto, paths=[caminho]).get("structuredContent", {})
    arquivos = dados.get("fileEntries") or dados.get("files") or [{}]
    if "content" not in arquivos[0]:
        raise Erro(f"o Stitch não devolveu o conteúdo de {caminho}")
    return arquivos[0]["content"]


def baixar_tela(projeto, no, nome):
    pasta = DESTINO / "designs"
    (pasta / f"{nome}.html").write_text(ler_arquivo(projeto, no["sourceUri"]), encoding="utf-8")
    captura = chamar("file_render", projectId=projeto, path=no["sourceUri"], widthPx=no.get("width") or 390)
    for parte in captura.get("content", []):
        if parte.get("type") == "image":
            extensao = "webp" if parte.get("mimeType") == "image/webp" else "png"
            imagem = pasta / f"{nome}.{extensao}"
            imagem.write_bytes(base64.b64decode(parte["data"]))
            return f"[OK] {pasta / nome}.html e {imagem}"
    return f"[OK] {pasta / nome}.html (sem captura)"


def ocupado(projeto):
    return any(c.get("state") == "ACTIVE" for c in paginas("conversation_list", "conversations", projeto))


def listar_telas(nos):
    telas = {}
    for no in nos:
        if no.get("sourceType") != "SCREEN" or no["sourceUri"].startswith("placeholder:"):
            continue
        sem_extensao = no["sourceUri"].rsplit(".", 1)[0]
        nome = re.sub(r"[^a-z0-9]+", "-", sem_extensao.split("/")[-1].lower()).strip("-")
        if not nome or nome in telas:
            nome = re.sub(r"[^a-z0-9]+", "-", sem_extensao.lower()).strip("-")
        telas[nome] = no
    return telas


def achar_design(nos):
    return next((n["sourceUri"] for n in nos if n.get("sourceType") == "DESIGN_SYSTEM"
                 and not n["sourceUri"].startswith("placeholder:")), None)


def gerar(args):
    projeto = projeto_atual()
    if ocupado(projeto):
        print("[AGUARDE] o Stitch ainda está trabalhando no pedido anterior. Nada foi enviado.")
        return 3
    nos = paginas("canvas_list", "canvasNodes", projeto)
    telas = listar_telas(nos)
    fora = [t for t in args.tela if t not in telas]
    if fora:
        raise Erro(f"tela não encontrada: {', '.join(fora)}. Existem: {', '.join(telas) or 'nenhuma'}")
    design = achar_design(nos)
    pedido = {"projectId": projeto, "text": args.prompt.read_text(encoding="utf-8"), "waitForCompletion": False}
    contexto = ([design] if design else []) + args.referencia
    if contexto:
        pedido["contextPaths"] = contexto
    if args.tela:
        pedido["canvasNodeIds"] = [telas[t]["name"].split("/")[-1] for t in args.tela]
    chamar("conversation_send_message", **pedido)
    print("[OK] pedido enviado. Leva alguns minutos; use o comando baixar para acompanhar.")


def baixar(args):
    projeto = projeto_atual()
    if ocupado(projeto):
        print("[AGUARDE] o Stitch ainda está trabalhando. Nada foi baixado; tente de novo em 30 segundos.")
        return 3
    nos = paginas("canvas_list", "canvasNodes", projeto)
    telas = listar_telas(nos)
    if not telas:
        raise Erro("o projeto ainda não tem telas prontas")
    (DESTINO / "designs").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as grupo:
        for linha in grupo.map(lambda t: baixar_tela(projeto, t[1], t[0]), telas.items()):
            print(linha)
    design = achar_design(nos)
    if design:
        (DESTINO / "DESIGN.md").write_text(ler_arquivo(projeto, design), encoding="utf-8")
        print(f"[OK] {DESTINO / 'DESIGN.md'}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(required=True)
    sub.add_parser("verificar", help="confere se já há uma chave válida").set_defaults(f=verificar)
    g = sub.add_parser("guardar", help="pede a chave em uma janela, testa e guarda")
    modo = g.add_mutually_exclusive_group()
    modo.add_argument("--terminal", action="store_true", help="pede no terminal, sem mostrar o texto")
    modo.add_argument("--arquivo", type=Path, help="lê do arquivo criado pelo campo seguro do programa")
    g.set_defaults(f=guardar)
    sub.add_parser("apagar", help="apaga a chave deste computador").set_defaults(f=apagar)
    c = sub.add_parser("criar", help="cria o projeto no Stitch")
    c.add_argument("titulo")
    c.set_defaults(f=criar)
    e = sub.add_parser("enviar", help="envia uma imagem de referência")
    e.add_argument("imagem", type=Path)
    e.set_defaults(f=enviar)
    r = sub.add_parser("gerar", help="pede telas novas ou ajustes")
    r.add_argument("prompt", type=Path, help="arquivo de texto com o prompt")
    r.add_argument("--referencia", action="append", default=[], help="caminho devolvido por enviar")
    r.add_argument("--tela", action="append", default=[], help="nome de uma tela existente a ajustar")
    r.set_defaults(f=gerar)
    sub.add_parser("baixar", help="salva telas, capturas e DESIGN.md em .stitch/").set_defaults(f=baixar)
    args = p.parse_args()
    try:
        return args.f(args) or 0
    except SemChave as e:
        print(f"[SEM CHAVE] {e}", file=sys.stderr)
        return 5
    except OSError as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2
    except Erro as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")  # no Windows, o padrão quebra os acentos
    sys.exit(main())
