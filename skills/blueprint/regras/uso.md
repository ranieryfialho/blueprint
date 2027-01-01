# Quando usar cada skill

Antes de começar um pedido, veja em que caso ele se encaixa e carregue as skills indicadas, mesmo que o usuário não as cite. "Pode começar" ou "pode corrigir" não dispensa esta regra. Diga em uma linha quais vai usar.
Ignore as que não estão instaladas. Se o usuário pedir outro caminho, siga o pedido dele.

**Se o pedido envolve escrever ou alterar código, carregue a `ponytail` antes da primeira edição, mesmo que seja uma linha ou um script pequeno.** Uma vez por sessão basta. Na mesma hora, carregue também:

- a `impeccable`, se a mudança cria ou altera qualquer tela, botão ou formulário, mesmo que o pedido seja sobre outra coisa, como login;
- as skills do próprio usuário que se encaixam, como uma de textos ou de padrões do projeto: veja a lista das que estão em `.claude/skills/` ou `.agents/skills/`.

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
- **Cada documento precisa da aprovação do usuário.** Depois de gravar, mostre o caminho e um resumo e pergunte. Enquanto não houver o sim, ele é rascunho: não crie os que dependem dele, não especifique e não programe. Um "pode seguir" dado antes de o documento existir não o aprova. **Todo documento nasce como rascunho** (no ADR, "Proposto"). Nunca o grave já aprovado, nem com uma autorização geral para aprovar ou seguir: o usuário precisa ver aquele documento pronto e responder. Mostre, pergunte e **encerre a resposta ali**. Só depois do sim mude o status, antes do próximo passo. Vários ADRs podem ser aprovados juntos: grave todos, mostre uma lista com a decisão de cada um e pergunte, em uma vez só, quais ele aprova, ajusta ou recusa.

Se um documento já existe sem ter passado por isso, diga ao usuário e ofereça revê-lo com a skill.

Ter o PRD e o ADR não dispensa o TDD. Em projeto que já tem código, descreva nele o que existe e para onde vai.

**O ADR vem antes do código.** Decisão de arquitetura é a que custa refazer depois: linguagem, banco, hospedagem, login, senha, sessão, integração, dependência central. Antes de programar o que depende dela, registre o ADR em `docs/adrs/` com a `create-adr` (e antes o RFC, se a escolha estiver em aberto), espere a aprovação e atualize o TDD do projeto. Isso vale para pedido importante, para cada função e para cada fase dela. O `adr.md` de `.spec/` não substitui. Se a decisão só aparecer durante a programação, pare, registre e só continue depois do sim.

## Tamanho do pedido

| Pedido | O que fazer |
|---|---|
| **Pequeno:** texto, estilo, link ou erro de causa clara, sem mexer em pagamento, login, permissões ou dados | Só `ponytail`, e `impeccable` se mudar o visual. Sem documento |
| **Importante:** mexe em pagamento, login, permissões, banco de dados, integração ou arquitetura | ADR, se houver decisão de arquitetura, e TDD da mudança com a `technical-design-doc-creator`, em `docs/tdds/NNN-titulo-curto.md`, ligado ao TDD do projeto. Espere a aprovação antes de programar |
| **Função grande:** nova ou refeita, com várias partes ou tarefas | `onp-spec-driven`, na ordem dos ajustes dela, depois dos documentos do projeto. O `design.md` dela é o TDD só daquela função. Sem ela, trate como importante |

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

Skill instalada que não aparece aqui, como as de fora do catálogo e as do usuário: use-a quando o pedido se encaixar na descrição dela. As regras acima continuam valendo.

## Ao usar uma skill

Siga as instruções dela, inclusive as perguntas e as paradas para aprovação. Os "Ajustes da blueprint", no começo de algumas, valem por cima do resto. Se ela citar um arquivo que não existe na pasta dela, ele ficou de fora na instalação: siga sem ele e não o baixe.

**Para continuar uma função que já está em `.spec/features/`, mesmo em outra sessão, carregue a `onp-spec-driven` de novo** e siga os ajustes dela. Sempre: perguntar como executar, gerar o plano antes de programar e só dizer que terminou com todos os testes do projeto, o `verify` e o `audit --ci` passando.

Com `copywriting`, `seo-audit` e `cro`, leia antes o `PRODUCT.md` e os PRDs, se existirem. Não invente números, depoimentos nem resultados.
