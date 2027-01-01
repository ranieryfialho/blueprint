#!/usr/bin/env python3
"""Instala skills do catálogo revisado, sempre no commit travado."""

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

CATALOGO = Path(__file__).resolve().parent.parent / "catalogo.json"
REGRAS = CATALOGO.parent / "regras"
SCRIPTS = CATALOGO.parent / "scripts"
AJUSTES = CATALOGO.parent / "ajustes"
AUDITORIA = "https://www.skills.sh/tele/audit"
BUSCA = "https://skills.sh/api/search"
# Dias, para um commit de fora do catálogo. A data é escolhida por quem cria o commit: evita
# descuido, não fraude.
IDADE_MINIMA = 7
REVISAO = "blueprint-revisar-"
CATALOGO_VELHO = 90  # dias desde a última revisão
AUDITORES = ("ath", "socket", "snyk")
RISCO_OK = {"safe", "low"}
TENTATIVAS = 10
OCULTOS = ("__pycache__", ".DS_Store")  # criados pelo Python ou pelo sistema

# Os demais harnesses leem .agents/skills. "outro" vale para qualquer um fora da lista.
HARNESSES = ("claude", "codex", "cursor", "opencode", "antigravity", "gemini", "outro")
REGRA_GERAL = "uso.md"  # vale para qualquer skill instalada
AVISOS = {
    REGRA_GERAL: "Antes de começar qualquer pedido neste projeto",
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


def carregar_externas(arquivo, catalogo):
    """Skills de fora do catálogo. Só os campos que não dão poder extra são aceitos."""
    if not Path(arquivo).is_file():
        raise Erro(f"arquivo de --externas não encontrado: {arquivo}")
    externas = {}
    for nome, s in ler_json(Path(arquivo)).items():
        if nome in catalogo:
            raise Erro(f"{nome}: já existe no catálogo, use a versão revisada")
        if not isinstance(s, dict) or not {"repo", "commit", "caminho"} <= s.keys():
            raise Erro(f"{nome}: informe repo, commit e caminho")
        sobra = s.keys() - {"repo", "commit", "caminho", "nota", "auditoria", "ignorar"}
        if sobra:
            raise Erro(f"{nome}: campos não permitidos: {', '.join(sorted(sobra))}")
        ignorar = s.get("ignorar", [])
        textos = [v for k, v in s.items() if k != "ignorar"] + (ignorar if isinstance(ignorar, list) else [None])
        if not all(isinstance(v, str) for v in textos):
            raise Erro(f"{nome}: ignorar precisa ser uma lista de textos, e os outros campos, texto")
        externas[nome] = {"nota": "", **s, "externa": True, "revisao": "só pelo seu agente"}
    return externas


def carregar(harness, externas=None):
    """Lê o catálogo e aplica a versão de cada skill para este harness."""
    skills = json.loads(CATALOGO.read_text(encoding="utf-8"))["skills"]
    if externas:
        skills.update(carregar_externas(externas, skills))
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
        if "ajustes" in s and not (AJUSTES / Path(s["ajustes"]).name).is_file():
            raise Erro(f"{nome}: arquivo de ajustes não encontrado")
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
    """Devolve a lista de problemas; vazia quando todos os auditores aprovam.

    O skills.sh às vezes responde sem parte dos resultados. Por isso, repete a consulta
    até ter os três auditores. O que continuar faltando é um problema.
    """
    chave = skill.get("auditoria", nome)
    riscos, falha = {}, None
    fora = ["fora do catálogo: sem revisão da blueprint"] if skill.get("externa") else []
    for tentativa in range(TENTATIVAS):
        if tentativa:
            time.sleep(1.5)
        # "t" evita receber de novo a resposta incompleta guardada no cache do site.
        query = urllib.parse.urlencode({"source": skill["repo"], "skills": chave, "t": time.time_ns()})
        req = urllib.request.Request(f"{AUDITORIA}?{query}", headers={"User-Agent": "blueprint"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                dados = json.load(r)[chave]
            for a in AUDITORES:
                if a not in riscos and a in dados:
                    # O valor vai para a conversa do agente: só passa uma palavra simples.
                    risco = str(dados[a]["risk"])
                    riscos[a] = risco if re.fullmatch(r"[a-z]{1,20}", risco) else "resultado inválido"
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            falha = type(e).__name__
            if tentativa >= 2 and not riscos:
                break
        if len(riscos) == len(AUDITORES):
            break
    if falha and not riscos:
        return fora + [f"auditoria indisponível ({falha})"]
    return fora + [f"{a}: {riscos.get(a, 'sem resultado')}" for a in AUDITORES if riscos.get(a) not in RISCO_OK]


def auditar_todas(skills, nomes):
    with ThreadPoolExecutor(max_workers=4) as grupo:
        return dict(zip(nomes, grupo.map(lambda n: auditar(n, skills[n]), nomes)))


def git(pasta, *args):
    r = subprocess.run(
        ["git", "-c", f"core.hooksPath={os.devnull}", "-C", str(pasta), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode:
        raise Erro(f"git {args[0]} falhou: {r.stderr.strip()}")
    return r.stdout.strip()


def baixar(repo, commit, pasta):
    """Deixa em pasta só os arquivos do commit, sem o .git. Devolve a data dele."""
    pasta.mkdir()
    git(pasta, "init", "-q", f"--separate-git-dir={pasta}.git")
    git(pasta, "fetch", "-q", "--depth", "1", f"https://github.com/{repo}.git", commit)
    git(pasta, "checkout", "-q", commit)
    if git(pasta, "rev-parse", "HEAD") != commit:
        raise Erro(f"{repo}: o commit baixado não é o revisado")
    data = int(git(pasta, "log", "-1", "--format=%ct"))
    (pasta / ".git").unlink()
    return data


def limpar(nome, origem):
    """Tira o que arquivos() não enxerga, para nada ser instalado sem aparecer na revisão."""
    todos = [origem, *origem.rglob("*")]
    if any(p.is_symlink() for p in todos):
        raise Erro(f"{nome}: contém links simbólicos")
    if not all(p.name.isprintable() for p in todos):
        raise Erro(f"{nome}: contém nomes de arquivo com caracteres invisíveis")
    for p in todos:
        if p.name in OCULTOS and p.exists():
            shutil.rmtree(p) if p.is_dir() else p.unlink()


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


def por_ajustes(nome, pasta, ajustes):
    """Põe os ajustes da blueprint logo depois do cabeçalho: só ocupam a conversa quando a skill é usada."""
    arq = pasta / "SKILL.md"
    partes = re.match(r"(---\n.*?\n---\n)(.*)", arq.read_text(encoding="utf-8"), re.S)
    if not partes:
        raise Erro(f"{nome}: SKILL.md sem cabeçalho")
    texto = (AJUSTES / Path(ajustes).name).read_text(encoding="utf-8")
    arq.write_text(f"{partes[1]}\n## Ajustes da blueprint\n\nValem por cima do resto desta skill.\n\n"
                   f"{texto}\n<!-- fim dos ajustes da blueprint -->\n{partes[2]}", encoding="utf-8")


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


def resumo(caminho):
    """Impressão digital de um arquivo ou pasta, para saber se o usuário editou."""
    return hashlib.sha256(json.dumps(arquivos(caminho), sort_keys=True).encode()).hexdigest()


def arquivos(caminho):
    """Hash de cada arquivo, sem contar os que o Python ou o sistema criam sozinhos."""
    lista = [caminho] if caminho.is_file() else caminho.rglob("*")
    return {
        p.relative_to(caminho).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in lista
        if p.is_file() and not set(OCULTOS) & set(p.relative_to(caminho).parts)
    }


def caminho_lock(harness):
    return Path.cwd() / (".claude" if harness == "claude" else ".agents") / "blueprint-lock.json"


def caminho_regra(regra, harness):
    return Path(".claude/rules" if harness == "claude" else ".agents") / f"blueprint-{regra}"


def registro(s):
    """O que define a versão de uma skill. Se nada aqui mudou, ela está em dia."""
    dados = {"repo": s["repo"], "commit": s["commit"], "caminho": s["caminho"], "ignorados": s.get("ignorar", [])}
    if "script" in s:
        dados["script"] = resumo(SCRIPTS / Path(s["script"]).name)
    if "ajustes" in s:
        dados["ajustes"] = resumo(AJUSTES / Path(s["ajustes"]).name)
    if s.get("externa"):
        dados["externa"] = True
    return dados


def preparar(skills, nomes, tmp):
    """Baixa, confere e monta cada skill em uma pasta temporária."""
    repos, datas, prontas = {}, {}, {}
    for nome in nomes:
        s = skills[nome]
        chave = (s["repo"], s["commit"])
        if chave not in repos:
            repos[chave] = Path(tmp) / str(len(repos))
            datas[chave] = baixar(*chave, repos[chave])
        if s.get("externa"):
            if time.time() - datas[chave] < IDADE_MINIMA * 86400:
                raise Erro(f"{nome}: o commit tem menos de {IDADE_MINIMA} dias")
        origem = repos[chave] / s["caminho"]
        if not (origem / "SKILL.md").is_file():
            raise Erro(f"{nome}: SKILL.md não encontrado")
        limpar(nome, origem)
        remover_ignorados(nome, origem, s.get("ignorar", []))
        prontas[nome] = Path(tmp) / "prontas" / nome
        shutil.copytree(origem, prontas[nome])
        ajustar_nome(nome, prontas[nome])
        if "ajustes" in s:
            por_ajustes(nome, prontas[nome], s["ajustes"])
        if "script" in s:
            arq = prontas[nome] / "scripts" / f"blueprint-{Path(s['script']).name}"
            arq.parent.mkdir(exist_ok=True)
            shutil.copyfile(SCRIPTS / Path(s["script"]).name, arq)
    return prontas


def conferir_alertas(skills, nomes, aceitas):
    alertas = auditar_todas(skills, nomes)
    bloqueadas = [n for n in nomes if alertas[n] and n not in aceitas]
    if bloqueadas:
        for n in bloqueadas:
            print(f"[BLOQUEADA] {n}: {'; '.join(alertas[n])}", file=sys.stderr)
        raise Erro("há alertas não aceitos pelo usuário. Nada foi alterado.")
    return alertas


def gravar_regra(regra, harness, lock):
    arq = caminho_regra(regra, harness)
    arq.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(REGRAS / regra, arq)
    lock.setdefault("_regras", {})[regra] = resumo(arq)
    gravar_json(caminho_lock(harness), lock)
    print(f"[OK] regras em {arq}")


def aviso_da_regra(regra, harness):
    """Arquivo de instruções, o texto atual dele, a marca do aviso e o aviso inteiro."""
    instrucoes = Path("GEMINI.md" if harness == "gemini" else "AGENTS.md")
    atual = instrucoes.read_text(encoding="utf-8") if instrucoes.exists() else ""
    marca = f"<!-- blueprint-{Path(regra).stem} -->"
    linhas = f"{marca}\n{AVISOS[regra]}, leia e siga `{caminho_regra(regra, harness).as_posix()}`.\n"
    return instrucoes, atual, marca, linhas


def avisar_regra(regra, harness, alterar):
    """No Claude Code, a regra carrega sozinha. Nos demais, o arquivo de instruções aponta para ela."""
    if harness == "claude":
        return
    instrucoes, atual, marca, linhas = aviso_da_regra(regra, harness)
    if marca in atual:
        return
    if not alterar:
        print(f"[PENDENTE] {instrucoes} não foi alterado. Para a regra valer, acrescente ao fim dele:\n{linhas}", end="")
        return
    espaco = "" if not atual else "\n" if atual.endswith("\n") else "\n\n"
    with instrucoes.open("a", encoding="utf-8") as f:
        f.write(espaco + linhas)
    print(f"[OK] aviso acrescentado ao fim de {instrucoes}")
    return True


def regras_de(skills, nomes):
    regras = {Path(skills[n]["regras"]).name for n in nomes if "regras" in skills[n]}
    return sorted(regras | {REGRA_GERAL}) if nomes else []


def avisar_catalogo_velho():
    revisado = date.fromisoformat(json.loads(CATALOGO.read_text(encoding="utf-8"))["revisado_em"])
    dias = (date.today() - revisado).days
    if dias > CATALOGO_VELHO:
        print(f"[CATÁLOGO ANTIGO] revisado há {dias} dias. Repita o comando de instalação da blueprint "
              "para ver se há uma versão nova.", file=sys.stderr)


def cmd_listar(skills, args):
    avisar_catalogo_velho()
    for nome, s in skills.items():
        s["instalada"] = destino(s, nome).exists()
    print(json.dumps(skills, indent=2, ensure_ascii=False))
    return 0


def cmd_buscar(skills, args):
    """Descobre candidatas no skills.sh. Aparecer aqui não diz nada sobre segurança."""
    query = urllib.parse.urlencode({"q": " ".join(args.termos), "limit": 10})
    req = urllib.request.Request(f"{BUSCA}?{query}", headers={"User-Agent": "blueprint"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            achadas = [(str(s["source"]), str(s["skillId"]), int(s["installs"])) for s in json.load(r)["skills"]]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Erro(f"busca indisponível ({type(e).__name__})")
    for repo, nome, instalacoes in achadas:
        # Os nomes vão para a conversa do agente: só passa o que tem formato de nome.
        if re.fullmatch(r"[\w.-]+/[\w.-]+", repo) and re.fullmatch(r"[a-z0-9-]+", nome):
            print(f"{repo} {nome} ({instalacoes} instalações)")
    return 0


def cmd_revisar(skills, args):
    """Baixa uma candidata, sem executar nada, no commit mais novo com a idade mínima."""
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo) or not re.fullmatch(r"[a-z0-9-]+", args.skill):
        raise Erro("use: revisar dono/repositorio nome-da-skill")
    # A pasta fica para o agente ler. As de revisões antigas são apagadas aqui.
    for velha in Path(tempfile.gettempdir()).glob(f"{REVISAO}*"):
        if time.time() - velha.lstat().st_mtime > 86400:
            shutil.rmtree(velha, ignore_errors=True)
    tmp = Path(tempfile.mkdtemp(prefix=REVISAO))
    pasta = tmp / "repo"
    git(tmp, "clone", "-q", "--filter=blob:none", "--no-checkout", f"--separate-git-dir={tmp / 'git'}",
        f"https://github.com/{args.repo}.git", str(pasta))
    commit = git(pasta, "rev-list", "-1", f"--before={IDADE_MINIMA} days ago", "HEAD")
    if not commit:
        raise Erro(f"{args.repo}: não há commit com pelo menos {IDADE_MINIMA} dias")
    arqs = [Path(a) for a in git(pasta, "ls-tree", "-r", "--name-only", commit).splitlines()]
    skills_md = [a for a in arqs if a.name == "SKILL.md"]
    achadas = [a for a in skills_md if a.parent.name == args.skill] or [
        a for a in skills_md
        if re.search(rf"^name:\s*[\"']?{args.skill}[\"']?\s*$", git(pasta, "show", f"{commit}:{a.as_posix()}"), re.M)
    ]
    if args.caminho:
        achadas = [a for a in skills_md if a.parent.as_posix() == args.caminho]
    if len(achadas) != 1:
        opcoes = ", ".join(a.parent.as_posix() for a in achadas or skills_md[:30])
        raise Erro(f"não sei qual pasta é a skill. Repita com --caminho. Opções: {opcoes}")
    caminho = achadas[0].parent.as_posix()
    git(pasta, "checkout", "-q", commit)
    (pasta / ".git").unlink()
    origem = pasta / caminho
    limpar(args.skill, origem)
    print(f"Leia todos os arquivos em {origem}:")
    for arq in sorted(arquivos(origem)):
        print(f"    {arq}")
    print("Entrada para o arquivo de --externas:")
    print(json.dumps({args.skill: {"repo": args.repo, "commit": commit, "caminho": caminho, "nota": ""}}, indent=2))
    return 0


def cmd_auditar(skills, args):
    alerta = False
    for nome, problemas in auditar_todas(skills, escolher(skills, args.skills)).items():
        alerta = alerta or bool(problemas)
        print(f"{'[ALERTA]' if problemas else '[OK]'} {nome}: {'; '.join(problemas) or 'sem alertas'}")
        print(f"    revisão {skills[nome]['revisao']}. {skills[nome]['nota']}")
    return 1 if alerta else 0


def cmd_instalar(skills, args):
    nomes = escolher(skills, args.skills)
    aceitas = set(escolher(skills, args.aceitar_risco))

    existentes = [n for n in nomes if destino(skills[n], n).exists()]
    if existentes:
        raise Erro(f"já existe no projeto: {', '.join(existentes)}. Nada foi alterado.")

    alertas = conferir_alertas(skills, nomes, aceitas)
    lock_arq = caminho_lock(args.harness)
    lock = ler_json(lock_arq)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        prontas = preparar(skills, nomes, tmp)
        # Só altera o projeto depois que tudo foi baixado e conferido.
        for nome in nomes:
            s = skills[nome]
            shutil.copytree(prontas[nome], destino(s, nome))
            lock[nome] = {**registro(s), "alertas_aceitos": alertas[nome], "resumo": resumo(prontas[nome])}
            gravar_json(lock_arq, lock)
            print(f"[OK] {nome} @ {s['commit'][:12]}")

    for regra in regras_de(skills, nomes):
        arq = caminho_regra(regra, args.harness)
        if arq.exists():
            print(f"[MANTIDO] {arq} já existia")
        else:
            gravar_regra(regra, args.harness, lock)
        avisar_regra(regra, args.harness, args.alterar_instrucoes)
    print("Reinicie a sessão para carregar as skills.")
    return 0


def mostrar_diferencas(atual, nova):
    a, b = arquivos(atual), arquivos(nova)
    for arq in sorted(a.keys() | b.keys()):
        if a.get(arq) != b.get(arq):
            onde = "só no projeto, será apagado" if arq not in b else "só na versão nova" if arq not in a else "diferente"
            print(f"    {arq} ({onde})")


def cmd_atualizar(skills, args):
    """Sem --aplicar, só mostra. O que foi editado só é trocado com --substituir."""
    avisar_catalogo_velho()
    lock_arq = caminho_lock(args.harness)
    lock = ler_json(lock_arq)
    registradas = [n for n in lock if n != "_regras"]
    conhecidas = [n for n in registradas if n in skills and skills[n]["disponivel"]]
    presentes = [n for n in conhecidas if destino(skills[n], n).exists()]
    regras = regras_de(skills, presentes)
    resumos = lock.get("_regras", {})

    # As regras aparecem ao usuário como blueprint-uso.md; aceita também esse nome.
    curto = lambda n: n.removeprefix("blueprint-") if n.endswith(".md") else n
    args.nomes, args.substituir = [curto(n) for n in args.nomes], [curto(n) for n in args.substituir]
    pedidas = set(args.nomes) | set(args.substituir)
    fora = pedidas - set(registradas) - set(regras)
    if fora:
        raise Erro(f"não foi instalado pela blueprint neste projeto: {', '.join(sorted(fora))}")
    if args.nomes:
        presentes = [n for n in presentes if n in pedidas]
        regras = [r for r in regras if r in pedidas]
    for nome in registradas:
        if nome not in conhecidas:
            motivo = "é de fora do catálogo; para atualizar, revise de novo e use --externas" if lock[nome].get("externa") else "não está mais no catálogo para este programa"
            print(f"[MANTIDA] {nome}: {motivo}")
        elif not destino(skills[nome], nome).exists():
            print(f"[REMOVIDA] {nome}: a pasta foi apagada do projeto e não será recriada")

    antigas = []
    for nome in presentes:
        if destino(skills[nome], nome).is_symlink():
            print(f"[MANTIDA] {nome}: é um link para outra pasta")
        elif all(lock[nome].get(k) == v for k, v in registro(skills[nome]).items()):
            print(f"[EM DIA] {nome}")
        else:
            antigas.append(nome)

    def pode_trocar(nome, atual, nova, anterior, versao=""):
        if resumo(atual) == anterior:
            print(f"[ATUALIZAR] {nome}{versao}")
            return True
        motivo = "foi editada no projeto" if anterior else "não há registro para saber se foi editada"
        trocar = nome in args.substituir
        print(f"[{'SUBSTITUIR' if trocar else 'CONFIRMAR'}] {nome}{versao}: {motivo}. Diferenças para a versão nova:")
        return trocar

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        prontas = preparar(skills, antigas, tmp)
        trocas, iguais = [], []
        for nome in antigas:
            atual = destino(skills[nome], nome)
            if resumo(atual) == resumo(prontas[nome]):
                print(f"[EM DIA] {nome}")
                iguais.append(nome)
                continue
            antes, depois = str(lock[nome].get("commit"))[:12], skills[nome]["commit"][:12]
            versao = f" ({antes} → {depois})" if antes != depois else " (mudou a parte feita pela blueprint)"
            anterior = lock[nome].get("resumo")
            if pode_trocar(nome, atual, prontas[nome], anterior, versao):
                trocas.append(nome)
            mostrar_diferencas(atual, prontas[nome])

        novas, trocas_regras = [], []
        for regra in regras:
            arq = caminho_regra(regra, args.harness)
            if not arq.exists():
                if regra in resumos:
                    print(f"[REMOVIDA] {regra}: foi apagada do projeto e não será recriada")
                else:
                    print(f"[NOVA] {regra}: será criada em {arq}")
                    novas.append(regra)
            elif resumo(arq) == resumo(REGRAS / regra):
                print(f"[EM DIA] {regra}")
            elif resumos.get(regra) == resumo(REGRAS / regra):
                print(f"[EM DIA] {regra}, com edições suas")
            else:
                if pode_trocar(regra, arq, REGRAS / regra, resumos.get(regra)):
                    trocas_regras.append(regra)
                print("".join(f"    {linha.rstrip()}\n" for linha in difflib.unified_diff(
                    arq.read_text(encoding="utf-8").splitlines(),
                    (REGRAS / regra).read_text(encoding="utf-8").splitlines(),
                    "no projeto", "versão nova", n=0, lineterm="")), end="")

        if not args.aplicar:
            for nome, problemas in auditar_todas(skills, [n for n in antigas if n not in iguais]).items():
                print(f"{'[ALERTA]' if problemas else '[OK]'} auditoria de {nome}: {'; '.join(problemas) or 'sem alertas'}")
                print(f"    revisão {skills[nome]['revisao']}. {skills[nome]['nota']}")
            print("Nada foi alterado. Use --aplicar para atualizar.")
            return 0

        alertas = conferir_alertas(skills, trocas, set(args.aceitar_risco))
        for nome in iguais:  # O conteúdo já é o novo: só falta registrar.
            lock[nome].update(registro(skills[nome]), resumo=resumo(prontas[nome]))
            gravar_json(lock_arq, lock)
        for nome in trocas:
            atual = destino(skills[nome], nome)
            nova = atual.with_name(f".{nome}.nova")
            shutil.rmtree(nova, ignore_errors=True)
            shutil.copytree(prontas[nome], nova)
            shutil.rmtree(atual)
            nova.rename(atual)
            lock[nome] = {**registro(skills[nome]), "alertas_aceitos": alertas[nome], "resumo": resumo(atual)}
            gravar_json(lock_arq, lock)
            print(f"[OK] {nome} @ {skills[nome]['commit'][:12]}")
        for regra in novas + trocas_regras:
            gravar_regra(regra, args.harness, lock)
        avisos = [
            avisar_regra(r, args.harness, args.alterar_instrucoes)
            for r in regras if caminho_regra(r, args.harness).exists()
        ]
    if any(avisos) or trocas or novas or trocas_regras:
        print("Reinicie a sessão para carregar as mudanças.")
    else:
        print("Nada foi alterado.")
    return 0


def cmd_remover(skills, args):
    """Sem --aplicar, só mostra. Só apaga o que a blueprint instalou e ninguém editou."""
    lock_arq = caminho_lock(args.harness)
    lock = ler_json(lock_arq)
    # Os nomes viram caminhos a apagar: um registro adulterado não pode apontar para fora.
    registradas = [n for n in lock if re.fullmatch(r"[a-z0-9-]+", n)]
    if bool(args.skills) == args.tudo:
        raise Erro("informe as skills a remover ou --tudo")
    nomes = registradas if args.tudo else list(dict.fromkeys(args.skills))
    fora = [n for n in nomes + args.apagar_editada if n not in registradas]
    if fora:
        raise Erro(f"não foi instalada pela blueprint neste projeto: {', '.join(fora)}")
    padrao = {"pasta": ".claude" if args.harness == "claude" else ".agents"}
    pastas = {n: destino(skills.get(n, padrao), n) for n in registradas}

    saem = []
    for nome in nomes:
        pasta = pastas[nome]
        if pasta.is_symlink():
            print(f"[MANTIDA] {nome}: é um link para outra pasta")
        elif not pasta.exists():
            print(f"[REMOVER] {nome}: a pasta já não existe, falta só o registro")
            saem.append(nome)
        elif resumo(pasta) == lock[nome].get("resumo") or nome in args.apagar_editada:
            print(f"[REMOVER] {nome}")
            saem.append(nome)
        else:
            print(f"[MANTIDA] {nome}: foi editada no projeto. Para apagar mesmo assim: --apagar-editada {nome}")

    # Uma regra sai quando nenhuma skill que fica precisa dela.
    ficam = [n for n in registradas if n not in saem and pastas[n].exists()]
    usadas = {Path(skills[n]["regras"]).name for n in ficam if "regras" in skills.get(n, {})}
    usadas |= {REGRA_GERAL} if ficam else set()
    regras = []
    for regra, anterior in lock.get("_regras", {}).items():
        if regra not in AVISOS or regra in usadas:
            continue
        arq = caminho_regra(regra, args.harness)
        if arq.exists() and resumo(arq) != anterior:
            print(f"[MANTIDA] {arq}: foi editada no projeto. Apague à mão se não precisar mais dela")
        else:
            print(f"[REMOVER] {arq}")
            regras.append(regra)

    if not args.aplicar:
        print("Nada foi alterado. Use --aplicar para remover.")
        return 0
    for nome in saem:
        if pastas[nome].exists():
            shutil.rmtree(pastas[nome])
        del lock[nome]
        gravar_json(lock_arq, lock)
    for regra in regras:
        caminho_regra(regra, args.harness).unlink(missing_ok=True)
        del lock["_regras"][regra]
        gravar_json(lock_arq, lock)
        if args.harness == "claude":
            continue
        instrucoes, atual, marca, linhas = aviso_da_regra(regra, args.harness)
        if linhas in atual and args.alterar_instrucoes:
            instrucoes.write_text(atual.replace("\n" + linhas if "\n" + linhas in atual else linhas, "", 1), encoding="utf-8")
            print(f"[OK] aviso retirado de {instrucoes}")
        elif marca in atual:
            print(f"[PENDENTE] {instrucoes} não foi alterado. Apague dele o aviso que começa com {marca}")
    if not lock.get("_regras", True):
        del lock["_regras"]
        gravar_json(lock_arq, lock)
    if not lock:
        lock_arq.unlink(missing_ok=True)
    print("[OK] remoção concluída. Reinicie a sessão." if saem or regras else "Nada foi alterado.")
    return 0


def cmd_novidades(skills, args):
    """Para quem mantém o catálogo: o que mudou na origem, até o commit mais novo com a idade mínima.

    Com --aplicar, troca os commits no catálogo. Isso não dispensa ler as mudanças antes de publicar.
    """
    versoes = {}  # repositório e commit -> cada versão de skill que sai dele
    for harness in HARNESSES:
        for nome, s in carregar(harness).items():
            versoes.setdefault((s["repo"], s["commit"]), {})[s["caminho"]] = (nome, s)

    def comparar(par):
        """Devolve o commit novo, ou None se não der para trocar, e as linhas do relatório."""
        (repo, commit), caminhos = par
        linhas = []
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            r = Path(tmp) / "git"
            try:
                git(tmp, "clone", "-q", "--bare", "--filter=blob:none", f"https://github.com/{repo}.git", str(r))
                novo = git(r, "rev-list", "-1", f"--before={IDADE_MINIMA} days ago", "HEAD")
                base = git(r, "merge-base", commit, novo) if novo else novo
                if base == novo:  # ainda não há nada com a idade mínima depois do revisado
                    return None, []
                if base != commit:
                    raise Erro("o histórico do repositório foi reescrito")
                for caminho, (nome, s) in caminhos.items():
                    mudou = []
                    for linha in git(r, "diff", "--name-status", "--no-renames", commit, novo, "--", caminho).splitlines():
                        estado, arq = linha.split("\t", 1)
                        arq = PurePosixPath(arq.strip('"')).as_posix().removeprefix(f"{caminho}/")
                        if not any(PurePosixPath(arq).match(i.removeprefix("**/")) or arq.startswith(f"{i}/")
                                   for i in s.get("ignorar", [])):
                            mudou.append(f"    {({'A': 'novo', 'D': 'apagado'}).get(estado, 'alterado')}: {arq}")
                    if mudou:
                        linhas += [f"[MUDOU] {nome}: {len(mudou)} arquivo(s) em {caminho}", *mudou]
                if not linhas:
                    return None, []
                # Confere se a versão nova ainda pode ser instalada do jeito que o catálogo manda.
                for n, (nome, s) in enumerate(caminhos.values()):
                    (Path(tmp) / str(n)).mkdir()
                    preparar({nome: {**s, "commit": novo}}, [nome], Path(tmp) / str(n))
            except Erro as e:
                return None, [*linhas, f"[REVER À MÃO] {repo}: {e}"]
        return novo, [*linhas, f"    https://github.com/{repo}/compare/{commit}...{novo}"]

    with ThreadPoolExecutor(max_workers=4) as grupo:
        resultados = dict(zip(versoes, grupo.map(comparar, versoes.items())))
    linhas = [linha for _, parte in resultados.values() for linha in parte]
    texto = CATALOGO.read_text(encoding="utf-8")
    dados = json.loads(texto)
    idade = (date.today() - date.fromisoformat(dados["revisado_em"])).days
    # Sem mudança na origem, o que foi revisado continua valendo: renova a data antes do aviso aos usuários.
    renovar = not linhas and idade > CATALOGO_VELHO - 30
    if renovar:
        linhas = [f"[DATA] nada mudou na origem, mas a última revisão tem {idade} dias"]
    print("\n".join(linhas) or "[EM DIA] nenhuma skill do catálogo mudou na origem")
    trocas = {commit: novo for (_, commit), (novo, _) in resultados.items() if novo}
    if args.aplicar and (trocas or renovar):
        for commit, novo in trocas.items():
            texto = texto.replace(commit, novo)
        texto = texto.replace(f'"revisado_em": "{dados["revisado_em"]}"', f'"revisado_em": "{date.today()}"')
        CATALOGO.write_text(texto, encoding="utf-8")
    return 1 if linhas else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--harness", choices=HARNESSES, help="padrão: claude, se instalada em .claude")
    sub = p.add_subparsers(required=True)
    sub.add_parser("listar").set_defaults(f=cmd_listar)
    a = sub.add_parser("auditar")
    a.add_argument("skills", nargs="+")
    a.add_argument("--externas", metavar="ARQUIVO", help="JSON com skills de fora do catálogo")
    a.set_defaults(f=cmd_auditar)
    b = sub.add_parser("buscar", help="procura candidatas no skills.sh")
    b.add_argument("termos", nargs="+")
    b.set_defaults(f=cmd_buscar)
    r = sub.add_parser("revisar", help="baixa uma candidata para leitura")
    r.add_argument("repo")
    r.add_argument("skill")
    r.add_argument("--caminho")
    r.set_defaults(f=cmd_revisar)
    i = sub.add_parser("instalar")
    i.add_argument("skills", nargs="+")
    i.add_argument("--externas", metavar="ARQUIVO", help="JSON com skills de fora do catálogo")
    i.add_argument("--aceitar-risco", action="append", default=[], metavar="SKILL")
    i.add_argument("--alterar-instrucoes", action="store_true",
                   help="permite acrescentar o aviso das regras ao AGENTS.md ou GEMINI.md")
    i.set_defaults(f=cmd_instalar)
    u = sub.add_parser("atualizar", help="mostra o que mudou desde a instalação; só altera com --aplicar")
    u.add_argument("nomes", nargs="*", metavar="SKILL_OU_REGRA", help="padrão: tudo o que a blueprint instalou")
    u.add_argument("--externas", metavar="ARQUIVO", help="JSON com a versão nova de skills de fora do catálogo")
    u.add_argument("--aplicar", action="store_true")
    u.add_argument("--substituir", action="append", default=[], metavar="SKILL_OU_REGRA",
                   help="troca mesmo que tenha sido editada; as edições são perdidas")
    u.add_argument("--aceitar-risco", action="append", default=[], metavar="SKILL")
    u.add_argument("--alterar-instrucoes", action="store_true",
                   help="permite acrescentar o aviso das regras ao AGENTS.md ou GEMINI.md")
    u.set_defaults(f=cmd_atualizar)
    d = sub.add_parser("remover", help="mostra o que sairia do projeto; só apaga com --aplicar")
    d.add_argument("skills", nargs="*")
    d.add_argument("--tudo", action="store_true", help="todas as skills e regras que a blueprint instalou")
    d.add_argument("--aplicar", action="store_true")
    d.add_argument("--apagar-editada", action="append", default=[], metavar="SKILL",
                   help="apaga mesmo que tenha sido editada; as edições são perdidas")
    d.add_argument("--alterar-instrucoes", action="store_true",
                   help="permite retirar o aviso das regras do AGENTS.md ou GEMINI.md")
    d.set_defaults(f=cmd_remover)
    n = sub.add_parser("novidades", help="para manter o catálogo: o que mudou na origem das skills")
    n.add_argument("--aplicar", action="store_true", help="troca os commits no catálogo; leia as mudanças antes de publicar")
    n.set_defaults(f=cmd_novidades)
    args = p.parse_args()
    try:
        args.harness = descobrir_harness(args.harness)
        return args.f(carregar(args.harness, getattr(args, "externas", None)), args)
    except (Erro, OSError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")  # no Windows, o padrão quebra os acentos
    sys.exit(main())
