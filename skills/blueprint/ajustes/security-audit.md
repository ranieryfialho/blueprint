Para revisar mudanças, use o modo de revisão de diff dela (`DIFF-REVIEW.md`), com os scripts. Grave os arquivos da revisão em uma pasta temporária, fora do projeto.

- As pastas das skills (`.claude`, `.agents` e, se existirem, `.cursor` e `.opencode`) precisam já estar em um commit ou ignoradas pelo Git. Senão, elas entram na revisão no lugar do código: avise e peça para fazer esse commit antes.
- Se o projeto não tem um modelo de ameaças próprio, passe `--threat-model docs/threat-model.md` ao `build-packet.cjs`, mesmo sem o arquivo existir. Sem isso, ele usa por engano o `THREAT-MODEL.md` da skill.
- Na auditoria completa, passe `--exclude` com as pastas das skills ao `advise.cjs` e ao `plan-units.cjs`, e `--no-threat-model` ao segundo.
