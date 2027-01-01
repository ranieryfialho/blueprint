# Documentos do projeto

Salve cada documento na pasta indicada, a partir da raiz do projeto. Esta regra vale no lugar do local padrão de cada skill. Crie a pasta se ela não existir.

| Documento | Pasta | Skill |
|---|---|---|
| PRD | `docs/prds/` | `tlc-prd` |
| RFC | `docs/rfcs/` | `create-rfc` |
| ADR | `docs/adrs/` | `create-adr` |
| TDD | `docs/tdds/` | `technical-design-doc-creator` |

- Nome do arquivo: `NNN-titulo-curto.md`, com o próximo número livre da pasta, começando em `001`.
- **Todo documento sai completo**, no modelo e com a lista de verificação da própria skill. Não encurte, não junte nem omita seções e campos, mesmo em projeto pequeno ou de uma pessoa só. Campo ou seção sem o que dizer fica no documento com "não se aplica" e o motivo. No TDD, as seções obrigatórias e as críticas da skill (segurança, testes, monitoramento e como voltar atrás) entram sempre; só as opcionais variam com o tamanho do projeto. No ADR, use o formato MADR. A `tlc-prd` é a exceção ao "não se aplica": o modelo dela manda omitir a seção que não tem conteúdo.
- Antes de pedir aprovação, confira o documento item por item na lista de verificação da skill e complete o que faltar.
- A `ponytail` vale para o código. Ela não encurta documentos.
- Grave o documento como arquivo, mesmo que a skill só o mostre na conversa ou ofereça publicar em outro lugar.
- Ordem, quando houver mais de um: PRD (o que e por quê), RFC (comparar caminhos), ADR (decisão tomada), TDD (como construir). Faça só os necessários e ligue cada um aos anteriores.
- Não altere a decisão de um ADR aceito. Se ela mudar, crie um novo e marque no antigo qual o substitui.
- Os documentos do projeto inteiro vêm antes dos de qualquer função, e os de uma função não os substituem. `docs/tdds/` guarda o TDD do projeto e o de cada mudança importante: diga no título de qual se trata e ligue o da mudança ao do projeto. Os arquivos que a `onp-spec-driven` cria para cada função (`prd.md`, `adr.md`, `design.md` e outros) ficam na pasta dela: ela os exige e bloqueia a execução se faltarem. Neles, cite os documentos do projeto em vez de copiar o conteúdo.
- Não mova documentos que já existam em outro lugar sem perguntar.
