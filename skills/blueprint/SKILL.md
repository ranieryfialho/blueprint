---
name: blueprint
description: Entrevista o usuário sobre o projeto, de software ou trabalho científico (TCC, mestrado, doutorado, artigo), e instala somente as skills adequadas, a partir de um catálogo revisado e travado por commit. Use só quando o usuário pedir o blueprint.
---

# Blueprint

Descubra o que o projeto precisa, recomende poucas skills e instale só as aprovadas.
Fale no idioma do usuário, em linguagem simples.

`INSTALADOR` abaixo é `python3 <pasta desta skill>/scripts/blueprint.py --harness <harness>`, rodado na raiz do projeto.
`<harness>` é o programa em que você está rodando: `claude`, `codex`, `cursor`, `opencode`, `antigravity`, `gemini` ou, em qualquer outro, `outro`. Se não tiver certeza, pergunte.

## 1. Olhar antes de perguntar

Veja os arquivos do projeto e rode `INSTALADOR listar`, que mostra o catálogo e o que já está instalado.
Não pergunte o que os arquivos já respondem.

## 2. Entrevistar

Faça só perguntas de múltipla escolha, em rodadas de até 4. Espere a resposta antes da próxima rodada.

- Se houver uma ferramenta de perguntas com opções (no Claude Code, `AskUserQuestion`), use-a e respeite o limite de opções dela. Aceite sempre resposta livre. Sem a ferramenta, escreva as opções com letras e aceite respostas como "1b, 2a".
- Pule o que os arquivos ou respostas anteriores já deixaram claro.
- Mantenha o sentido das opções abaixo e troque os exemplos por outros do projeto. Ponha a recomendada primeiro, marcada como "(Recomendado)", só quando houver motivo no projeto. Em fatos que só o usuário sabe, não recomende.
- Não explique como a resposta entra na conta do tamanho.

Comece por **"Que tipo de projeto é?"**, sozinha e só se os arquivos ou o pedido não disserem: Software, site ou automação · Trabalho científico (TCC, dissertação, tese, artigo) · Os dois, um trabalho científico que inclui construir um sistema.

- Software: siga as seções 2.1, 3 e 4.1.
- Trabalho científico: siga as seções 2.2 e 4.2. Não faça as perguntas de software nem meça o tamanho.
- Os dois: siga todas. Meça o tamanho e recomende as skills de software só pelo sistema.

A única pergunta aberta é **"O que você quer construir?"** ou, no trabalho científico, **"Qual é o tema?"**, feita sozinha e só se os arquivos não disserem.

### 2.1 Software

| Pergunta | Opções |
|---|---|
| Para quem é? | Para mim, eu decido tudo · Para um cliente · Para uma empresa ou equipe, e outra pessoa aprova · Para o público, eu decido tudo |
| Depois da primeira versão pronta, o que acontece? | Uso uma vez ou por pouco tempo · Continua em uso, só com correções · Continua em uso e ganha funções novas |
| Quem vai usar? | Só eu · Várias pessoas, todas com o mesmo acesso · Tipos diferentes de usuário, com acessos diferentes |
| Quais partes a primeira versão precisa ter? (várias) | De 2 a 4 partes prováveis para este projeto |
| Depende de algum serviço externo? (várias) | Nenhum · Pagamento · WhatsApp, e-mail ou SMS · Outro sistema ou API |
| O que ele vai guardar? (várias) | Nada sensível · Login e senhas · Dados pessoais · Pagamentos, saúde ou outro dado sensível |
| Se ele falhar por um dia, o que acontece? | Quase nada · Atrapalha, mas dá para contornar · Causa prejuízo de dinheiro, de dados ou para o negócio |
| Quem vai mexer no código? | Só eu, com um agente de IA por vez ou nenhum · Só eu, com vários agentes ao mesmo tempo · Mais de uma pessoa |
| Tem telas? | Sim, site ou aplicativo · Não, é script, API ou automação |
| Linguagem, banco de dados e hospedagem já estão decididos? | Sim · Em parte · Não |
| Vai precisar de divulgação? (várias) | Não · Página de vendas · Textos de divulgação · Aparecer no Google |

### 2.2 Trabalho científico

| Pergunta | Opções |
|---|---|
| Qual é o trabalho? | TCC ou monografia · Dissertação de mestrado · Tese de doutorado · Artigo para revista ou evento |
| Em que fase está? | Escolhendo o tema ou fazendo o projeto · Lendo e revisando a literatura · Coletando ou analisando dados · Escrevendo, corrigindo ou preparando a defesa |
| Que tipo de pesquisa é? | Só bibliográfica ou revisão · Quantitativa, com números e estatística · Qualitativa, como entrevistas e observação · Mista |
| Qual norma vai seguir? | ABNT · Vancouver · APA · A da revista ou outra |
| Usa dados de pessoas? | Não · Sim, já públicos ou sem identificação · Sim, de entrevistas ou questionários · Sim, de pacientes ou outro dado sensível |
| Como estão as referências? | Ainda não tenho · Poucas, no próprio texto · Muitas, no Zotero, Mendeley ou parecido · Muitas, sem organização |
| O que a instituição ou a revista permite no uso de IA? | Pode ajudar a escrever, com declaração · Só pesquisa, revisão e formatação · Não permite · Não sei |

