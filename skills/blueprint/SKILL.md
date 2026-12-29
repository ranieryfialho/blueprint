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

- O que vai ser construído e para quem?
- É algo rápido ou vai crescer e ser mantido?
- Tem telas?
- Guarda dados pessoais, pagamentos ou login?
- A arquitetura já está decidida?
- Vai precisar de página de vendas, textos ou SEO?

## 3. Recomendar

Escolha pelos campos `usar_quando`, `evitar_quando` e `conflita_com` do catálogo.

- Entre skills que servem ao mesmo fim, prefira a de menor `prioridade` (1 vem primeiro).
- Sempre recomende a `technical-design-doc-creator`. O usuário pode recusar.
- Nas demais, recomende o mínimo.
- Mostre uma tabela com skill e motivo, ligado ao que o usuário respondeu. Diga também o que ficou de fora, se for relevante.

## 4. Auditar e instalar

1. Rode `INSTALADOR auditar <skills>`.
2. Mostre todo alerta médio ou maior, com a `nota` do catálogo. A nota é uma avaliação, não uma garantia.
3. Peça confirmação da lista final e, separadamente, de cada skill com alerta.
4. Rode `INSTALADOR instalar <skills>`. Acrescente `--aceitar-risco <skill>` somente para as que o usuário aceitou nesta conversa.
5. Informe o que foi instalado e peça para reiniciar a sessão.

## Regras de segurança

- Instale skills somente com o `INSTALADOR`. Não use `npx skills add`, `git clone` ou cópia manual para contornar um bloqueio.
- Nunca aceite um risco pelo usuário. Auditoria indisponível também é bloqueio.
- Instalações, estrelas e posição no skills.sh não provam que uma skill é segura: esses números já foram forjados.
- Se o usuário quiser uma skill fora do catálogo, ela é candidata: siga [adicionar-skill.md](adicionar-skill.md). Não a instale na mesma hora.
