# Blueprint

Skill para agentes de programação (Claude Code, Codex, Cursor, GitHub Copilot, OpenCode e outros) que prepara um projeto novo, de software ou científico (TCC, mestrado, doutorado, artigo): ela faz uma entrevista rápida, recomenda as skills adequadas e instala somente as que você aprovar.

As recomendações saem de um catálogo pequeno. Cada skill dele foi lida antes de entrar e está travada em um commit específico.

## Instalar

Na pasta do projeto, rode o comando do programa que você usa.

Claude Code:

```bash
npx skills add ranieryfialho/blueprint -a claude-code --copy
```

Codex, Cursor, GitHub Copilot, OpenCode, Gemini CLI, Antigravity e os demais que leem `.agents/skills`:

```bash
npx skills add ranieryfialho/blueprint -a universal --copy
```

Você precisa de:

- Node.js 22.20 ou mais novo
- Python 3.10 ou mais novo
- Git
- acesso a este repositório no GitHub, enquanto ele for privado

## Usar

1. Abra uma sessão nova na pasta do projeto e digite `/blueprint`. No Codex, é `$blueprint`. Se o seu programa não tiver esse atalho, peça "use a skill blueprint".
2. Responda à entrevista, toda em múltipla escolha. Ela pula o que os arquivos do projeto já respondem.
3. Confira a lista recomendada e os alertas de segurança e aprove o que quiser.
4. Reinicie a sessão para carregar as skills instaladas.

No Claude Code, as skills vão para `.claude/skills/`. Nos demais, para `.agents/skills/`. O arquivo `blueprint-lock.json`, em `.claude/` ou `.agents/`, registra o commit de cada uma e os alertas que você aceitou.

### Diferenças entre os programas

- `onp-spec-driven`: tem versão para Claude Code, Codex, Cursor, OpenCode e Antigravity. Nos outros, não é oferecida. No Cursor e no OpenCode, vai para `.cursor/skills/` e `.opencode/skills/`. No Cursor, o comando `executar` dela aprova comandos sem perguntar.
- `impeccable`: fora do Claude Code, é instalada a versão genérica do autor, escrita pensando no Codex.
- As demais são iguais em todos.

## Catálogo

A primeira pergunta é o tipo do projeto. Cada tipo tem perguntas e skills próprias. Um trabalho científico que inclui construir um sistema usa os dois.

### Software

| Skill | Quando é recomendada | Origem |
|---|---|---|
| `ponytail` | Sempre: mantém o código o mais simples possível | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `technical-design-doc-creator` | Sempre: escreve o documento técnico (TDD), com uma página em projeto pequeno | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `tlc-prd` | Sempre em projeto médio ou grande; no pequeno, quando é para um cliente ou outra pessoa precisa aprovar, ou quando o problema ou o público não está claro | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `grilling` | Há decisões em aberto e vale questionar o plano | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `onp-spec-driven` | Projeto médio ou grande | [onovoprogramador/onp-spec-driven](https://github.com/onovoprogramador/onp-spec-driven) |
| `create-rfc` | Há mais de um caminho técnico e falta decidir | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `create-adr` | Sempre em projeto médio ou grande; no pequeno, quando há decisão de arquitetura a registrar | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `impeccable` | O projeto tem telas | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| `security-audit` | Há login, dados pessoais, pagamentos ou exposição à internet | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) |
| `copywriting` | Há página de vendas ou textos de divulgação | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `seo-audit` | O site precisa ser encontrado em buscadores | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `cro` | Uma página ou formulário precisa converter mais | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |

### Trabalho científico

