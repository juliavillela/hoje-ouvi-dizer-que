# auto

Scripts em Python que verificam, atualizam e mantêm o vault (`content/`) consistente. Ficam fora do vault e fora do Quartz: não alteram o site, só os arquivos `.md` e os anexos.

> Status: construção em andamento. Estou organizado a estrutura e necessidades a medida que edito.

## Setup

Requisitos: Python 3.14 + [Poetry](https://python-poetry.org/) 2.x.

```sh
# considerando vault já clonado e que vc está na raiz do repo
cd scripts
poetry install

git config core.hooksPath scripts/hooks # ativa o pre-commit
```

## Comandos de trabalho
Ao alterar `scripts/`, esses são os comandos que provavelmente serão úteis

- `poetry run pytest`: roda os pouquíssimos testes existentes.
- `poetry run ruff check --fix`: o `pre-commit` exige que check esteja limpo, então se tiver erro, tem que consertar.
- `poetry run ruff format`: o `pre-commit` também exige padrão de formatação 

## Pacotes instalados

- **pydantic** [docs](https://pydantic.dev/docs/validation/latest/get-started/): para melhorar controle de tipagem.
- **Python frontmatter** [docs](https://python-frontmatter.readthedocs.io/en/latest/): para parsear arquivos `.md`
- **httpx** [docs](https://www.python-httpx.org/): uso em construção requisições a api externas para montar alguns arquivos.

### Dev

- **pytest** [docs](https://docs.pytest.org/en/stable/): testes, hehehe, óbvio.
- **ruff** [docs](https://docs.astral.sh/ruff/): linting, formatação, estilo, etc.

## Módulos
Cada módulo cuida de um tipo de validação ou automatização.

### Arquivos de 1º nível
Não são módulos, obviamente, nem tem comandos ou devem rodar diretamente.

- `schema`: nenhuma dependência interna. Classes base que organizam as constantes.
- `paths`: nenhuma dependência externa. Declara as constantes de path, cria classe que gera e manipula paths, inicializa instância apontando para o vault em `content`.
- `constants`: declara constantes usando ambos os arquivos acima. É importando em quase todo lugar.
- `problems`: define a classe base de problemas de validação. Em avaliação se os construtores de problemas específicos devem ser passados para cá também (atualmente estão nos módulos)
- `utils`: funções auxiliares. Forte tentação de transformar em uma pasta para reunir outras coisas.

### Validate
Módulo dedicado a verificar que não passaram erros de formatação etc nos arquivos do vault. Incluído no `pre-commit`, se ativado.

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

### Collect
Módulo em andamento. O objetivo é automatizar o agrupamento de certos tipos de conteúdo em páginas de referência. 

> ⚠️ **esses scripts alteram arquivos existentes no vault.**
>
> ainda não tem uma forma de rodar o módulo inteiro.  

- **Coleção de notas de caderno**: Caderno é um tipo de arquivo controlado e nomeado por data, dentro de cada arquivo são inseridas as anotações do dia. As anotações podem referenciar arquivos de coleção. O script automatiza o procedimento de filtrar anotações com referência e lista-las nas páginas principais.

    ```
    poetry run python -m auto.collect.note_snippets
    ```

    **opções**: 
        - `--dry-run` (altera apenas collection.md), `--create` (tenta criar arquivos de referência que ainda não existem)

### write_md (temporário)
Provavelmente será agrupado em uma pasta utils futura: não é um módulo que deve ser rodado sozinho. 


## notas

- caso seja desejável criar um novo hook no futuro, não esquecer de tornar o arquivo executável. ex: `chmod +x scripts/hooks/pre-commit`

- `scripts/src/auto/collect/note_snippets.py` precisa ser refatorado, no momento ele concentra mútiplas responsabilidades.

