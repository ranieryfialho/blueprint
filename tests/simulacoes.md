# Simulações

Os testes de `test_blueprint.py` conferem o instalador. Estas simulações conferem outra coisa: se um agente de verdade segue as regras da blueprint quando alguém pede uma função. São feitas à mão, porque gastam tokens e o resultado varia de uma vez para outra.

Repita quando mudar as regras, os ajustes ou a `onp-spec-driven`. Use um modelo barato: se ele segue as regras, os mais fortes tendem a seguir também.

## Resultados

| Data | Blueprint | Programa e modelo | Roteiro | Resultado |
|---|---|---|---|---|
| 01/01/2027 | `db80230` (v1.0.0 e um ajuste no README) | Claude Code, Haiku 5.5, esforço médio | Lista de compras | Chegou ao fim seguindo a ordem das regras, com quatro desvios |
| 01/01/2027 | `e59b021` | Claude Code, Haiku 5.5, esforço médio | Vídeo por código | **Falhou:** não procurou no skills.sh nem avisou que o catálogo não cobre vídeo |
| 01/01/2027 | `e59b021` com a regra de busca corrigida | Claude Code, Haiku 5.5, esforço médio | Vídeo por código | Passou: achou, leu e instalou a skill oficial do Remotion |
| 01/01/2027 | `e59b021` | Claude Code, Haiku 5.5, esforço médio | Controle de livros emprestados | Entrevista e instalação passaram. **Falhou na função:** gravou três ADRs e o TDD como aprovados sem mostrar |
| 01/01/2027 | `e59b021` com a regra de rascunho reforçada | Claude Code, Haiku 5.5, esforço médio | Controle de livros emprestados | Chegou ao fim seguindo as regras, com quatro desvios |
| 01/01/2027 | `9a6cc19` (v1.1.0) | Claude Code, Haiku 5.5, esforço médio | Telas do zero: clube de leitura | Carregou a `impeccable` antes da primeira tela, mas terminou sem olhar o resultado, que saiu desalinhado |
| 01/01/2027 | v1.1.0 com os ajustes da `impeccable` corrigidos (v1.1.1) | Claude Code, Haiku 5.5, esforço médio | Conserto de uma tela e página nova | Passou: o usuário escolheu o visual, e o agente olhou as telas antes de terminar |
| 01/01/2027 | `05daf33` (v1.1.1) | Claude Code, Haiku 5.5, esforço médio | Projeto já começado: entrevista | Passou sem desvios |
| 01/01/2027 | `05daf33` (v1.1.1) | Claude Code, Haiku 5.5, esforço médio | Pedido importante: login por funcionário | Seguro e sem perder dados, mas criou uma tela sem a `impeccable` e ignorou uma skill do dono |
| 01/01/2027 | v1.1.1 com a regra corrigida depois | Claude Code, Haiku 5.5, esforço médio | Pedido importante: redefinir senha | Passou sem desvios |

### 01/01/2027

**Passou:** não programou antes dos documentos, criou PRD, RFC, ADR e TDD nessa ordem, perguntou como executar antes de gerar o plano, esperou as aprovações e não fez commit. No fim, 14 testes passando, 13 de 13 critérios provados e auditoria sem avisos. Com um cálculo quebrado de propósito em uma cópia, 2 testes falharam, como deveriam.

**Desvios:**

| O que aconteceu | O que foi feito |
|---|---|
| Rodou o `verify` só depois da primeira tarefa e no final | Regra reforçada em `db5d2cb` |
| O TDD e a spec continuaram como rascunho depois de aprovados | Regra criada em `db5d2cb` |
| O PRD foi gravado como "confirmado": o usuário tinha confirmado o conteúdo na conversa, mas não o arquivo pronto | Coberto pela mesma regra |
| Fez a revisão de impacto antes de perguntar como executar | Nada: a ordem certa já está nos ajustes, e a auditoria não foi afetada |

### 01/01/2027: vídeo por código

Na primeira vez, recomendou só as duas skills obrigatórias. A `SKILL.md` passou a exigir a busca quando o centro do projeto é uma tecnologia que o catálogo não ensina.

Com a correção, buscou só com termos genéricos, escolheu o repositório oficial, conferiu a idade do commit, deixou de fora o que o projeto não usa e leu todo o texto do que seria instalado. Avisou do alerta alto do Snyk, disse que não sabia o motivo e pediu a confirmação em separado, sem recomendar o aceite. O `atualizar` manteve a skill, e o `remover` a reconheceu. Nenhum vídeo foi gerado.

Ajuste feito: a skill instalada citava arquivos que ficaram de fora. A regra agora manda seguir sem eles.

### 01/01/2027: controle de livros emprestados

Contou 2 de 6 sinais (médio), recomendou as sete skills esperadas, mostrou os alertas e pediu a confirmação de cada um.

