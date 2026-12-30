#!/usr/bin/env python3
"""Instala skills do catálogo revisado, sempre no commit travado."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

CATALOGO = Path(__file__).resolve().parent.parent / "catalogo.json"
REGRAS = CATALOGO.parent / "regras"
SCRIPTS = CATALOGO.parent / "scripts"
AUDITORIA = "https://www.skills.sh/tele/audit"
AUDITORES = ("ath", "socket", "snyk")
RISCO_OK = {"safe", "low"}

# Os demais harnesses leem .agents/skills. "outro" vale para qualquer um fora da lista.
HARNESSES = ("claude", "codex", "cursor", "opencode", "antigravity", "gemini", "outro")
AVISOS = {
    "documentos.md": "Antes de criar ou alterar PRD, RFC, ADR ou TDD",
    "telas.md": "Antes de criar, redesenhar ou programar telas",
}


class Erro(Exception):
    pass


def descobrir_harness(informado):
    if informado:
        return informado
    if ".claude" in Path(__file__).absolute().parts:
        return "claude"
    raise Erro(f"informe --harness antes do comando ({', '.join(HARNESSES)})")


def carregar(harness):
    """Lê o catálogo e aplica a versão de cada skill para este harness."""
    skills = json.loads(CATALOGO.read_text(encoding="utf-8"))["skills"]
    for nome, s in skills.items():
        versoes = s.pop("versoes", {})
        versao = versoes.get(harness, versoes.get("outro"))
        s["disponivel"] = harness == "claude" or not versoes or versao is not None
        s["pasta"] = ".claude" if harness == "claude" else ".agents"
        if harness != "claude":
            s.update(versao or {})
        if not re.fullmatch(r"\.[a-z]+", s["pasta"]):
            raise Erro(f"{nome}: pasta inválida")
        if not re.fullmatch(r"[a-z0-9-]+", nome):
            raise Erro(f"nome inválido no catálogo: {nome}")
        if not re.fullmatch(r"[0-9a-f]{40}", s["commit"]):
            raise Erro(f"{nome}: o commit precisa ser um SHA completo")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", s["repo"]):
            raise Erro(f"{nome}: repositório inválido")
        if Path(s["caminho"]).is_absolute() or ".." in Path(s["caminho"]).parts:
            raise Erro(f"{nome}: caminho inválido")
        if "regras" in s and not (REGRAS / Path(s["regras"]).name).is_file():
            raise Erro(f"{nome}: arquivo de regras não encontrado")
        if "script" in s and not (SCRIPTS / Path(s["script"]).name).is_file():
            raise Erro(f"{nome}: script não encontrado")
        for padrao in s.get("ignorar", []):
            if not padrao or Path(padrao).is_absolute() or ".." in Path(padrao).parts:
                raise Erro(f"{nome}: padrão inválido em ignorar: {padrao!r}")
    return skills


def escolher(skills, nomes):
    fora = [n for n in nomes if n not in skills]
    if fora:
        raise Erro(f"fora do catálogo: {', '.join(fora)}")
    sem = [n for n in nomes if not skills[n]["disponivel"]]
    if sem:
        raise Erro(f"sem versão revisada para este harness: {', '.join(sem)}")
    return list(dict.fromkeys(nomes))


def auditar(nome, skill):
    """Devolve a lista de problemas; vazia quando todos os auditores aprovam."""
    chave = skill.get("auditoria", nome)
    query = urllib.parse.urlencode({"source": skill["repo"], "skills": chave})
    req = urllib.request.Request(f"{AUDITORIA}?{query}", headers={"User-Agent": "blueprint"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            dados = json.load(r)[chave]
        riscos = {a: dados.get(a, {}).get("risk", "sem resultado") for a in AUDITORES}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return [f"auditoria indisponível ({type(e).__name__})"]
    return [f"{a}: {risco}" for a, risco in riscos.items() if risco not in RISCO_OK]


def git(pasta, *args):
    r = subprocess.run(
        ["git", "-c", f"core.hooksPath={os.devnull}", "-C", str(pasta), *args],
        capture_output=True, text=True,
    )
    if r.returncode:
        raise Erro(f"git {args[0]} falhou: {r.stderr.strip()}")
    return r.stdout.strip()


def baixar(repo, commit, pasta):
    pasta.mkdir()
    git(pasta, "init", "-q")
    git(pasta, "fetch", "-q", "--depth", "1", f"https://github.com/{repo}.git", commit)
    git(pasta, "checkout", "-q", commit)
    if git(pasta, "rev-parse", "HEAD") != commit:
        raise Erro(f"{repo}: o commit baixado não é o revisado")


def remover_ignorados(nome, origem, padroes):
    """Tira da cópia baixada o que não foi revisado ou não é usado."""
    for padrao in padroes:
        achados = list(origem.glob(padrao))
        if not achados:
            raise Erro(f"{nome}: nada corresponde a '{padrao}', que deveria ser ignorado")
        for p in achados:
            shutil.rmtree(p) if p.is_dir() else p.unlink()


def ajustar_nome(nome, pasta):
    """Alguns harnesses só carregam a skill se o nome dela for igual ao da pasta."""
    arq = pasta / "SKILL.md"
    texto = arq.read_text(encoding="utf-8")
    arq.write_text(re.sub(r"^name:.*$", f"name: {nome}", texto, count=1, flags=re.M), encoding="utf-8")


def ler_json(caminho):
    if not caminho.exists():
        return {}
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Erro(f"{caminho} não é um JSON válido: {e}")
    if not isinstance(dados, dict):
        raise Erro(f"{caminho} não contém um objeto JSON")
    return dados


def gravar_json(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def destino(skill, nome):
    return Path.cwd() / skill["pasta"] / "skills" / nome


def instalar_regra(regra, harness, alterar):
    """No Claude Code, a regra carrega sozinha. Nos demais, o arquivo de instruções aponta para ela."""
    claude = harness == "claude"
    arq = Path(".claude/rules" if claude else ".agents") / f"blueprint-{regra}"
    if arq.exists():
        print(f"[MANTIDO] {arq} já existia")
    else:
        arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REGRAS / regra, arq)
        print(f"[OK] regras em {arq}")
    if claude:
        return
    instrucoes = Path("GEMINI.md" if harness == "gemini" else "AGENTS.md")
    atual = instrucoes.read_text(encoding="utf-8") if instrucoes.exists() else ""
    marca = f"<!-- blueprint-{Path(regra).stem} -->"
    if marca in atual:
        return
    linhas = f"{marca}\n{AVISOS[regra]}, leia e siga `{arq.as_posix()}`.\n"
    if not alterar:
        print(f"[PENDENTE] {instrucoes} não foi alterado. Para a regra valer, acrescente ao fim dele:\n{linhas}", end="")
        return
    espaco = "" if not atual else "\n" if atual.endswith("\n") else "\n\n"
    with instrucoes.open("a", encoding="utf-8") as f:
        f.write(espaco + linhas)
    print(f"[OK] aviso acrescentado ao fim de {instrucoes}")


def cmd_listar(skills, args):
    for nome, s in skills.items():
        s["instalada"] = destino(s, nome).exists()
    print(json.dumps(skills, indent=2, ensure_ascii=False))
    return 0


def cmd_auditar(skills, args):
    alerta = False
    for nome in escolher(skills, args.skills):
        problemas = auditar(nome, skills[nome])
        alerta = alerta or bool(problemas)
        print(f"{'[ALERTA]' if problemas else '[OK]'} {nome}: {'; '.join(problemas) or 'sem alertas'}")
        print(f"    revisão {skills[nome]['revisao']}. {skills[nome]['nota']}")
    return 1 if alerta else 0


def cmd_instalar(skills, args):
    nomes = escolher(skills, args.skills)
    aceitas = set(escolher(skills, args.aceitar_risco))
    for nome in nomes:
        choque = set(skills[nome]["conflita_com"]) & set(nomes)
        if choque:
            raise Erro(f"{nome} conflita com {', '.join(choque)}")

    existentes = [n for n in nomes if destino(skills[n], n).exists()]
    if existentes:
        raise Erro(f"já existe no projeto: {', '.join(existentes)}. Nada foi alterado.")

    alertas = {n: auditar(n, skills[n]) for n in nomes}
    bloqueadas = [n for n in nomes if alertas[n] and n not in aceitas]
    if bloqueadas:
        for n in bloqueadas:
            print(f"[BLOQUEADA] {n}: {'; '.join(alertas[n])}", file=sys.stderr)
        raise Erro("há alertas não aceitos pelo usuário. Nada foi instalado.")

    lock_arq = Path.cwd() / (".claude" if args.harness == "claude" else ".agents") / "blueprint-lock.json"
    lock = ler_json(lock_arq)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repos = {}
        for nome in nomes:
            s = skills[nome]
            chave = (s["repo"], s["commit"])
            if chave not in repos:
                repos[chave] = Path(tmp) / str(len(repos))
                baixar(*chave, repos[chave])
            origem = repos[chave] / s["caminho"]
            if not (origem / "SKILL.md").is_file():
                raise Erro(f"{nome}: SKILL.md não encontrado")
            if any(p.is_symlink() for p in [origem, *origem.rglob("*")]):
                raise Erro(f"{nome}: contém links simbólicos")
            remover_ignorados(nome, origem, s.get("ignorar", []))

        # Só altera o projeto depois que tudo foi baixado e conferido.
        for nome in nomes:
            s = skills[nome]
            shutil.copytree(repos[(s["repo"], s["commit"])] / s["caminho"], destino(s, nome))
            ajustar_nome(nome, destino(s, nome))
            if "script" in s:
                arq = destino(s, nome) / "scripts" / f"blueprint-{Path(s['script']).name}"
                arq.parent.mkdir(exist_ok=True)
                shutil.copyfile(SCRIPTS / Path(s["script"]).name, arq)
            lock[nome] = {
                "repo": s["repo"], "commit": s["commit"], "caminho": s["caminho"],
                "ignorados": s.get("ignorar", []), "alertas_aceitos": alertas[nome],
            }
            gravar_json(lock_arq, lock)
            print(f"[OK] {nome} @ {s['commit'][:12]}")

    for regra in sorted({Path(skills[n]["regras"]).name for n in nomes if "regras" in skills[n]}):
        instalar_regra(regra, args.harness, args.alterar_instrucoes)
    print("Reinicie a sessão para carregar as skills.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--harness", choices=HARNESSES, help="padrão: claude, se instalada em .claude")
    sub = p.add_subparsers(required=True)
    sub.add_parser("listar").set_defaults(f=cmd_listar)
    a = sub.add_parser("auditar")
    a.add_argument("skills", nargs="+")
    a.set_defaults(f=cmd_auditar)
    i = sub.add_parser("instalar")
    i.add_argument("skills", nargs="+")
    i.add_argument("--aceitar-risco", action="append", default=[], metavar="SKILL")
    i.add_argument("--alterar-instrucoes", action="store_true",
                   help="permite acrescentar o aviso das regras ao AGENTS.md ou GEMINI.md")
    i.set_defaults(f=cmd_instalar)
    args = p.parse_args()
    try:
        args.harness = descobrir_harness(args.harness)
        return args.f(carregar(args.harness), args)
    except Erro as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
