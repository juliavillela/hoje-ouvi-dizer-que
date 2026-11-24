# auto

Scripts em Python que verificam e mantêm o vault (`content/`) consistente. Ficam fora do vault e fora do Quartz: não alteram o site, só os arquivos `.md` e os anexos.

**Princípio:** nada muda sem que eu veja. Os scripts apontam problemas e sugerem correções; quem corrige (rodando um comando) e quem commita sou eu.

> Status: esqueleto criado (Poetry + `.venv`). Nenhum comando implementado ainda.

---

## Setup

Requisitos: Python 3.14 + [Poetry](https://python-poetry.org/) 2.x.

```sh
cd scripts
poetry install

git config core.hooksPath scripts/hooks # ativa o pre-commit
```

## Libs

- **Python frontmatter**: [docs](https://python-frontmatter.readthedocs.io/en/latest/)


## Módulos
Cada módulo cuida de um tipo de validação ou alteração.

### Validate
Esse módulo é dedicado a verificar que não passaram erros de formatação etc nos arquivos do vault.

```
poetry run python -m auto.validate
```

Roda todas as verificações já criadas. A cada problema encontrado, cria um `Problem`. Ao fim, imprime no terminal e registra em um arquivo dedicado no vault (dentro da pasta não publicada `private`) os problemas como checklist. Cada vez que o comando roda o arquivo `.md` é reescrito do 0 com novas informações.

**Por enquanto**: estão implementadas as seguintes etapas. Elas podem ser rodadas separadamente: apenas imprimem no terminal o resultado, mas não atualizam o arquivo `.md` de pendências.

- **Validação de templates**:todos os templates declarados existem e contém os metadados previstos; se há templates extras não registrados.

```
poetry run python -m auto.validate.validate_templates
```

- **Validação de pastas e estruturas de arquivo**: Todas as subpastas diretas do vault estão registradas e os padrões de nomeclatura, se houver, estão consistentes.

```
poetry run python -m auto.validate.validate_folders
```

- **Validação de metadados dos arquivos**: Todos os arquivos contém os metadados necessários e com formato válido para aquele tipo de arquivo.

```
poetry run python -m auto.validate.validate_file_metadata
```


## notas

- caso seja desejável criar um novo hook no futuro, não esquecer de tornar o arquivo executável. ex: `chmod +x scripts/hooks/pre-commit`