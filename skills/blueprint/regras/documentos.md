# Documentos do projeto

Salve cada documento na pasta dele, a partir da raiz do projeto, no lugar do local padrão da skill: PRD em `docs/prds/`, RFC em `docs/rfcs/`, ADR em `docs/adrs/` e TDD em `docs/tdds/`. Crie a pasta se ela não existir.

- Nome do arquivo: `NNN-titulo-curto.md`, com o próximo número livre da pasta, começando em `001`.
- `docs/tdds/` guarda o TDD do projeto e o de cada mudança importante: diga no título de qual se trata e ligue o da mudança ao do projeto.
- Não altere a decisão de um ADR aceito. Se ela mudar, crie um novo e marque no antigo qual o substitui.
- Os arquivos que a `onp-spec-driven` cria para cada função ficam na pasta dela: ela bloqueia a execução se faltarem. Neles, cite os documentos do projeto em vez de copiar o conteúdo.
- Não mova documentos que já existam em outro lugar sem perguntar.
