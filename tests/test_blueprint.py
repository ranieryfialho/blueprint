"""Testes do instalador, sem internet: o GitHub e a auditoria são simulados."""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "blueprint"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
import blueprint  # noqa: E402

git_real = blueprint.git


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext_(tempfile.TemporaryDirectory()))
        self.origem = self.tmp / "origem"
        self.origem.mkdir()
        self.git("init", "-q")
        self.git("config", "uploadpack.allowFilter", "true")
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        self.projeto = self.tmp / "projeto"
        self.projeto.mkdir()
        temporarios = self.tmp / "temporarios"
        temporarios.mkdir()
        antes = os.getcwd()
        os.chdir(self.projeto)
        self.addCleanup(os.chdir, antes)
        self.catalogo = self.tmp / "catalogo.json"
        self.catalogo.write_text('{"revisado_em": "2099-01-01", "skills": {}}', encoding="utf-8")
        self.alertas = {}
        self.enterContext_(mock.patch.object(tempfile, "tempdir", str(temporarios)))
        self.enterContext_(mock.patch.object(blueprint, "CATALOGO", self.catalogo))
        self.enterContext_(mock.patch.object(blueprint, "git", self.git_local))
        self.enterContext_(mock.patch.object(blueprint, "auditar", self.auditar))

    def enterContext_(self, contexto):  # unittest só tem enterContext a partir do Python 3.11
        valor = contexto.__enter__()
        self.addCleanup(contexto.__exit__, None, None, None)
        return valor

    def git_local(self, pasta, *args):
        url = self.origem.as_uri()
        return git_real(pasta, *[url if a.startswith("https://github.com/") else a for a in args])

    def auditar(self, nome, skill):
        return (["fora do catálogo"] if skill.get("externa") else []) + self.alertas.get(nome, [])

    def git(self, *args, dias=30):
        data = f"{int(time.time()) - dias * 86400} +0000"
        ambiente = {**os.environ, "GIT_COMMITTER_DATE": data, "GIT_AUTHOR_DATE": data}
        return subprocess.run(
            ["git", "-C", str(self.origem), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
            check=True, capture_output=True, text=True, env=ambiente,
        ).stdout.strip()

    def commit(self, arquivos, dias=30):
        for nome, texto in arquivos.items():
            p = self.origem / nome
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(texto, encoding="utf-8")
        self.git("add", "-f", ".")
        self.git("commit", "-qm", "x", dias=dias)
        return self.git("rev-parse", "HEAD")

    def por_no_catalogo(self, commit, **extra):
        skill = {"repo": "a/b", "commit": commit, "caminho": "skills/x",
                 "revisao": "completa", "nota": "", **extra}
        self.catalogo.write_text(json.dumps({"revisado_em": "2099-01-01", "skills": {"x": skill}}), encoding="utf-8")

    def externas(self, **entradas):
        arq = self.tmp / "externas.json"
        arq.write_text(json.dumps(entradas), encoding="utf-8")
        return str(arq)

    def rodar(self, *args, harness="claude"):
        saida = io.StringIO()
        with mock.patch.object(sys, "argv", ["blueprint.py", "--harness", harness, *args]), \
                contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            codigo = blueprint.main()
        return codigo, saida.getvalue()

    def instalada(self, nome="x"):
        return self.projeto / ".claude" / "skills" / nome

    def lock(self):
        return json.loads((self.projeto / ".claude/blueprint-lock.json").read_text(encoding="utf-8"))


TEXTO = "---\nname: original\n---\n"


class Instalar(Base):
    def test_instala_no_commit_travado_e_cria_a_regra(self):
        sha = self.commit({"skills/x/SKILL.md": TEXTO})
        self.commit({"skills/x/SKILL.md": TEXTO + "versão nova, não revisada\n"})
        self.por_no_catalogo(sha)
        codigo, saida = self.rodar("instalar", "x")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual((self.instalada() / "SKILL.md").read_text(encoding="utf-8"), "---\nname: x\n---\n")
        self.assertEqual(self.lock()["x"]["commit"], sha)
        self.assertTrue((self.projeto / ".claude/rules/blueprint-uso.md").is_file())

    def test_alerta_bloqueia_ate_ser_aceito(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        self.alertas["x"] = ["snyk: high"]
        codigo, saida = self.rodar("instalar", "x")
        self.assertEqual(codigo, 2)
        self.assertIn("[BLOQUEADA] x", saida)
        self.assertEqual(list(self.projeto.iterdir()), [])
        self.assertEqual(self.rodar("instalar", "x", "--aceitar-risco", "x")[0], 0)

    def test_nao_sobrescreve_skill_existente(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        self.instalada().mkdir(parents=True)
        self.assertIn("já existe no projeto", self.rodar("instalar", "x")[1])
        self.assertEqual(list(self.instalada().iterdir()), [])

    def test_recusa_link_simbolico(self):
        os.makedirs(self.origem / "skills/x")
        os.symlink("/etc/passwd", self.origem / "skills/x/link")
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        self.assertIn("links simbólicos", self.rodar("instalar", "x")[1])
        self.assertFalse(self.instalada().exists())

    def test_ignora_o_que_o_catalogo_manda(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO, "skills/x/scripts/a": "a"}), ignorar=["scripts"])
        self.rodar("instalar", "x")
        self.assertFalse((self.instalada() / "scripts").exists())

    def test_agents_md_so_muda_com_autorizacao(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        (self.projeto / "AGENTS.md").write_text("meu texto", encoding="utf-8")
        self.assertIn("[PENDENTE]", self.rodar("instalar", "x", harness="codex")[1])
        self.assertEqual((self.projeto / "AGENTS.md").read_text(encoding="utf-8"), "meu texto")
        self.rodar("atualizar", "--aplicar", "--alterar-instrucoes", harness="codex")
        texto = (self.projeto / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("meu texto\n\n<!-- blueprint-uso -->"), texto)


class Externas(Base):
    def revisar(self, *extra):
        codigo, saida = self.rodar("revisar", "a/b", "x", *extra)
        self.assertEqual(codigo, 0, saida)
        return saida, json.loads(saida[saida.index("{"):])

    def test_nada_e_instalado_sem_aparecer_na_revisao(self):
        self.commit({
            "skills/x/SKILL.md": TEXTO, "skills/x/scripts/a.py": "", "skills/x/scripts/__pycache__/a.pyc": "escondido",
            "skills/x/.DS_Store": "escondido", "skills/x/.oculto": "",
        })
        saida, entrada = self.revisar()
        codigo, texto = self.rodar("instalar", "x", "--externas", self.externas(**entrada), "--aceitar-risco", "x")
        self.assertEqual(codigo, 0, texto)
        listados = set(re.findall(r"^    (\S+)$", saida, re.M))
        instalados = {p.relative_to(self.instalada()).as_posix() for p in self.instalada().rglob("*") if p.is_file()}
        self.assertEqual(listados, {"SKILL.md", "scripts/a.py", ".oculto"})
        self.assertEqual(instalados, listados)

    def test_skill_na_raiz_do_repositorio(self):
        self.commit({"SKILL.md": "---\nname: x\n---\n", "LICENSE": ""})
        saida, entrada = self.revisar()
        self.assertEqual(entrada["x"]["caminho"], ".")
        self.assertNotIn(".git", saida)
        self.rodar("instalar", "x", "--externas", self.externas(**entrada), "--aceitar-risco", "x")
        self.assertEqual({p.name for p in self.instalada().iterdir()}, {"SKILL.md", "LICENSE"})

    def test_revisar_pula_commit_recente_e_instalar_recusa(self):
        antigo = self.commit({"skills/x/SKILL.md": TEXTO})
        novo = self.commit({"skills/x/SKILL.md": TEXTO + "novo"}, dias=1)
        _, entrada = self.revisar()
        self.assertEqual(entrada["x"]["commit"], antigo)
        entrada["x"]["commit"] = novo
        saida = self.rodar("instalar", "x", "--externas", self.externas(**entrada), "--aceitar-risco", "x")[1]
        self.assertIn("menos de 7 dias", saida)
        self.assertFalse(self.instalada().exists())

    def test_sempre_pede_aceite(self):
        self.commit({"skills/x/SKILL.md": TEXTO})
        _, entrada = self.revisar()
        self.assertEqual(self.rodar("instalar", "x", "--externas", self.externas(**entrada))[0], 2)

    def test_arquivo_ruim_vira_mensagem_clara(self):
        sha = "0" * 40
        self.por_no_catalogo(sha)
        casos = {
            "já existe no catálogo": {"x": {"repo": "a/b", "commit": sha, "caminho": "y"}},
            "campos não permitidos": {"y": {"repo": "a/b", "commit": sha, "caminho": "y", "script": "stitch.py"}},
            "texto": {"y": {"repo": "a/b", "commit": 123, "caminho": "y"}},
            "lista de textos": {"y": {"repo": "a/b", "commit": sha, "caminho": "y", "ignorar": "scripts"}},
            "caminho inválido": {"y": {"repo": "a/b", "commit": sha, "caminho": "../y"}},
            "informe repo": {"y": "texto"},
        }
        for mensagem, entrada in casos.items():
            with self.subTest(mensagem):
                codigo, saida = self.rodar("auditar", "y", "--externas", self.externas(**entrada))
                self.assertEqual(codigo, 2)
                self.assertIn(mensagem, saida)
        self.assertIn("não encontrado", self.rodar("auditar", "y", "--externas", "nao-existe.json")[1])

    def test_atualiza_com_externas(self):
        self.commit({"skills/x/SKILL.md": TEXTO}, dias=60)
        _, entrada = self.revisar()
        self.rodar("instalar", "x", "--externas", self.externas(**entrada), "--aceitar-risco", "x")
        self.assertIn("[MANTIDA] x", self.rodar("atualizar")[1])
        novo = self.commit({"skills/x/SKILL.md": TEXTO + "novo"})
        _, entrada = self.revisar()
        arq = self.externas(**entrada)
        self.assertEqual(self.rodar("atualizar", "--externas", arq, "--aplicar")[0], 2)
        codigo, saida = self.rodar("atualizar", "--externas", arq, "--aplicar", "--aceitar-risco", "x")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.lock()["x"]["commit"], novo)

    def test_apaga_revisoes_antigas(self):
        self.commit({"skills/x/SKILL.md": TEXTO})
        velha = Path(tempfile.gettempdir()) / f"{blueprint.REVISAO}velha"
        velha.mkdir()
        os.utime(velha, (0, 0))
        self.revisar()
        self.assertFalse(velha.exists())


class Atualizar(Base):
    def setUp(self):
        super().setUp()
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        self.rodar("instalar", "x")
        self.novo = self.commit({"skills/x/SKILL.md": TEXTO + "novo"})

    def test_em_dia(self):
        saida = self.rodar("atualizar")[1]
        self.assertIn("[EM DIA] x", saida)
        self.assertIn("[EM DIA] uso.md", saida)

    def test_so_altera_com_aplicar(self):
        self.por_no_catalogo(self.novo)
        self.assertIn("[ATUALIZAR] x", self.rodar("atualizar")[1])
        self.assertNotIn("novo", (self.instalada() / "SKILL.md").read_text(encoding="utf-8"))
        self.rodar("atualizar", "--aplicar")
        self.assertIn("novo", (self.instalada() / "SKILL.md").read_text(encoding="utf-8"))

    def test_mantem_o_que_o_usuario_editou(self):
        (self.instalada() / "SKILL.md").write_text("meu", encoding="utf-8")
        self.por_no_catalogo(self.novo)
        self.assertIn("[CONFIRMAR] x", self.rodar("atualizar", "--aplicar")[1])
        self.assertEqual((self.instalada() / "SKILL.md").read_text(encoding="utf-8"), "meu")
        self.rodar("atualizar", "--aplicar", "--substituir", "x")
        self.assertIn("novo", (self.instalada() / "SKILL.md").read_text(encoding="utf-8"))

    def test_saida_sempre_em_utf8(self):
        ambiente = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # o padrão do Windows
        for script, args, trecho in (("blueprint.py", ["--harness", "claude", "listar"], "Há decisões"), ("stitch.py", ["--help"], "já há uma chave")):
            r = subprocess.run([sys.executable, str(SKILL / "scripts" / script), *args], capture_output=True, env=ambiente, cwd=self.projeto)
            self.assertIn(trecho, r.stdout.decode("utf-8"))

    def test_conftest_dos_ajustes_mostra_cada_teste_em_tap(self):
        texto = (SKILL / "ajustes" / "onp-spec-driven.md").read_text(encoding="utf-8")
        modulo = {}
        exec(textwrap.dedent(re.search(r"```python\n(.*?)```", texto, re.S)[1]), modulo)

        def relato(doc, resultado, quando="call"):
            item = SimpleNamespace(obj=SimpleNamespace(__doc__=doc), name="test_x", user_properties=[])
            modulo["pytest_itemcollected"](item)
            return SimpleNamespace(user_properties=item.user_properties, when=quando, **{
                r: r == resultado for r in ("passed", "failed", "skipped")})

        linhas = []
        modulo["pytest_terminal_summary"](SimpleNamespace(write_line=linhas.append, stats={
            "": [relato("AC-001: a @spec:AC-001", "passed", "setup")],
            "passed": [relato("\n    AC-001: a @spec:AC-001\n    resto", "passed"), relato(None, "passed")],
            "error": [relato("AC-002: b @spec:AC-002", "failed", "setup")],
            "skipped": [relato("AC-003: c @spec:AC-003", "skipped", "setup")],
            "warnings": [SimpleNamespace(message="aviso")],
        }))
        self.assertEqual(linhas, [
            "ok 1 - AC-001: a @spec:AC-001", "ok 2 - test_x",
            "not ok 3 - AC-002: b @spec:AC-002", "ok 4 - AC-003: c @spec:AC-003 # SKIP"])

    def test_ajustes_entram_apos_o_cabecalho_e_sao_atualizados(self):
        pasta = self.tmp / "ajustes"
        pasta.mkdir()
        (pasta / "x.md").write_text("ajuste um\n", encoding="utf-8")
        self.enterContext_(mock.patch.object(blueprint, "AJUSTES", pasta))
        self.por_no_catalogo(self.lock()["x"]["commit"], ajustes="x.md")
        self.assertIn("[ATUALIZAR] x", self.rodar("atualizar", "--aplicar")[1])
        texto = (self.instalada() / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("---\nname: x\n---\n\n## Ajustes da blueprint\n"), texto)
        self.assertIn("[EM DIA] x", self.rodar("atualizar")[1])
        (pasta / "x.md").write_text("ajuste dois\n", encoding="utf-8")
        self.rodar("atualizar", "--aplicar")
        texto = (self.instalada() / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("ajuste dois", texto)
        self.assertNotIn("ajuste um", texto)

    def test_aceita_o_nome_completo_da_regra(self):
        codigo, saida = self.rodar("atualizar", "blueprint-uso.md")
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("x\n", saida)


class Remover(Base):
    def setUp(self):
        super().setUp()
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}), regras="telas.md")

    def projeto_vazio(self):
        return [p for p in self.projeto.rglob("*") if p.is_file()] == []

    def test_so_apaga_com_aplicar(self):
        self.rodar("instalar", "x")
        self.assertIn("[REMOVER] x", self.rodar("remover", "x")[1])
        self.assertTrue(self.instalada().exists())
        self.assertEqual(self.rodar("remover", "x", "--aplicar")[0], 0)
        self.assertTrue(self.projeto_vazio())

    def test_mantem_o_que_foi_editado(self):
        self.rodar("instalar", "x")
        (self.instalada() / "SKILL.md").write_text("meu", encoding="utf-8")
        self.assertIn("[MANTIDA] x", self.rodar("remover", "--tudo", "--aplicar")[1])
        self.assertTrue(self.instalada().exists())
        self.assertTrue((self.projeto / ".claude/rules/blueprint-uso.md").exists())
        self.rodar("remover", "--tudo", "--aplicar", "--apagar-editada", "x")
        self.assertTrue(self.projeto_vazio())

    def test_mantem_regra_editada_e_a_que_outra_skill_usa(self):
        self.rodar("instalar", "x")
        self.git("mv", "skills/x", "skills/y")
        sha = self.commit({})
        arq = self.externas(y={"repo": "a/b", "commit": sha, "caminho": "skills/y"})
        self.assertEqual(self.rodar("instalar", "y", "--externas", arq, "--aceitar-risco", "y")[0], 0)
        self.rodar("remover", "x", "--aplicar")
        regras = self.projeto / ".claude/rules"
        self.assertEqual([p.name for p in regras.iterdir()], ["blueprint-uso.md"])
        (regras / "blueprint-uso.md").write_text("meu", encoding="utf-8")
        self.rodar("remover", "y", "--aplicar")
        self.assertFalse(self.instalada("y").exists())
        self.assertTrue((regras / "blueprint-uso.md").exists())

    def test_agents_md_volta_ao_que_era(self):
        for texto in ("meu texto\n", "meu texto\n\n# fim\n"):
            with self.subTest(texto):
                (self.projeto / "AGENTS.md").write_text(texto, encoding="utf-8")
                self.rodar("instalar", "x", "--alterar-instrucoes", harness="codex")
                self.assertNotEqual((self.projeto / "AGENTS.md").read_text(encoding="utf-8"), texto)
                self.rodar("remover", "x", "--aplicar", "--alterar-instrucoes", harness="codex")
                self.assertEqual((self.projeto / "AGENTS.md").read_text(encoding="utf-8"), texto)

    def test_nao_apaga_o_que_nao_instalou(self):
        (self.instalada("minha")).mkdir(parents=True)
        self.assertEqual(self.rodar("remover", "minha", "--aplicar")[0], 2)
        fora = self.projeto / "importante"
        fora.mkdir()
        (self.projeto / ".claude/blueprint-lock.json").write_text('{"../../importante": {}}', encoding="utf-8")
        self.rodar("remover", "--tudo", "--aplicar")
        self.assertEqual(self.rodar("remover", "../../importante", "--aplicar", "--apagar-editada", "../../importante")[0], 2)
        self.assertTrue(fora.exists())
        self.assertTrue(self.instalada("minha").exists())