| Skill | Quando é recomendada | Origem |
|---|---|---|
| `checador-citacoes` | Sempre: confere se cada referência existe e se citações e lista combinam | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `abnt-formatacao` | Sempre que a norma for ABNT: estrutura, citações, referências e modelo em Word, com perfis de 50 instituições | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `biblioteca-citacoes` | Há muitas referências para organizar | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `literature-review` | Haverá revisão de literatura | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `scientific-critical-thinking` | Definir o método, avaliar estudos ou preparar a defesa | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `statistical-analysis` | Pesquisa quantitativa ou mista, do tamanho da amostra à análise | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `scientific-writing` | Escrever ou revisar o texto, se a instituição permitir IA nisso | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `grilling` | Há decisões em aberto, ou para treinar a defesa | [mattpocock/skills](https://github.com/mattpocock/skills) |

Com elas vem o arquivo `blueprint-cientifico.md`, que manda o agente:

- nunca inventar referência e marcar o que não conseguiu confirmar como `[VERIFICAR: ...]`;
- usar ABNT, com o manual da instituição acima da regra geral;
- não enviar texto inédito nem dados de participantes para serviços externos;
- respeitar o que a instituição permite no uso de IA.

As três skills de citações são de um autor pouco conhecido, e duas ainda não têm auditoria no skills.sh. Por isso, o instalador pede a sua aprovação. Nenhuma delas substitui a conferência do orientador ou da biblioteca.

### Cuidados

Os cuidados de cada skill estão no campo `nota` do [catálogo](skills/blueprint/catalogo.json).

### Onde ficam os documentos

| Documento | Pasta |
|---|---|
| PRD: o que construir e por quê | `docs/prds/` |
| RFC: comparação de caminhos | `docs/rfcs/` |
| ADR: decisão tomada | `docs/adrs/` |
| TDD: como construir | `docs/tdds/` |

Ao instalar uma skill de documentos, a `blueprint` cria `blueprint-documentos.md`, que orienta o agente a usar essas pastas. Você pode editar esse arquivo: ele não é sobrescrito. No Claude Code, ele fica em `.claude/rules/`. Nos demais, fica em `.agents/`, e a `blueprint` acrescenta um aviso ao fim do `AGENTS.md` (`GEMINI.md` no Gemini CLI) apontando para ele.

Os documentos que a `onp-spec-driven` cria para cada função grande continuam na pasta dela, porque ela depende deles ali.

### Tamanho do projeto

Vale só para software. A `blueprint` conta quantos destes sinais o projeto tem e mostra a conta para você corrigir:

1. Continua em uso e ganha funções novas depois da primeira versão.
2. Tem mais de um tipo de usuário, com permissões diferentes.
3. Tem três ou mais partes principais.
4. Depende de serviços externos, como pagamento ou WhatsApp.
5. Uma falha causa prejuízo de dinheiro, de dados ou para o negócio, ou ele guarda dados sensíveis.
6. Mais de uma pessoa mexe no código, ou vários agentes de IA trabalham nele ao mesmo tempo.

Com 0 ou 1 sinal, o projeto é pequeno. Com 2 ou 3, médio. Com 4 ou mais, grande.

## Segurança

- **Versão travada:** o instalador baixa exatamente o commit revisado. Uma mudança no repositório original não chega ao seu projeto sozinha.
- **Auditoria na hora:** antes de instalar, ele consulta as auditorias do [skills.sh](https://www.skills.sh). Se houver alerta, ou se a consulta falhar, a skill só entra com a sua aprovação.
- **Só o necessário:** partes não revisadas ou sem uso ficam de fora. Na `impeccable`, por exemplo, isso exclui a pasta que baixaria um programa pronto. Por isso, o modo ao vivo, as capturas de tela e o detector automático dela não funcionam.
- **Nada é sobrescrito:** se uma skill escolhida já existe no projeto, a instalação para sem alterar nada.

A revisão reduz o risco, mas não é garantia. As skills instaladas rodam com as mesmas permissões do agente.

## Manter o catálogo

Para adicionar ou atualizar uma skill, siga o [roteiro de revisão](skills/blueprint/adicionar-skill.md). Popularidade no skills.sh não conta como prova de segurança.

O instalador também pode ser usado direto, na raiz do projeto:

```bash
python3 .claude/skills/blueprint/scripts/blueprint.py listar
python3 .claude/skills/blueprint/scripts/blueprint.py auditar create-adr
python3 .claude/skills/blueprint/scripts/blueprint.py instalar create-adr
```

Fora do Claude Code, troque `.claude` por `.agents` e informe o programa antes do comando, como em `blueprint.py --harness codex listar`. Os valores aceitos são `claude`, `codex`, `cursor`, `opencode`, `antigravity`, `gemini` e `outro`.

Se houver alerta e você decidir aceitá-lo, acrescente `--aceitar-risco <skill>` ao comando `instalar`.
