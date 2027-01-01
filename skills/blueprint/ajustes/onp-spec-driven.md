Os documentos do projeto, em `docs/`, vêm antes. `onp-spec` é o comando descrito na skill. Não escreva à mão os arquivos que ele gera.

1. Se não existir `.spec/constituicao.md`, rode `onp-spec init`. Confira o `onpspec.config.json`, mesmo que ele já existisse: com a configuração errada, a skill lê 0 testes. O `testCommand` precisa chamar o programa de testes pelo nome (com `npm test`, ela não o reconhece e cria o teste no formato errado):

   | Projeto usa | `testCommand` | `reporter` | `reporterOutputFile` |
   |---|---|---|---|
   | `node --test` | `node --test --test-reporter=tap` | `tap` | não use |
   | Vitest | `npx vitest run --reporter=json --outputFile=.spec/verification/raw.json` | `vitest-json` | `.spec/verification/raw.json` |
   | Jest | `npx jest --json --outputFile=.spec/verification/raw.json` | `jest-json` | `.spec/verification/raw.json` |
   | pytest | `.venv/bin/python -m pytest -q` (o Python do projeto; no Windows, `.venv\Scripts\python`) | `tap` | não use |
   | Outra linguagem | um comando que mostre cada teste em TAP, com `@spec:AC-xxx` no título | `tap` | não use |

   **Não troque a linguagem do projeto para agradar esta skill.** Se não houver como gerar TAP, use `exitcode`, que só prova a suíte inteira, e avise o usuário disso.

   Com pytest, acrescente isto ao `tests/conftest.py`. Sem ele, a skill lê 0 testes. A primeira linha da docstring de cada teste precisa ter a marca `@spec:AC-xxx`. Importe o código do projeto dentro da fixture ou do teste: um import que falha no topo do arquivo também resulta em 0 testes. Em `srcGlobs`, use `pasta/**/*.py`, para os `.pyc` não contarem como código, e troque o `src/**/*.js` da constituição pela pasta do projeto.

   ```python
   # Mostra cada teste em TAP, com a primeira linha da docstring: é assim que a onp-spec lê o resultado.
   def pytest_itemcollected(item):
       doc = (getattr(getattr(item, "obj", None), "__doc__", None) or "").strip()
       item.user_properties.append(("titulo", doc.splitlines()[0] if doc else item.name))


   def pytest_terminal_summary(terminalreporter):
       n = 0
       for relatos in list(terminalreporter.stats.values()):
           for r in relatos:
               titulo = dict(getattr(r, "user_properties", [])).get("titulo")
               if titulo and (r.when == "call" or not r.passed):
                   n += 1
                   sinal = "not ok" if r.failed else "ok"
                   terminalreporter.write_line(f"{sinal} {n} - {titulo}{' # SKIP' if r.skipped else ''}")
   ```
2. `onp-spec new <função>`, com `--grande` se ela tiver várias partes, mudar o banco ou exigir decisão de arquitetura. Com `--grande`, passe também `--cliente "o pedido do usuário, com as palavras dele"`: sem isso, a auditoria fica bloqueada.
3. Tire as dúvidas de produto com o usuário e preencha todos os documentos criados. Neles, cite os documentos de `docs/` em vez de repetir o conteúdo. Em `tasks.md`, ponha `Refs:` e `Arquivos:` em cada tarefa. Mostre um resumo e espere a aprovação. Com o sim, troque já o `status` do `spec.md` de `rascunho` para `pronta`; deixar para o fim invalida a revisão de impacto do passo 5.
   Depois liste as decisões de arquitetura que a função exige, ou diga que não há nenhuma. Cada uma ganha o seu ADR em `docs/adrs/`, aprovado, antes de seguir para o passo 4.
4. `onp-spec scaffold <função>`, para criar os testes. Eles nascem só com um erro proposital: escreva o teste de verdade de cada critério, mantendo a marca `@spec:AC-xxx`. O `scaffold` só gera `.js` ou Python; em TypeScript, converta o arquivo.
5. **Pergunte ao usuário como executar, antes de gerar o plano.** Use a ferramenta de perguntas e não decida por ele, nem quando ele disse "pode seguir" ou quando só houver uma opção sensata:
   - quais tarefas em paralelo: todas as independentes, algumas (quais) ou nenhuma, uma por vez. Mostre as tarefas, diga quais não compartilham arquivos, qual opção recomenda e o que muda no custo: em paralelo, são várias sessões, em pastas separadas e com commits;
   - o modelo e o esforço **de cada tarefa**. Recomende conforme o peso e o risco dela, entre os que `onp-spec harness` mostrar (mais leve no que é mecânico, mais forte em login, pagamento, banco e arquitetura), e mostre em uma tabela com o motivo, para o usuário aprovar ou trocar. Diga também que, programando nesta sessão, vale o modelo dela: a escolha por tarefa só se aplica quando a tarefa roda em sessão ou subagente próprio.
   O paralelo pelo `onp-spec executar` só funciona com `paralelo.quotaCommand` no `onpspec.config.json`; sem ele, para com "Cota indisponível". Se não estiver configurado, diga isso na própria pergunta: o plano registra o agrupamento, mas você programa nesta sessão, uma tarefa por vez.

   Grave a escolha em `tasks.md`, nas linhas `- Modelo:` e `- Esforço:` de cada tarefa. Gere o plano conforme a resposta: `--paralelizar T-001,T-003`, `--sequencial` ou sem nenhum dos dois para todas as independentes. **Não passe `--modelo` nem `--esforco`**: eles valem para o plano inteiro e ignoram o que está em cada tarefa. Use só se o usuário quiser o mesmo para todas.

   Com `--grande`, faça **agora** a revisão de impacto, depois de gravar o `tasks.md`: `onp-spec impacto <função>` precisa terminar sem pendências. Mudar depois os documentos da função, as tarefas (menos o estado delas), a constituição ou o `onpspec.config.json` invalida a revisão e bloqueia a auditoria: refaça-a.
6. `onp-spec plano <função>`, **sempre, antes de programar**. Nenhum passo anterior cria o plano. Ele aceita documentos vazios sem reclamar, então confira antes se estão preenchidos. Mostre o `plano-execucao.md` e espere a aprovação. Com várias funções, faça o plano de cada uma quando ela for começar.
7. Antes da primeira tarefa, carregue a `ponytail` e, se alguma tarefa cria ou altera telas, também a `impeccable`, se estiverem instaladas: sem ela, a tela sai sem visual nenhum. Programe seguindo o plano; nesta sessão, uma tarefa por vez. Ao fim de cada uma, rode `onp-spec verify <função>` e confira os critérios dela: **não comece a próxima sem isso**, mesmo que a tarefa seja pequena. Os critérios que dependem das próximas ainda falham. Na primeira vez, confira o `N teste(s) lidos`: com 0, corrija a configuração antes de continuar. `onp-spec executar` abre outras sessões e faz commits: use só se o usuário autorizar.
8. Só diga que terminou quando as três coisas passarem:
   - **todos os testes do projeto**, pelo comando que ele já usa (como `npm test`), terminando sem erro. O `verify` e o `audit` aprovam mesmo com outro teste quebrado;
   - `onp-spec verify <função>`, com prova em todos os critérios;
   - `onp-spec audit --ci`.
   Se algo não passar ou não puder rodar, diga o quê e por quê.
