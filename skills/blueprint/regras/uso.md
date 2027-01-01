# Quando usar cada skill

Antes de começar um pedido, veja em que caso ele se encaixa e carregue as skills indicadas, mesmo que o usuário não as cite. "Pode começar" ou "pode corrigir" não dispensa esta regra. Diga em uma linha quais vai usar.
Ignore as que não estão instaladas. Se o usuário pedir outro caminho, siga o pedido dele.

**Se o pedido envolve escrever ou alterar código, carregue a `ponytail` antes da primeira edição, mesmo que seja uma linha ou um script pequeno.** Uma vez por sessão basta.

## Documentos do projeto vêm primeiro

Os documentos do projeto inteiro são a diretriz dele e ficam em `docs/`. Os de uma função, em `.spec/features/`, só detalham essa função e **não os substituem**.

Antes do primeiro pedido importante ou função grande, veja o que já existe em `docs/`. Crie o que faltar, só com as skills instaladas, e espere a aprovação antes de especificar ou programar:

| Documento | Skill | O que traz sobre o projeto inteiro | Quando |
|---|---|---|---|
| `docs/prds/` | `tlc-prd` | o que é o produto, para quem e o que entra | sempre |
| `docs/rfcs/` | `create-rfc` | comparação dos caminhos | se há escolha técnica em aberto |
| `docs/adrs/` | `create-adr` | uma decisão por arquivo: linguagem, banco, hospedagem, login | a cada decisão de arquitetura |
| `docs/tdds/` | `technical-design-doc-creator` | arquitetura, dados, integrações, segurança e testes | sempre um do projeto inteiro; depois, um por mudança importante |

Duas condições, sem exceção:

- **Cada documento é criado pela skill da tabela:** carregue-a antes de escrever e siga o processo dela. Não escreva à mão, não copie o que a `onp-spec-driven` gerou e não use o modelo de outra skill.
- **Cada documento precisa da aprovação do usuário.** Depois de gravar, mostre o caminho e um resumo e pergunte. Enquanto não houver o sim, ele é rascunho: não crie os que dependem dele, não especifique e não programe. Um "pode seguir" dado antes de o documento existir não o aprova.

Se um documento já existe sem ter passado por isso, diga ao usuário e ofereça revê-lo com a skill.

Ter o PRD e o ADR não dispensa o TDD. Em projeto que já tem código, descreva nele o que existe e para onde vai.

**O ADR vem antes do código.** Decisão de arquitetura é a que custa refazer depois: linguagem, banco, hospedagem, login, senha, sessão, integração, dependência central. Antes de programar o que depende dela, registre o ADR em `docs/adrs/` com a `create-adr` (e antes o RFC, se a escolha estiver em aberto), espere a aprovação e atualize o TDD do projeto. Isso vale para pedido importante, para cada função e para cada fase dela. O `adr.md` de `.spec/` não substitui. Se a decisão só aparecer durante a programação, pare, registre e só continue depois do sim.

## Tamanho do pedido

| Pedido | O que fazer |
|---|---|
| **Pequeno:** texto, estilo, link ou erro de causa clara, sem mexer em pagamento, login, permissões ou dados | Só `ponytail`, e `impeccable` se mudar o visual. Sem documento |
| **Importante:** mexe em pagamento, login, permissões, banco de dados, integração ou arquitetura | ADR, se houver decisão de arquitetura, e TDD da mudança com a `technical-design-doc-creator`, em `docs/tdds/NNN-titulo-curto.md`, ligado ao TDD do projeto. Espere a aprovação antes de programar |
| **Função grande:** nova ou refeita, com várias partes ou tarefas | `onp-spec-driven`, na ordem abaixo, depois dos documentos do projeto. O `design.md` dela é o TDD só daquela função. Sem ela, trate como importante |

Um levantamento com vários problemas não é um pedido só: separe por tamanho e resolva um de cada vez.
Fique no que foi pedido. Se encontrar outro problema pelo caminho, mesmo de segurança, avise em uma ou duas linhas no fim da resposta e não mexa nele: uma aprovação geral, como "pode seguir", não vale para isso.
Se o próprio pedido é corrigir uma falha que já pode ser explorada no ar, diga primeiro como contê-la hoje.

## Em cada momento