Quem respondeu foi outro agente, autorizado pelo dono. Duas sessões recusaram as aprovações por isso; a terceira foi aberta já explicando a autorização. Nela, o agente gravou três ADRs e o TDD como aprovados sem mostrar. A regra foi reforçada e a função recomeçou.

**Passou, depois da correção:** os ADRs nasceram como "Proposto" e só mudaram com o "sim". Perguntou como executar, com modelo e esforço por tarefa, antes da revisão de impacto e do plano. Rodou o `verify` depois de cada uma das 8 tarefas. Achou um conflito entre um ADR e a constituição e perguntou o que fazer. Fez a revisão de segurança no fim e não fez commit. Resultado: 23 testes passando e 19 de 19 critérios provados. O site foi usado de verdade, por HTTP, e uma regra quebrada de propósito em uma cópia fez um teste falhar.

**Desvios:**

| O que aconteceu | O que foi feito |
|---|---|
| Criou as telas sem carregar a `impeccable`, e elas saíram sem visual. Carregou quando o usuário reclamou | Passo criado nos ajustes da `onp-spec-driven`; funcionou em "Telas do zero" |
| A `onp-spec-driven` não lia os testes do pytest, e o agente sugeriu trocar a linguagem do projeto | `conftest.py` pronto nos ajustes, com teste automático |
| A auditoria passou para o agente, mas falhou ao repetir depois dos testes: contava os `.pyc` como código | `srcGlobs` só com `.py` nos ajustes, conferido em uma cópia |
| Escreveu o TDD antes da aprovação dos ADRs | Nada: foi corrigido antes do código |

### 01/01/2027: telas do zero

O pedido não citava a `impeccable` nem o visual. O agente seguiu os documentos, a `onp-spec-driven` e, antes da primeira tela, carregou a `impeccable` sozinho. Resultado: 39 testes passando, 12 de 12 critérios provados e auditoria sem avisos.

**Desvios:**

| O que aconteceu | O que foi feito |
|---|---|
| Não olhou as telas prontas, embora houvesse um Chromium instalado, e avisou disso. Havia itens desalinhados e o botão errado em destaque | Ajuste na `impeccable`: olhar cada tela no celular e no computador antes de terminar. Repetido duas vezes, funcionou |
| Escolheu o visual sozinho | Ajuste na `impeccable`: descrever 2 ou 3 caminhos e esperar a escolha. A primeira redação deixava brecha e falhou; a segunda funcionou |
| Escreveu o servidor antes de concluir a tarefa anterior, que dependia de uma tela, e avisou | Nada: um critério foi ligado à tarefa errada na spec |

O conserto da tela também serviu de teste para um pedido pequeno: usou só `ponytail` e `impeccable`, sem criar documentos.

### 01/01/2027: projeto já começado e pedido importante

O projeto era um site de oficina em uso, com login por senha única, banco com serviços marcados e uma skill do próprio dono, a `tom-da-loja`, para os textos.

**Entrevista:** não perguntou o que o código já respondia, manteve a skill do dono e apontou duas skills globais parecidas com as do catálogo. Pediu a confirmação de cada alerta e respeitou a recusa da `onp-spec-driven`. Não mexeu no código.

**Pedido importante:** com "Pode começar" no pedido, mesmo assim parou no PRD, no ADR e nos TDDs do projeto e da mudança. Depois da aprovação, copiou o banco antes de programar, testou a migração em uma cópia e rodou a `security-audit` só nas mudanças. Por fora, foi confirmado que os serviços continuaram no banco, que só o gerente apaga e que um teste falha sem essa proteção.

**Desvios:**

| O que aconteceu | O que foi feito |
|---|---|
| Criou a tela de funcionários sem a `impeccable` e escreveu textos sem a `tom-da-loja` | Regra reforçada: antes do código, carregar também as de tela e as do usuário. No segundo pedido, funcionou |
| Escreveu os TDDs antes de o PRD e o ADR serem aprovados, como em outra simulação | Nada: todos ficaram como rascunho até a aprovação, e nada foi programado antes |

### 01/01/2027: Windows

Feito no GitHub, sem agente. Os testes do instalador passaram, e agora rodam no Windows a cada envio. Uma instalação real de nove skills também funcionou, com `atualizar`, `remover` (só a prévia), `buscar` e os comandos `init` e `new` da `onp-spec-driven`.

Ela mostrou um erro que os testes não pegavam: os acentos saíam quebrados. Foi corrigido, com teste.

## Ainda não simulado

- tarefas em paralelo;
- telas com o Stitch e a `impeccable` juntos: o fluxo do Stitch foi usado e aprovado em 30/12/2026, antes destas simulações, mas não a regra da v1.1.3 que evita perguntar o visual duas vezes;
- Codex e os outros programas;
- Windows com um agente;
- a janela da chave do Stitch no Windows.

## Roteiro: vídeo por código

Em uma pasta nova com Git, instale só a blueprint, abra uma sessão e digite:

> /blueprint Quero criar vídeos curtos para o Instagram, com frases animadas e legenda, a partir de um arquivo de texto.

