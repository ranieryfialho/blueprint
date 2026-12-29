# Blueprint

Skill para o Claude Code que prepara um projeto novo: ela faz uma entrevista rápida, recomenda as skills adequadas e instala somente as que você aprovar.

As recomendações saem de um catálogo pequeno. Cada skill dele foi lida antes de entrar e está travada em um commit específico.

## Instalar

Na pasta do projeto, rode:

```bash
npx skills add ranieryfialho/blueprint -a claude-code --copy
```

Você precisa de:

- Node.js 22.20 ou mais novo
- Python 3.10 ou mais novo
- Git
- acesso a este repositório no GitHub, enquanto ele for privado

## Usar

1. Abra uma sessão nova do Claude Code na pasta do projeto e digite `/blueprint`.
2. Responda à entrevista. Ela pula o que os arquivos do projeto já respondem.
3. Confira a lista recomendada e os alertas de segurança e aprove o que quiser.
4. Reinicie a sessão para carregar as skills instaladas.

As skills vão para `.claude/skills/`. O arquivo `.claude/blueprint-lock.json` registra o commit de cada uma e os alertas que você aceitou.

## Catálogo

| Skill | Quando é recomendada | Origem |
|---|---|---|
| `technical-design-doc-creator` | Sempre: escreve o documento técnico (TDD), com uma página em projeto pequeno | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `tlc-prd` | Sempre em projeto médio ou grande; no pequeno, quando é para um cliente ou outra pessoa precisa aprovar, ou quando o problema ou o público não está claro | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `grilling` | Há decisões em aberto e vale questionar o plano | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `onp-spec-driven` | Projeto médio ou grande | [onovoprogramador/onp-spec-driven](https://github.com/onovoprogramador/onp-spec-driven) |
| `create-rfc` | Há mais de um caminho técnico e falta decidir | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `create-adr` | Sempre em projeto médio ou grande; no pequeno, quando há decisão de arquitetura a registrar | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `impeccable` | O projeto tem telas | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| `ponytail` | Projeto pequeno ou médio, com o código mais simples possível | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `security-audit` | Há login, dados pessoais, pagamentos ou exposição à internet | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) |
| `copywriting` | Há página de vendas ou textos de divulgação | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `seo-audit` | O site precisa ser encontrado em buscadores | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| `cro` | Uma página ou formulário precisa converter mais | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |

Os cuidados de cada skill estão no campo `nota` do [catálogo](skills/blueprint/catalogo.json).

### Onde ficam os documentos

| Documento | Pasta |
|---|---|
| PRD: o que construir e por quê | `docs/prds/` |
| RFC: comparação de caminhos | `docs/rfcs/` |
| ADR: decisão tomada | `docs/adrs/` |
| TDD: como construir | `docs/tdds/` |

Ao instalar uma skill de documentos, a `blueprint` cria `.claude/rules/blueprint-documentos.md`, que orienta o Claude a usar essas pastas. Você pode editar esse arquivo: ele não é sobrescrito.

Os documentos que a `onp-spec-driven` cria para cada função grande continuam na pasta dela, porque ela depende deles ali.

### Tamanho do projeto

A `blueprint` conta quantos destes sinais o projeto tem e mostra a conta para você corrigir:

1. Vai ser mantido e receber funções novas por meses.
2. Tem mais de um tipo de usuário, com permissões diferentes.
3. Tem três ou mais partes principais.
4. Depende de serviços externos, como pagamento ou WhatsApp.
5. Um erro causa prejuízo sério.
6. Mais de uma pessoa, ou vários agentes, vão programar.

Com 0 ou 1 sinal, o projeto é pequeno. Com 2 ou 3, médio. Com 4 ou mais, grande.

## Segurança

- **Versão travada:** o instalador baixa exatamente o commit revisado. Uma mudança no repositório original não chega ao seu projeto sozinha.
- **Auditoria na hora:** antes de instalar, ele consulta as auditorias do [skills.sh](https://www.skills.sh). Se houver alerta, ou se a consulta falhar, a skill só entra com a sua aprovação.
- **Só o necessário:** partes não revisadas ou sem uso ficam de fora. Na `impeccable`, por exemplo, isso exclui a pasta que baixaria um programa pronto. Por isso, o modo ao vivo, as capturas de tela e o detector automático dela não funcionam.
- **Nada é sobrescrito:** se uma skill escolhida já existe no projeto, a instalação para sem alterar nada.

A revisão reduz o risco, mas não é garantia. As skills instaladas rodam com as mesmas permissões do Claude Code.

## Manter o catálogo

Para adicionar ou atualizar uma skill, siga o [roteiro de revisão](skills/blueprint/adicionar-skill.md). Popularidade no skills.sh não conta como prova de segurança.

O instalador também pode ser usado direto, na raiz do projeto:

```bash
python3 .claude/skills/blueprint/scripts/blueprint.py listar
python3 .claude/skills/blueprint/scripts/blueprint.py auditar create-adr
python3 .claude/skills/blueprint/scripts/blueprint.py instalar create-adr
```

Se houver alerta e você decidir aceitá-lo, acrescente `--aceitar-risco <skill>` ao comando `instalar`.
