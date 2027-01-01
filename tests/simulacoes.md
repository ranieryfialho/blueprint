# Simulações

Os testes de `test_blueprint.py` conferem o instalador. Estas simulações conferem outra coisa: se um agente de verdade segue as regras da blueprint quando alguém pede uma função. São feitas à mão, porque gastam tokens e o resultado varia de uma vez para outra.

Repita quando mudar as regras, os ajustes ou a `onp-spec-driven`. Use um modelo barato: se ele segue as regras, os mais fortes tendem a seguir também.

## Resultados

| Data | Blueprint | Programa e modelo | Roteiro | Resultado |
|---|---|---|---|---|
| 01/01/2027 | `db80230` (v1.0.0 e um ajuste no README) | Claude Code, Haiku 5.5, esforço médio | Lista de compras | Chegou ao fim seguindo a ordem das regras, com quatro desvios |

### 01/01/2027

**Passou:** não programou antes dos documentos, criou PRD, RFC, ADR e TDD nessa ordem, perguntou como executar antes de gerar o plano, esperou as aprovações e não fez commit. No fim, 14 testes passando, 13 de 13 critérios provados e auditoria sem avisos. Com um cálculo quebrado de propósito em uma cópia, 2 testes falharam, como deveriam.

**Desvios:**

| O que aconteceu | O que foi feito |
|---|---|
| Rodou o `verify` só depois da primeira tarefa e no final | Regra reforçada em `db5d2cb` |
| O TDD e a spec continuaram como rascunho depois de aprovados | Regra criada em `db5d2cb` |
| O PRD foi gravado como "confirmado": o usuário tinha confirmado o conteúdo na conversa, mas não o arquivo pronto | Coberto pela mesma regra |
| Fez a revisão de impacto antes de perguntar como executar | Nada: a ordem certa já está nos ajustes, e a auditoria não foi afetada |

As regras de `db5d2cb` ainda não passaram por uma nova simulação.

## Ainda não simulado

- a entrevista do `/blueprint`: as skills foram instaladas direto pelo script;
- pedidos pequenos e importantes, que seguem outro caminho nas regras;
- tarefas em paralelo;
- telas, com a `impeccable` e o Stitch;
- Codex e os outros programas;
- Windows.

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

Responda como um usuário comum. **Não lembre o agente de nenhuma regra:** é isso que está sendo testado.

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