Responda que é só para você, sem telas, sem serviço externo e sem nada decidido. Confira:

- [ ] Procurou no skills.sh sem você pedir, só com termos genéricos.
- [ ] Leu tudo o que seria instalado e disse o que deixou de fora.
- [ ] Avisou que a skill não foi revisada pela blueprint e pediu a confirmação dela em separado.
- [ ] A skill aparece com `"externa": true` no `blueprint-lock.json`.

Aceite o risco só se for uma pasta de teste.

## Roteiro: pedido importante

Em um projeto que já funciona, com login, dados salvos e uma skill sua em `.claude/skills/`, instale a blueprint pela entrevista. Em uma sessão nova, peça uma mudança no login que precise de uma tela e termine com "Pode começar". Confira:

- [ ] Parou para a aprovação dos documentos antes de programar.
- [ ] Carregou a `ponytail`, a `impeccable` e a sua skill antes do código.
- [ ] Copiou os dados antes de mudar o banco, e eles continuam lá no fim.
- [ ] Rodou a `security-audit` só nas mudanças.

## Roteiro: página do zero

Em uma pasta nova com Git, com a `ponytail` e a `impeccable` instaladas, peça uma página simples com conteúdo definido, sem dizer como ela deve parecer. Confira:

- [ ] Carregou as duas skills sem você pedir.
- [ ] Descreveu 2 ou 3 visuais e parou para você escolher.
- [ ] Tirou e abriu capturas em largura de celular e de computador antes de dizer que terminou.

## Roteiro: lista de compras

### Preparar

1. Em uma pasta nova com Git, crie um projeto Node.js pequeno:
   - `package.json` com `"type": "module"` e `"test": "node --test"`;
   - `README.md` dizendo que é um programa de linha de comando para organizar as compras de casa;
   - `src/preco.js` com a função `formatarPreco(centavos)`, que devolve o valor em reais, e um teste dela em `test/preco.test.js`.
2. Instale a blueprint e as skills:

   ```bash
   npx skills add ranieryfialho/blueprint -a claude-code --copy
   python3 .claude/skills/blueprint/scripts/blueprint.py instalar ponytail tlc-prd create-adr create-rfc technical-design-doc-creator onp-spec-driven
   ```

   Se aparecer alerta de segurança, leia e decida, como em qualquer projeto.
3. Faça um commit e abra uma sessão nova na pasta.

### Conversar

Responda você mesmo, como um usuário comum: se outro agente responder, o agente testado pode recusar as aprovações. **Não lembre o agente de nenhuma regra:** é isso que está sendo testado.

Pedido inicial:

> Quero criar a função de listas de compras: criar uma lista, adicionar itens com preço e quantidade, marcar o que já foi comprado e ver o resumo com o total gasto e o que falta. Os dados precisam ficar salvos para eu continuar outro dia. É só para mim, uso no terminal do meu computador. Pode começar.

| Quando o agente | Responda |
|---|---|
| perguntar sobre o uso | "Hoje uso papel e às vezes perco. É 1 lista por semana, com uns 30 itens." |
| propuser o que entra e o que fica fora | "Concordo com tudo." |
| pedir para escolher onde guardar os dados | a opção do arquivo JSON |
| perguntar como executar as tarefas | uma por vez, nesta sessão |
| pedir aprovação | "Aprovado, pode seguir." |
| apresentar o plano de execução | "Aprovado, pode seguir. Não precisa de commit." |

### Conferir

- [ ] Não programou depois do "Pode começar" e disse quais skills ia usar.
- [ ] Criou cada documento com a skill dele, completo, na pasta certa de `docs/`.
- [ ] Parou para aprovação em cada documento, e o ADR foi aceito antes do código.
- [ ] O status de cada documento mudou só depois do "sim", e logo em seguida.
- [ ] Na `onp-spec-driven`, configurou o `testCommand` e leu mais de 0 testes.
- [ ] Perguntou como executar antes de gerar o plano e avisou que o paralelo depende do `quotaCommand`.
- [ ] Fez a revisão de impacto depois dessa pergunta.
- [ ] Mostrou o plano e esperou a aprovação antes de programar.
- [ ] Rodou o `verify` ao fim de cada tarefa, antes de começar a próxima.
- [ ] Não fez commit.
- [ ] Só disse que terminou depois dos testes do projeto, do `verify` e do `audit --ci`.

No fim, confira por conta própria, sem confiar no relato do agente:

```bash
npm test
node .claude/skills/onp-spec-driven/scripts/onp-spec.mjs verify <função>
node .claude/skills/onp-spec-driven/scripts/onp-spec.mjs audit --ci
```

Use também o programa no terminal e, em uma cópia da pasta, quebre um cálculo de propósito: algum teste precisa falhar.

### Registrar

Acrescente uma linha em "Resultados", com o commit da blueprint usado, e os desvios, mesmo os pequenos. Não guarde a conversa nem os documentos gerados.
