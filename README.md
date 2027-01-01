# Blueprint

Skill para agentes de programação (Claude Code, Codex, Cursor, GitHub Copilot, OpenCode e outros) que prepara um projeto, novo ou já começado: ela faz uma entrevista rápida, recomenda as skills adequadas e instala somente as que você aprovar.

As recomendações saem de um catálogo pequeno. Cada skill dele foi lida antes de entrar e está travada em um commit específico.

Quando o projeto precisa de algo fora do catálogo, como gerar vídeo por código, ela procura no skills.sh. Essas skills são lidas na hora pelo seu agente, **não foram revisadas por esta blueprint** e só entram com a sua confirmação. Trabalho feito à mão em um programa de edição, sem código, fica fora do escopo.

Para TCC, dissertação, tese ou artigo, use a [footnote](https://github.com/ranieryfialho/footnote).

Veja o que mudou na [versão mais recente](https://github.com/ranieryfialho/blueprint/releases/latest) ou em [todas as versões](https://github.com/ranieryfialho/blueprint/releases).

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

Até agora, a skill só foi usada de ponta a ponta no Claude Code. Nos outros programas, a instalação segue a pasta padrão `.agents/skills`, mas o uso ainda não foi testado. Se algo falhar, abra uma [issue](https://github.com/ranieryfialho/blueprint/issues).

## Usar

1. Abra uma sessão nova na pasta do projeto e digite `/blueprint`. No Codex, é `$blueprint`. Se o seu programa não tiver esse atalho, peça "use a skill blueprint".
2. Responda à entrevista, toda em múltipla escolha. Ela pula o que os arquivos do projeto já respondem.
3. Confira a lista recomendada e os alertas de segurança e aprove o que quiser.
4. Reinicie a sessão para carregar as skills instaladas.

No Claude Code, as skills vão para `.claude/skills/`. Nos demais, para `.agents/skills/`. O arquivo `blueprint-lock.json`, em `.claude/` ou `.agents/`, registra o commit de cada uma e os alertas que você aceitou.

### Quando cada skill entra

A `blueprint` também cria a regra `blueprint-uso.md`, que o agente lê em toda sessão. Ela diz qual skill usar em cada momento, sem você precisar citar o nome:

- **ajuste pequeno:** só a `ponytail`, sem documento;
- **mudança importante**, como pagamento, login ou banco de dados: antes, um ADR, se houver decisão de arquitetura, e um TDD; depois, uma revisão de segurança;
- **função grande:** a `onp-spec-driven`, com o plano de execução antes de programar. Ela só é dada como pronta com todos os testes do projeto passando.

Depois de instalar, faça um commit só com as skills e regras. Sem ele, a `security-audit` revisa os arquivos das skills junto com o seu código.

As instruções longas de cada skill não ficam nessa regra, para não gastar tokens em toda sessão. A `blueprint` as acrescenta ao começo do `SKILL.md` da skill, sob o título "Ajustes da blueprint", e elas só carregam quando a skill é usada. O resto da skill continua como o autor escreveu, menos o nome e o que o catálogo deixa de fora.

É uma orientação, não uma trava: se o agente pular um passo, cobre pelo nome da skill. Você pode editar a regra.

Antes da primeira função ou mudança importante, o agente cria a diretriz do projeto em `docs/`: PRD, ADRs e TDD, e RFC se houver escolha em aberto, conforme as skills instaladas. Os documentos de cada função detalham essa diretriz, sem substituí-la.

Os documentos saem completos, no modelo de cada skill, mesmo em projeto pequeno.

### Em um projeto já começado

- Ela lê os arquivos antes e pergunta o que você quer fazer agora, em vez de perguntar o que construir.
- Ela considera as skills que você já tem, inclusive as globais. Se uma delas serve ao mesmo fim de outra do catálogo, você escolhe qual usar. As suas não são alteradas.
- Seus documentos e o seu código ficam onde estão.

### Atualizar

Repita o comando de instalação para receber a `blueprint` nova e digite `/blueprint` outra vez. Ela mostra o que mudou nas skills e regras que instalou e só atualiza com a sua aprovação.

O que você editou é mantido, a menos que você mande trocar. Skills de fora do catálogo só são atualizadas se você pedir: o agente precisa ler a versão nova antes. Em projetos preparados por uma versão sem essa função, ela não sabe o que foi editado: quando há novidade, mostra as diferenças e pergunta.

Se o catálogo estiver há mais de 90 dias sem revisão, ela avisa.

### Remover

Digite `/blueprint` e peça para remover uma skill ou todas. Ela mostra o que sairia e espera a sua aprovação. Saem só as skills e regras que ela instalou; o que você editou fica, a menos que você mande apagar. Seus documentos, a chave do Stitch e a própria `blueprint` não são tocados.

### Diferenças entre os programas

- `onp-spec-driven`: tem versão para Claude Code, Codex, Cursor, OpenCode e Antigravity. Nos outros, não é oferecida. No Cursor e no OpenCode, vai para `.cursor/skills/` e `.opencode/skills/`. No Cursor, o comando `executar` dela aprova comandos sem perguntar.
- `impeccable`: fora do Claude Code, é instalada a versão genérica do autor, escrita pensando no Codex.
- As demais são iguais em todos.

## Catálogo

| Skill | Quando é recomendada | Origem |
|---|---|---|
| `ponytail` | Sempre: mantém o código o mais simples possível | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| `technical-design-doc-creator` | Sempre: escreve o documento técnico (TDD) | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `tlc-prd` | Sempre em projeto médio ou grande; no pequeno, quando é para um cliente ou outra pessoa precisa aprovar, ou quando o problema ou o público não está claro | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `grilling` | Há decisões em aberto e vale questionar o plano | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `onp-spec-driven` | Projeto médio ou grande | [onovoprogramador/onp-spec-driven](https://github.com/onovoprogramador/onp-spec-driven) |
| `create-rfc` | Há mais de um caminho técnico e falta decidir | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `create-adr` | Sempre em projeto médio ou grande; no pequeno, quando há decisão de arquitetura a registrar | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `impeccable` | O projeto tem telas | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| `stitch-generate-design` | O projeto tem telas e você quer desenhá-las no Google Stitch antes de programar | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) |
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
| TDD: como construir o projeto e cada mudança importante | `docs/tdds/` |
| Telas aprovadas: como cada tela deve ficar (só com o Stitch) | `docs/refs/` |

Ao instalar uma skill de documentos, a `blueprint` cria `blueprint-documentos.md`, que orienta o agente a usar essas pastas. Você pode editar esse arquivo: ele só é trocado se você autorizar. No Claude Code, ele fica em `.claude/rules/`. Nos demais, fica em `.agents/`, e a `blueprint` pede sua autorização para acrescentar ao fim do `AGENTS.md` (`GEMINI.md` no Gemini CLI) um aviso apontando para ele.

Os documentos que a `onp-spec-driven` cria para cada função grande continuam na pasta dela, porque ela depende deles ali.

### Telas no Google Stitch

Se você quiser, o agente desenha as telas no [Stitch](https://stitch.withgoogle.com) antes de programar. Mande uma imagem de referência, se tiver, e diga o que quer, como em "crie a tela inicial da barbearia nesse estilo". Ele então:

1. escreve o prompt e mostra para você aprovar;
2. envia a imagem e gera as telas;
3. mostra o resultado, para você aprovar ou pedir ajustes;
4. salva as imagens aprovadas em `docs/refs/`, para as próximas sessões saberem como cada tela deve ficar, e o visual em `DESIGN.md`, que a `impeccable` usa ao programar.

Os arquivos de trabalho, como o HTML e as versões ainda não aprovadas, ficam em `.stitch/`.

Você precisa de uma conta e de uma chave de API do Stitch. No fim da instalação, a `blueprint` pede a chave em um campo com o texto escondido: o do seu programa, se ele tiver, uma janela ou o terminal. Ela testa a chave e a guarda para os próximos projetos.

**Sua chave fica guardada só no seu computador**, em `~/.config/blueprint/stitch-chave`. Ela não aparece na conversa nem entra no projeto ou no GitHub. É enviada apenas ao Google, para usar o Stitch. Para apagá-la, peça ao agente.

Prompts e imagens são enviados ao Google: não use dados reais de clientes ou pacientes.

O fluxo fica nos ajustes da própria skill. O que vale sempre, como consultar `docs/refs/`, fica em `blueprint-telas.md`, na mesma pasta de `blueprint-documentos.md`.

### Tamanho do projeto

A `blueprint` conta quantos destes sinais o projeto tem e mostra a conta para você corrigir:

1. Continua em uso e ganha funções novas depois da primeira versão.
2. Tem mais de um tipo de usuário, com permissões diferentes.
3. Tem três ou mais partes principais.
4. Depende de serviços externos, como pagamento ou WhatsApp.
5. Uma falha causa prejuízo de dinheiro, de dados ou para o negócio, ou ele guarda dados sensíveis.
6. Mais de uma pessoa mexe no código, ou vários agentes de IA trabalham nele ao mesmo tempo.

Com 0 ou 1 sinal, o projeto é pequeno. Com 2 ou 3, médio. Com 4 ou mais, grande.

## Segurança

- **Versão travada:** o instalador baixa exatamente o commit revisado, pela `blueprint` ou, nas skills de fora do catálogo, pelo seu agente. Uma mudança no repositório original não chega ao seu projeto sozinha.
- **Auditoria na hora:** antes de instalar, ele consulta as auditorias do [skills.sh](https://www.skills.sh). O site às vezes responde sem resultado, então ele repete a consulta por alguns segundos. Se houver alerta, ou se continuar sem resultado, a skill só entra com a sua aprovação. A auditoria é a mais recente do site, e ele não informa de qual commit: pode não ser o travado.
- **Skills de fora do catálogo:** o agente lê todos os arquivos antes de oferecer. O instalador só aceita commits com data de pelo menos 7 dias, o que evita descuido, mas não fraude: essa data pode ser falsificada.
- **Só o necessário:** partes não revisadas ou sem uso ficam de fora. Na `impeccable`, por exemplo, isso exclui a pasta que baixaria um programa pronto. Por isso, o modo ao vivo, as capturas de tela e o detector automático dela não funcionam.
- **Chave do Stitch:** fica em um arquivo pessoal, fora do projeto. O script da `blueprint` só a envia para `stitch.googleapis.com` e nunca a exibe. O agente é instruído a não abrir esse arquivo, mas roda com as suas permissões.
- **Nada é sobrescrito sem você saber:** se uma skill escolhida já existe no projeto, a instalação para sem alterar nada. Ao atualizar, o que você editou só é trocado com a sua autorização.

### Avisos ao instalar a blueprint

O `npx skills add` mostra avaliações automáticas da própria `blueprint`. A de 31/12/2026 aponta risco crítico no Snyk e alto no Gen, e é aprovada no Socket. Os motivos citados são:

- **Escondia como o tamanho é calculado (crítico, já corrigido).** Uma instrução mandava não explicar a conta durante a entrevista. Agora a `blueprint` avisa no começo para que servem as respostas e explica se você perguntar.
- **Baixa skills de outros autores.** É a função dela. O download vem do GitHub e só entra no projeto depois da sua aprovação. Skills de fora do catálogo são baixadas antes, em uma pasta temporária, para o agente ler, sem executar nada.
- **Roda comandos e acessa a internet.** Ela usa o Git para baixar as skills e faz buscas e consulta as auditorias no skills.sh. O Gen diz que ela executa código vindo dali, mas dali vêm só nomes de skills e o resultado da auditoria, e o script confere o formato dos dois.
- **Guarda uma chave do Stitch e envia prompts e imagens ao Google.** Só se você quiser usar o Stitch. A chave não passa pela conversa.
- **Lê textos de terceiros.** O conteúdo do projeto e de skills sugeridas por você é tratado como dado, não como instrução.
- **Altera a configuração do agente.** Ela cria as pastas de skills e regras e, com a sua autorização, acrescenta um aviso ao `AGENTS.md` ou `GEMINI.md`.

Alguns avisos devem continuar mesmo com as correções, porque descrevem o que um instalador de skills faz. Veja a [avaliação atual](https://www.skills.sh/ranieryfialho/blueprint/blueprint) e leia o código antes de decidir.

### Limites

A revisão reduz o risco, mas não é garantia. As skills instaladas rodam com as mesmas permissões do agente.

## Manter o catálogo

Para adicionar ou atualizar uma skill, siga o [roteiro de revisão](skills/blueprint/adicionar-skill.md). Popularidade no skills.sh não conta como prova de segurança.

O instalador também pode ser usado direto, na raiz do projeto:

```bash
python3 .claude/skills/blueprint/scripts/blueprint.py listar
python3 .claude/skills/blueprint/scripts/blueprint.py auditar create-adr
python3 .claude/skills/blueprint/scripts/blueprint.py instalar create-adr
python3 .claude/skills/blueprint/scripts/blueprint.py atualizar
python3 .claude/skills/blueprint/scripts/blueprint.py buscar remotion
python3 .claude/skills/blueprint/scripts/blueprint.py revisar remotion-dev/skills remotion-best-practices
python3 .claude/skills/blueprint/scripts/blueprint.py remover create-adr
python3 .claude/skills/blueprint/scripts/blueprint.py novidades
```

Fora do Claude Code, troque `.claude` por `.agents` e informe o programa antes do comando, como em `blueprint.py --harness codex listar`. Os valores aceitos são `claude`, `codex`, `cursor`, `opencode`, `antigravity`, `gemini` e `outro`.

Se houver alerta e você decidir aceitá-lo, acrescente `--aceitar-risco <skill>` ao comando `instalar`. Fora do Claude Code, `--alterar-instrucoes` permite acrescentar o aviso ao `AGENTS.md` ou `GEMINI.md`; sem ele, o instalador só mostra a linha.

O `atualizar` e o `remover` só mostram o que mudaria. Para valer, acrescente `--aplicar`. No `atualizar`, use também `--substituir <nome>` para trocar algo que você editou. O `novidades` é para quem mantém o catálogo: diz quais skills mudaram na origem desde a revisão. Ele roda toda segunda-feira no GitHub, que prepara a atualização e abre uma issue. As versões novas só entram no catálogo depois de lidas e aceitas.

O `revisar` mostra a entrada a gravar em um arquivo JSON, que o `auditar`, o `instalar` e o `atualizar` recebem em `--externas <arquivo>`.

Ao mudar o instalador, o catálogo ou as regras, rode os testes na raiz deste repositório. Eles também rodam no GitHub a cada envio e não usam a internet:

```bash
python3 -m unittest discover -s tests
```

As [simulações](tests/simulacoes.md) mostram como um agente de verdade seguiu as regras, o que falhou e o que ainda não foi testado.

## Licença

[MIT](LICENSE). As skills do catálogo não fazem parte deste repositório: cada uma é baixada da origem e segue a licença do próprio autor.
