# Documentos do projeto

Salve cada documento na pasta indicada, a partir da raiz do projeto. Esta regra vale no lugar do local padrão de cada skill. Crie a pasta se ela não existir.

| Documento | Pasta | Skill |
|---|---|---|
| PRD | `docs/prds/` | `tlc-prd` |
| RFC | `docs/rfcs/` | `create-rfc` |
| ADR | `docs/adrs/` | `create-adr` |
| TDD | `docs/tdds/` | `technical-design-doc-creator` |

- Nome do arquivo: `NNN-titulo-curto.md`, com o próximo número livre da pasta, começando em `001`.
- Em projeto pequeno, o TDD tem no máximo uma página (cerca de 400 palavras): contexto, o que entra e o que não entra, solução, riscos e como testar. Junte ou omita as demais seções que a skill pede. Projeto pequeno é o que não será mantido por meses, tem um só tipo de usuário e poucas partes.
- Grave o documento como arquivo, mesmo que a skill só o mostre na conversa ou ofereça publicar em outro lugar.
- Ordem, quando houver mais de um: PRD (o que e por quê), RFC (comparar caminhos), ADR (decisão tomada), TDD (como construir). Faça só os necessários e ligue cada um aos anteriores.
- Não altere a decisão de um ADR aceito. Se ela mudar, crie um novo e marque no antigo qual o substitui.
- Essas pastas são para documentos do projeto inteiro, que vêm antes dos de qualquer função. Os de uma função não os substituem. Os arquivos que a `onp-spec-driven` cria para cada função (`prd.md`, `adr.md`, `design.md` e outros) ficam na pasta dela: ela os exige e bloqueia a execução se faltarem. Neles, cite os documentos do projeto em vez de copiar o conteúdo.
- Não mova documentos que já existam em outro lugar sem perguntar.
