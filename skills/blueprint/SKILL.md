---
name: blueprint
description: Entrevista o usuário sobre o projeto e instala somente as skills adequadas, a partir de um catálogo revisado e travado por commit.
disable-model-invocation: true
---

# Blueprint

Descubra o que o projeto precisa, recomende poucas skills e instale só as aprovadas.
Fale no idioma do usuário, em linguagem simples.

`INSTALADOR` abaixo é `python3 <pasta desta skill>/scripts/blueprint.py`, rodado na raiz do projeto.

## 1. Olhar antes de perguntar

Veja os arquivos do projeto e rode `INSTALADOR listar`, que mostra o catálogo e o que já está instalado.
Não pergunte o que os arquivos já respondem.

## 2. Entrevistar

Pergunte em rodadas curtas, com uma resposta recomendada em cada pergunta. Espere a resposta antes da próxima rodada.
Pule o que já estiver claro. Cubra:

- O que vai ser construído e para quem? É para um cliente, ou outra pessoa precisa aprovar?
- É algo rápido ou vai crescer e ser mantido?
- Quem usa, e o que cada tipo de usuário pode fazer?
- Quais são as partes principais e os serviços externos?
- Quem vai programar?
- Tem telas?
- Guarda dados pessoais, pagamentos ou login?
- A arquitetura já está decidida?
- Vai precisar de página de vendas, textos ou SEO?

## 3. Medir o tamanho

Conte os sinais presentes, pelas respostas e pelos arquivos. O tamanho do cliente não conta.

1. Vai ser mantido e receber funções novas por meses.
2. Tem mais de um tipo de usuário, com permissões diferentes.
3. Tem três ou mais partes principais (por exemplo: agenda, cadastro e relatórios).
4. Depende de serviços externos (por exemplo: pagamento, WhatsApp ou outro sistema).
5. Um erro causa prejuízo sério: dinheiro, dados sensíveis ou operação do negócio.
6. Mais de uma pessoa, ou vários agentes, vão programar.

| Sinais | Tamanho | `onp-spec-driven` |
|---|---|---|
| 0 ou 1 | Pequeno | Não recomende |
| 2 ou 3 | Médio | Recomende |
| 4 ou mais | Grande | Recomende com ênfase |

- Só conte o que foi dito ou está nos arquivos. Se um sinal incerto puder mudar o tamanho, pergunte.
- Use esta conta sempre que o catálogo falar em projeto pequeno, médio ou grande.
- Mostre a conta junto com a recomendação, como "médio: 3 de 6 sinais", dizendo quais. Se o usuário corrigir um sinal, refaça a conta e a lista.

## 4. Recomendar

Escolha pelos campos `usar_quando`, `evitar_quando` e `conflita_com` do catálogo.

- Entre skills que servem ao mesmo fim, prefira a de menor `prioridade` (1 vem primeiro).
- Sempre recomende a `technical-design-doc-creator`, em qualquer tamanho e sem desaconselhar nem chamar de opcional. Em projeto pequeno, diga que o TDD será curto, de uma página. Só a retire se o usuário pedir.
- Em projeto médio ou grande, sempre recomende também a `tlc-prd` e a `create-adr`, mesmo junto com a `onp-spec-driven`: elas documentam o projeto inteiro, e a `onp-spec-driven`, cada função grande.
- Se o projeto é para um cliente, ou outra pessoa precisa aprovar o que será feito, recomende a `tlc-prd` em qualquer tamanho, para combinar o que está incluído.
- Nas demais, recomende o mínimo.
- Mostre uma tabela com skill e motivo, ligado ao que o usuário respondeu. Diga também o que ficou de fora, se for relevante.

## 5. Auditar e instalar

1. Rode `INSTALADOR auditar <skills>`.
2. Mostre todo alerta médio ou maior, com a `nota` do catálogo. A nota é uma avaliação, não uma garantia.
3. Peça confirmação da lista final e, separadamente, de cada skill com alerta.
4. Rode `INSTALADOR instalar <skills>`. Acrescente `--aceitar-risco <skill>` somente para as que o usuário aceitou nesta conversa.
5. Informe o que foi instalado e peça para reiniciar a sessão. Se o instalador criou regras em `.claude/rules/`, diga que os documentos irão para `docs/prds`, `docs/rfcs`, `docs/adrs` e `docs/tdds`.

## Regras de segurança

- Instale skills somente com o `INSTALADOR`. Não use `npx skills add`, `git clone` ou cópia manual para contornar um bloqueio.
- Nunca aceite um risco pelo usuário. Auditoria indisponível também é bloqueio.
- Instalações, estrelas e posição no skills.sh não provam que uma skill é segura: esses números já foram forjados.
- Se o usuário quiser uma skill fora do catálogo, ela é candidata: siga [adicionar-skill.md](adicionar-skill.md). Não a instale na mesma hora.
