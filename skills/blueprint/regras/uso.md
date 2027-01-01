# Quando usar cada skill

Antes de começar um pedido, veja em que caso ele se encaixa e carregue as skills indicadas, mesmo que o usuário não as cite. "Pode começar" ou "pode corrigir" não dispensa esta regra. Diga em uma linha quais vai usar.
Ignore as que não estão instaladas. Se o usuário pedir outro caminho, siga o pedido dele.

## Tamanho do pedido

| Pedido | O que fazer |
|---|---|
| **Pequeno:** texto, estilo, link ou erro de causa clara, sem mexer em pagamento, login, permissões ou dados | Só `ponytail`. Sem documento |
| **Importante:** mexe em pagamento, login, permissões, banco de dados, integração ou arquitetura | TDD curto com a `technical-design-doc-creator` e espere a aprovação antes de programar |
| **Função grande:** nova ou refeita, com várias partes ou tarefas | `onp-spec-driven`, na ordem abaixo. O TDD dela basta: não faça outro. Sem ela, trate como importante |

Um levantamento com vários problemas não é um pedido só: separe por tamanho e resolva um de cada vez.
Se houver uma falha que já pode ser explorada no ar, diga primeiro como contê-la hoje. O TDD, nesse caso, pode ter meia página.

## Em cada momento

| Momento | Skill |
|---|---|
| Escrever, corrigir ou revisar código | `ponytail` |
| Definir o que será entregue, ou combinar com o cliente | `tlc-prd` |
| Há decisões em aberto no plano | `grilling` |
| Comparar caminhos técnicos ainda não decididos | `create-rfc` |
| Uma decisão de arquitetura foi tomada | `create-adr` |
| Desenhar telas antes de programar | `stitch-generate-design` |
| Criar ou alterar telas no código | `impeccable` |
| Terminou de mexer em pagamento, login, permissões, dados pessoais ou entrada vinda da internet | `security-audit`, só nas mudanças, antes do commit. A auditoria completa, só se o usuário pedir |
| Escrever página de vendas ou divulgação | `copywriting` |
| Melhorar a presença no Google | `seo-audit` |
| Melhorar a conversão de uma página ou formulário | `cro` |

## Ordem da `onp-spec-driven`

`onp-spec` é o comando descrito na skill. Não pule passos nem escreva à mão os arquivos que ele gera.

1. `onp-spec new <função>`, com `--grande` se ela tiver várias partes, mudar o banco ou exigir decisão de arquitetura.
2. Preencha a `spec.md` e a `tasks.md`, com `Refs:` e `Arquivos:` em cada tarefa, e mostre ao usuário.
3. `onp-spec scaffold <função>`, para criar os testes.
4. `onp-spec plano <função>`, **sempre, antes de programar**. Criar a spec e as tarefas não cria o plano. Use `--sequencial` se as tarefas forem feitas uma de cada vez.
5. Confira se `plano-execucao.md` existe, mostre-o e espere a aprovação. Com várias funções, faça o plano de cada uma quando ela for começar.
6. Programe seguindo o plano. `onp-spec executar` abre outras sessões e faz commits: use só se o usuário autorizar.
7. `onp-spec verify <função>` e `onp-spec audit --ci` antes de dizer que terminou.

Não crie planos para funções já concluídas.