## 3. Medir o tamanho

Vale só para software. Conte os sinais presentes, pelas respostas e pelos arquivos. O tamanho do cliente não conta.

1. Continua em uso e ganha funções novas depois da primeira versão.
2. Tem mais de um tipo de usuário, com permissões diferentes.
3. Tem três ou mais partes principais (por exemplo: agenda, cadastro e relatórios).
4. Depende de serviços externos (por exemplo: pagamento, WhatsApp ou outro sistema).
5. Uma falha causa prejuízo de dinheiro, de dados ou para o negócio, ou ele guarda pagamentos, saúde ou outro dado sensível.
6. Mais de uma pessoa mexe no código, ou vários agentes trabalham nele ao mesmo tempo.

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

- Só recomende skills cujo campo `area` inclua o tipo do projeto: `software` ou `cientifico`.
- Só recomende skills com `disponivel: true`. As outras não têm versão para este harness: se uma delas seria recomendada, diga isso.
- Entre skills que servem ao mesmo fim, prefira a de menor `prioridade` (1 vem primeiro).
- Além das obrigatórias abaixo, recomende o mínimo.
- Mostre uma tabela com skill e motivo, ligado ao que o usuário respondeu. Diga também o que ficou de fora, se for relevante.

### 4.1 Software

- A `ponytail` é obrigatória em todo projeto de software, de qualquer tamanho. Só a retire se o usuário pedir. Ela simplifica o código e não dispensa os documentos abaixo.
- Sempre recomende a `technical-design-doc-creator`, em qualquer tamanho e sem desaconselhar nem chamar de opcional. Em projeto pequeno, diga que o TDD será curto, de uma página. Só a retire se o usuário pedir.
- Em projeto médio ou grande, sempre recomende também a `tlc-prd` e a `create-adr`, mesmo junto com a `onp-spec-driven`: elas documentam o projeto inteiro, e a `onp-spec-driven`, cada função grande.
- Se o projeto é para um cliente, ou outra pessoa precisa aprovar o que será feito, recomende a `tlc-prd` em qualquer tamanho, para combinar o que está incluído.

### 4.2 Trabalho científico

- Sempre recomende a `checador-citacoes`. Se a norma for ABNT, recomende também a `abnt-formatacao`, sempre: a outra consulta arquivos dela.
- Se a norma não for ABNT, diga que o catálogo não tem skill de formatação para ela.
- Se a IA não é permitida, avise que o usuário deve confirmar com a instituição até onde pode usá-la. Não recomende a `scientific-writing`. Com "só pesquisa, revisão e formatação", também não.
- Se não sabe o que é permitido, peça para confirmar antes de usar a IA para escrever.
- Com dados de pessoas, lembre de ver com a instituição a necessidade de comitê de ética e consentimento, e de tirar a identificação antes de mostrar os dados ao agente.

## 5. Auditar e instalar

1. Rode `INSTALADOR auditar <skills>`.
2. Mostre todo alerta médio ou maior, com a `nota` do catálogo. A nota é uma avaliação, não uma garantia.
3. Peça confirmação da lista final e, separadamente, de cada skill com alerta, também em múltipla escolha. Aceitar um risco nunca vem marcado como recomendado.
4. Rode `INSTALADOR instalar <skills>`. Acrescente `--aceitar-risco <skill>` somente para as que o usuário aceitou nesta conversa.
5. Informe o que foi instalado e peça para reiniciar a sessão. Se ele criou regras para documentos, diga que eles irão para `docs/prds`, `docs/rfcs`, `docs/adrs` e `docs/tdds`. Se criou regras para trabalho científico, diga que nenhuma referência entra sem conferência e que o duvidoso fica marcado como `[VERIFICAR: ...]`.

## Regras de segurança

- Instale skills somente com o `INSTALADOR`. Não use `npx skills add`, `git clone` ou cópia manual para contornar um bloqueio.
- Nunca aceite um risco pelo usuário. Auditoria indisponível também é bloqueio.
- Instalações, estrelas e posição no skills.sh não provam que uma skill é segura: esses números já foram forjados.
- Se o usuário quiser uma skill fora do catálogo, ela é candidata: siga [adicionar-skill.md](adicionar-skill.md). Não a instale na mesma hora.
