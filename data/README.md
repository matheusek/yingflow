# Data

`data/raw/` e `data/processed/` ficam fora do git por padrao (ver `.gitignore`).

Se precisarmos versionar algo, colocamos uma amostra pequena (ex: `data/sample/`) e documentamos a origem e o recorte.

## Convenção

- `data/raw/`: download bruto, sem edição manual
- `data/processed/`: saídas limpas ou alinhadas para pesquisa
- artefatos pequenos e já vinculados a um estudo podem ficar em `studies/.../artifacts/`

## Regra

Nunca tratar `data/raw/` como lugar de relatório.
