---
description:
created: 2026-11-20
modified:
draft: true
---
# Estado atual do código a medida que vou desenvolvendo

## Módulos
Eu tento começar com um arquivo solto na pasta principal, mas se perceber que ficou complexo demais, separo em pastas.

### Root level

- `auto/paths.py`: declara constantes relativas a path + classe `VaultPaths` que cacula os paths necessários para manipulação, coleta de arquivos etc. Ao fim inicializa uma instância de `paths = ValutPaths()` apontando pro vault padrão. No futuro, para testes, imagino mexer aqui, no valor da instância exportada, se o vault analizado deve ser outro.

- `auto/constants.py`: No momento esse arquivo contém algumas responsabilidades.
    - declara valores literais constantes
    - declara algumas dataclasses e cria as constantes utilizando elas

- `auto/problems.py`: declara a dataclass base de problemas encontrados: `Problem`
    - avaliando migrar todas as funções de construção de problemas para esse arquivo, para centralizar e facilitar manutenção/consistência.


### Validate
Módulo que reúne as etapas de validação: verificar que os arquivos existentes estão de acordo com o declarado em `constants.py`.

- `auto/validate/__main__.py`: Em estado de rascunho, será a porta de entrada para rodar todas as verificações + atualizar arquivo pending.md

```
poetry run python -m auto.validate
```

- `auto/validate/base.py`: declara a base `Validation`, classe de onde derivam as diferentes camadas de validação.

#### Camadas de validação

Cada camada de verificação corresponde a uma classe derivada de `Validation` e tem seu próprio arquivo, podendo ser rodada separadamente.

```
poetry run python -m auto.validate.<arquivo>
```

Elas implementam os checks próprios daquela camada (métodos internos `_check`) que são encadeados na ordem correta no método `validate`. `validate` popula o atributo `problems` da classe e não retorna nada.

O método externo de cada etapa é o `run`, que roda `validation`, `imprime um resumo no terminal` e retorna a lista de problemas (`Problem`) encontrados


- `auto/validate/validate_templates.py`: checa que os templates declarados existem e contém os metadados adequados.

- `auto/validate/validate_folders.py`: checa que as pastas declaradas existem; verifica consistência entre prefixo de nomeclatura e pasta dos arquivos.

- `auto/validate/validate_file_metadata.py`: checa consistência de metadados nos arquivos.