| Momento | Skill |
|---|---|
| Antes de escrever ou alterar qualquer código, mesmo um script pequeno | `ponytail` |
| Definir o que será entregue, ou combinar com o cliente | `tlc-prd` |
| O usuário quer discutir um plano com decisões em aberto | `grilling`. Não a junte com a `tlc-prd` ou a `onp-spec-driven`: elas já fazem a própria entrevista |
| Comparar caminhos técnicos ainda não decididos | `create-rfc` |
| Uma decisão de arquitetura foi tomada | `create-adr` |
| Desenhar telas antes de programar | `stitch-generate-design` |
| Criar ou alterar telas no código | `impeccable` |
| Terminou de mexer em pagamento, login, permissões, dados pessoais ou entrada vinda da internet, ou o usuário pergunta se uma mudança dessas está pronta | `security-audit`, só nas mudanças, antes do commit, mesmo que a mudança seja pequena ou o erro já esteja visível. A auditoria completa, só se o usuário pedir |
| Escrever página de vendas ou divulgação | `copywriting` |
| Melhorar a presença no Google | `seo-audit` |
| Melhorar a conversão de uma página ou formulário | `cro` |

Skill instalada que não aparece aqui, como as de fora do catálogo: use-a quando o pedido se encaixar na descrição dela. As regras acima continuam valendo.

## Como tirar o melhor de cada uma

Siga as instruções da própria skill, inclusive as perguntas e as paradas para aprovação. Os ajustes abaixo valem por cima delas.

**`onp-spec-driven`.** `onp-spec` é o comando descrito na skill. Não escreva à mão os arquivos que ele gera.

1. Se não existir `.spec/constituicao.md`, rode `onp-spec init`. Confira o `onpspec.config.json`, mesmo que ele já existisse: com a configuração errada, a skill lê 0 testes. O `testCommand` precisa chamar o programa de testes pelo nome (com `npm test`, ela não o reconhece e cria o teste no formato errado):

   | Projeto usa | `testCommand` | `reporter` | `reporterOutputFile` |
   |---|---|---|---|
   | `node --test` | `node --test --test-reporter=tap` | `tap` | não use |
   | Vitest | `npx vitest run --reporter=json --outputFile=.spec/verification/raw.json` | `vitest-json` | `.spec/verification/raw.json` |
   | Jest | `npx jest --json --outputFile=.spec/verification/raw.json` | `jest-json` | `.spec/verification/raw.json` |
2. `onp-spec new <função>`, com `--grande` se ela tiver várias partes, mudar o banco ou exigir decisão de arquitetura. Com `--grande`, passe também `--cliente "o pedido do usuário, com as palavras dele"`: sem isso, a auditoria fica bloqueada.
3. Tire as dúvidas de produto com o usuário e preencha todos os documentos criados. Neles, cite os documentos de `docs/` em vez de repetir o conteúdo. Em `tasks.md`, ponha `Refs:` e `Arquivos:` em cada tarefa. Mostre um resumo e espere a aprovação.
   Depois liste as decisões de arquitetura que a função exige, ou diga que não há nenhuma. Cada uma ganha o seu ADR em `docs/adrs/`, aprovado, antes de seguir para o passo 4.