class Catalogo(Base):
    def test_novidades(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO, "skills/x/scripts/a": ""}), ignorar=["scripts"])
        self.commit({"outra/coisa": "", "skills/x/scripts/a": "mudou"})
        self.assertEqual(self.rodar("novidades")[0], 0)
        self.commit({"skills/x/SKILL.md": TEXTO + "novo"})
        codigo, saida = self.rodar("novidades")
        self.assertEqual(codigo, 1)
        self.assertIn("[MUDOU] x: 1 arquivo", saida)
        self.assertIn("alterado: SKILL.md", saida)

    def test_novidades_aplicar_troca_o_commit_e_a_data(self):
        antigo = self.commit({"skills/x/SKILL.md": TEXTO})
        self.por_no_catalogo(antigo)
        novo = self.commit({"skills/x/SKILL.md": TEXTO + "novo"})
        self.commit({"skills/x/SKILL.md": TEXTO + "recente demais"}, dias=1)
        self.assertEqual(self.rodar("novidades")[0], 1)
        self.assertIn(antigo, self.catalogo.read_text(encoding="utf-8"))
        self.rodar("novidades", "--aplicar")
        dados = json.loads(self.catalogo.read_text(encoding="utf-8"))
        self.assertEqual(dados["skills"]["x"]["commit"], novo)
        self.assertEqual(dados["revisado_em"], str(blueprint.date.today()))
        self.assertEqual(self.rodar("novidades")[0], 0)

    def test_novidades_nao_troca_o_que_nao_instala_mais(self):
        antigo = self.commit({"skills/x/SKILL.md": TEXTO})
        self.por_no_catalogo(antigo)
        self.git("mv", "skills/x", "skills/outra")
        self.commit({"LEIA": ""})
        codigo, saida = self.rodar("novidades", "--aplicar")
        self.assertEqual(codigo, 1)
        self.assertIn("[REVER À MÃO] a/b", saida)
        self.assertIn(antigo, self.catalogo.read_text(encoding="utf-8"))

    def test_novidades_renova_a_data_quando_nada_mudou(self):
        self.por_no_catalogo(self.commit({"skills/x/SKILL.md": TEXTO}))
        texto = self.catalogo.read_text(encoding="utf-8").replace("2099-01-01", "2020-01-01")
        self.catalogo.write_text(texto, encoding="utf-8")
        self.assertIn("[DATA]", self.rodar("novidades", "--aplicar")[1])
        self.assertNotIn("2020-01-01", self.catalogo.read_text(encoding="utf-8"))

    def test_avisa_catalogo_antigo(self):
        self.assertNotIn("[CATÁLOGO ANTIGO]", self.rodar("listar")[1])
        self.catalogo.write_text('{"revisado_em": "2020-01-01", "skills": {}}', encoding="utf-8")
        self.assertIn("[CATÁLOGO ANTIGO]", self.rodar("listar")[1])