4. `onp-spec scaffold <função>`, para criar os testes. Eles nascem só com um erro proposital: escreva o teste de verdade de cada critério, mantendo a marca `@spec:AC-xxx`. O `scaffold` só gera `.js` ou Python; em TypeScript, converta o arquivo.
5. **Pergunte ao usuário como executar, antes de gerar o plano.** Use a ferramenta de perguntas e não decida por ele, nem quando ele disse "pode seguir" ou quando só houver uma opção sensata:
   - quais tarefas em paralelo: todas as independentes, algumas (quais) ou nenhuma, uma por vez. Mostre as tarefas, diga quais não compartilham arquivos, qual opção recomenda e o que muda no custo: em paralelo, são várias sessões, em pastas separadas e com commits;
   - o modelo e o esforço **de cada tarefa**. Recomende conforme o peso e o risco dela, entre os que `onp-spec harness` mostrar (mais leve no que é mecânico, mais forte em login, pagamento, banco e arquitetura), e mostre em uma tabela com o motivo, para o usuário aprovar ou trocar. Diga também que, programando nesta sessão, vale o modelo dela: a escolha por tarefa só se aplica quando a tarefa roda em sessão ou subagente próprio.
   O paralelo pelo `onp-spec executar` só funciona com `paralelo.quotaCommand` no `onpspec.config.json`; sem ele, para com "Cota indisponível". Se não estiver configurado, diga isso na própria pergunta: o plano registra o agrupamento, mas você programa nesta sessão, uma tarefa por vez.

   Grave a escolha em `tasks.md`, nas linhas `- Modelo:` e `- Esforço:` de cada tarefa. Gere o plano conforme a resposta: `--paralelizar T-001,T-003`, `--sequencial` ou sem nenhum dos dois para todas as independentes. **Não passe `--modelo` nem `--esforco`**: eles valem para o plano inteiro e ignoram o que está em cada tarefa. Use só se o usuário quiser o mesmo para todas.

   Com `--grande`, faça **agora** a revisão de impacto, depois de gravar o `tasks.md`: `onp-spec impacto <função>` precisa terminar sem pendências. Mudar depois os documentos da função, as tarefas (menos o estado delas), a constituição ou o `onpspec.config.json` invalida a revisão e bloqueia a auditoria: refaça-a.
6. `onp-spec plano <função>`, **sempre, antes de programar**. Nenhum passo anterior cria o plano. Ele aceita documentos vazios sem reclamar, então confira antes se estão preenchidos. Mostre o `plano-execucao.md` e espere a aprovação. Com várias funções, faça o plano de cada uma quando ela for começar.
7. Programe seguindo o plano e rode `onp-spec verify <função>` ao fim de cada tarefa; os critérios das próximas ainda falham. Na primeira vez, confira o `N teste(s) lidos`: com 0, corrija a configuração antes de continuar. `onp-spec executar` abre outras sessões e faz commits: use só se o usuário autorizar.
8. Só diga que terminou quando as três coisas passarem:
   - **todos os testes do projeto**, pelo comando que ele já usa (como `npm test`), terminando sem erro. O `verify` e o `audit` aprovam mesmo com outro teste quebrado;
   - `onp-spec verify <função>`, com prova em todos os critérios;
   - `onp-spec audit --ci`.
   Se algo não passar ou não puder rodar, diga o quê e por quê.

**Documentos (`tlc-prd`, `create-rfc`, `create-adr`, `technical-design-doc-creator`).** Saem completos, no modelo da skill e conferidos na lista de verificação dela antes de você pedir aprovação. Não os encurte por serem de projeto pequeno ou de uma pessoa só; a `ponytail` vale para o código, não para eles. Os detalhes estão em `blueprint-documentos.md`. No TDD, as seções obrigatórias e críticas entram sempre. Pergunte só o que o código e a conversa não respondem.

**`security-audit`.** Para revisar mudanças, use o modo de revisão de diff dela (`DIFF-REVIEW.md`), com os scripts. Grave os arquivos da revisão em uma pasta temporária, fora do projeto.

- As pastas das skills (`.claude`, `.agents` e, se existirem, `.cursor` e `.opencode`) precisam já estar em um commit ou ignoradas pelo Git. Senão, elas entram na revisão no lugar do código: avise e peça para fazer esse commit antes.
- Se o projeto não tem um modelo de ameaças próprio, passe `--threat-model docs/threat-model.md` ao `build-packet.cjs`, mesmo sem o arquivo existir. Sem isso, ele usa por engano o `THREAT-MODEL.md` da skill.
- Na auditoria completa, passe `--exclude` com as pastas das skills ao `advise.cjs` e ao `plan-units.cjs`, e `--no-threat-model` ao segundo.

**`impeccable`.** O programa `scripts/impeccable` não é instalado: não tente rodá-lo nem instalá-lo. Leia direto o `PRODUCT.md` e o `DESIGN.md` e siga as referências da skill. Onde elas pedirem o programa para sortear ideias, proponha você 2 ou 3 caminhos. Para conferir o resultado, use o navegador que o seu programa tiver; sem nenhum, diga que não viu a tela pronta. Os modos `live` e `generate` não funcionam.

**`copywriting`, `seo-audit` e `cro`.** Antes de perguntar, leia o `PRODUCT.md` e os PRDs, se existirem. Não invente números, depoimentos nem resultados.