class Textos(unittest.TestCase):
    """O catálogo, as regras e o README precisam contar a mesma história."""

    def setUp(self):
        self.skills = json.loads((SKILL / "catalogo.json").read_text(encoding="utf-8"))["skills"]

    def test_catalogo_valido_em_todos_os_programas(self):
        for harness in blueprint.HARNESSES:
            with self.subTest(harness):
                self.assertEqual(blueprint.carregar(harness).keys(), self.skills.keys())

    def test_toda_skill_esta_no_readme_e_na_regra_de_uso(self):
        for arquivo in (RAIZ / "README.md", SKILL / "regras/uso.md"):
            texto = arquivo.read_text(encoding="utf-8")
            for nome in self.skills:
                with self.subTest(arquivo=arquivo.name, skill=nome):
                    self.assertIn(f"`{nome}`", texto)

    def test_todo_ajuste_e_usado(self):
        usados = {s["ajustes"] for s in self.skills.values() if "ajustes" in s}
        self.assertEqual({p.name for p in (SKILL / "ajustes").iterdir()}, usados)

    def test_regras_continuam_leves(self):
        """No Claude Code, elas são lidas em toda sessão. O que for longo vai em ajustes/."""
        self.assertLess(sum(p.stat().st_size for p in (SKILL / "regras").iterdir()), 10_000)

    def test_toda_regra_tem_aviso(self):
        self.assertEqual({p.name for p in (SKILL / "regras").iterdir()}, blueprint.AVISOS.keys())


if __name__ == "__main__":
    unittest.main()
