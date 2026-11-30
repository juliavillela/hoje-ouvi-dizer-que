---
description:
created: 2026-11-11
modified:
draft: true
---
# auto

Scripts em Python que verificam e mantêm o vault (`content/`) consistente. Ficam fora do vault e fora do Quartz: não alteram o site, só os arquivos `.md` e os anexos.

**Princípio:** nada muda sem que eu veja. Os scripts apontam problemas e sugerem correções; quem corrige (rodando um comando) e quem commita sou eu.

> Status: esqueleto criado (Poetry + `.venv`). Nenhum comando implementado ainda. O que está marcado como *planejado* é a intenção, não o que existe.

---

## Setup

Requisitos: [pyenv](https://github.com/pyenv/pyenv) e [Poetry](https://python-poetry.org/) 2.x (instalado via Homebrew).

```sh
# na raiz do repo
pyenv install 3.14           # se ainda não tiver
pyenv local 3.14             # cria .python-version (já está no repo)

cd scripts
poetry config virtualenvs.in-project true --local   # .venv dentro de scripts/ (já está no poetry.toml)
poetry install
```

### Ativar o hook de pre-commit *(planejado — só depois que `auto verificar` existir)*

```sh
# na raiz do repo, uma vez por clone
git config core.hooksPath scripts/hooks
```

---

## Comandos *(planejado)*

Todos rodam de dentro de `scripts/`:

| Comando                          | O que faz                                                                                                                |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `poetry run auto verificar`      | Confere o vault inteiro. Imprime erros e avisos; atualiza `content/private/pending.md`. Sai com código 1 se houver erro. |
| `poetry run auto corrigir`       | Conserta o que for automatizável (ex.: renomear arquivo e reescrever os links). Eu reviso o diff antes de commitar.      |
| `poetry run auto imagens`        | Comprime anexos; remove fundo branco dos avatares de `perfis-e-plataformas`.                                             |
| `poetry run auto pessoas`        | Cria/atualiza páginas de `[[@Pessoa]]` a partir de APIs (Wikipedia, TSE).                                                |
| `poetry run auto arquivar <url>` | Salva uma notícia na Wayback Machine e devolve o link. Direcionado, nunca varre o vault.                                 |

---

## Verificação

### Quando roda

- **No `git commit`**, pelo hook em `scripts/hooks/pre-commit`. Commits são sempre feitos à mão no terminal; nenhum script commita.
- **A qualquer momento**, com `poetry run auto verificar`.
- Emergência: `git commit --no-verify` pula o hook.

### O que o hook faz e não faz

- **Faz:** verifica o vault inteiro (não só os arquivos do commit — um link quebrado pode estar num arquivo que não foi tocado), imprime o resultado de forma legível e bloqueia o commit se houver erro.
- **Não faz:** não corrige, não renomeia, não comprime. Se houver algo automatizável, ele diz qual comando rodar.

### Níveis

| Nível | Efeito | Exemplos |
|---|---|---|
| **Erro** | bloqueia o commit | nome de arquivo com caractere proibido; campo obrigatório ausente; `[[link]]` quebrado; imagem acima do limite de tamanho |
| **Aviso** | não bloqueia; vai para `pending.md` | foto faltando; `description` vazia; `[[@Pessoa]]` sem página; nome de arquivo longo demais |

Páginas com `draft: true` podem ter regras mais brandas *(a decidir quais)*.

### `content/private/pending.md`

Gerado a cada verificação, com links para os arquivos e o que falta em cada um, separado entre erros e avisos. `content/private/` está no `.gitignore`, então o arquivo nunca entra num commit.

---

## Regras do vault

As regras vivem em código, em `src/auto/constants.py` e `src/auto/schema.py`. Mudou nome de pasta, prefixo ou campo obrigatório → muda ali, e todos os comandos passam a seguir.

### Nomes de arquivo

O Quartz já transforma o nome do arquivo na URL: põe em minúsculas e troca espaço por `-`. Acentos e prefixos são mantidos (`$diracom`, `®eltonfreitas7`, `central-de-denúncias`).

- **Permitido:** espaços, maiúsculas, acentos, prefixos `@` (pessoas), `$` (instituições), `®` (perfis e plataformas).
- **Erro:** `, ? # % & ' "` e espaço duplo (vira `--` na URL).
- **Erro em `acontecimentos/`:** não começar com `yyyy-mm-dd-`.
- **Aviso:** nome muito longo *(limite a decidir, ~60 caracteres)*. O resto do nome depois da data deve ser curto (3–5 palavras); o título de exibição fica no campo `title`.

### Renomear arquivos

Renomear fora do Obsidian **não** atualiza os `[[links]]`. Por isso, quando `auto corrigir` renomear algo, ele também:

1. reescreve os links em todo o vault (`[[nome]]`, `[[nome|apelido]]`, `[[nome#seção]]`, `![[imagem]]`);
2. adiciona o nome antigo em `aliases` no frontmatter, para a URL antiga continuar funcionando no site.

Rodar com o Obsidian fechado, ou com tudo commitado, para poder voltar atrás.

### Campos obrigatórios por pasta

*(a decidir — base atual nos templates)*

| Pasta                   | Template                      | Campos                                                 |
| ----------------------- | ----------------------------- | ------------------------------------------------------ |
| `acontecimentos/`       | `templates/acontecimentos.md` | `title`, `description`, `created`, `modified`, `draft` |
| `pessoas/`              | `templates/pessoas.md`        | `description`, `created`, `modified`, `draft`          |
| `perfis-e-plataformas/` | `templates/perfil.md`         | `description`, `created`, `modified`, `draft`          |
| `instituições/`         | `templates/base.md`           | `description`, `created`, `modified`, `draft`          |

### Datas

- `created`: `yyyy-mm-dd`.
- `modified`: pode ficar vazio. O Quartz (`created-modified-date`, prioridade `frontmatter → git → filesystem`) usa a data do último commit do arquivo quando o campo está vazio. Por isso a verificação **não** cobra `modified` por enquanto.

---

## Estrutura

```
scripts/
├── pyproject.toml       dependências e o comando `auto`
├── poetry.lock          versões travadas (vai pro git)
├── poetry.toml          config local do Poetry: .venv dentro de scripts/
├── .venv/               ambiente isolado (fora do git)
├── README.md
├── hooks/
│   └── pre-commit       chama `auto verificar --hook`           (planejado)
├── src/auto/
│   ├── __init__.py
│   ├── cli.py           lê o comando e chama o módulo certo      (planejado)
│   ├── constants.py     caminhos, pastas, prefixos               (planejado)
│   ├── schema.py        regras por pasta                         (planejado)
│   ├── vault.py         lê notas, frontmatter, links             (planejado)
│   ├── verificar.py     aplica as regras → lista de problemas    (planejado)
│   └── relatorio.py     terminal + pending.md                    (planejado)
└── tests/
    ├── vault_exemplo/   mini-vault falso com casos certos e errados (planejado)
    └── test_*.py
```

**Por que `src/`:** o código só funciona depois de instalado (`poetry install`), o que evita importar a pasta local por acidente e esconder erros.

**Como as peças conversam** num `auto verificar`:

```
cli.py → vault.py       lê todas as notas de content/
       → verificar.py   confere cada nota contra schema.py
       → relatorio.py   imprime; atualiza pending.md
       → código de saída 1 se houver erro (é o que faz o hook bloquear)
```

Só `constants.py` e `schema.py` mudam quando as convenções do vault mudam. `corrigir`, `imagens` e `pessoas` reaproveitam `vault.py` e `schema.py`.

### Dependências

- `python-frontmatter`: ler o YAML das notas.
- `pytest` (dev).
- Depois: `Pillow` (imagens), `httpx` (Wikipedia, Wayback).
- CLI com `argparse` (biblioteca padrão).

---

## Ordem de implementação

1. `constants.py` + `vault.py` + `cli.py`: `auto verificar` só lista as notas encontradas (prova que a leitura funciona).
2. `schema.py` + `verificar.py`: uma regra por vez, cada uma com teste no `vault_exemplo/`.
3. `relatorio.py`: saída no terminal + `pending.md`.
4. Hook de pre-commit.
5. `auto corrigir` (renomear + reescrever links + `aliases`).
6. `auto imagens`.
7. `auto pessoas`.
8. `auto arquivar`.

---

## Ideias futuras e cuidados

### Imagens

- Comprimir **antes** do commit: o que entra no git fica no histórico para sempre.
- Converter PNG → WebP/JPG muda o nome do arquivo, então os links precisam ser reescritos (mesma lógica do `corrigir`).
- Avatares de `perfis-e-plataformas`: remover fundo branco, recortar e padronizar o tamanho (Pillow).

### Páginas de pessoas (`[[@Nome]]`)

- Preenchidas só com dados de APIs pré-aprovadas (Wikipedia, TSE), sem texto gerado por IA.
- **Homônimos:** o script não adivinha. Na primeira vez mostra os candidatos, eu confirmo, e o ID (Wikidata/Wikipedia) fica salvo no frontmatter.
- **TSE:** não tem API limpa (dados abertos em CSV por eleição; DivulgaCand é instável). Mais trabalho que a Wikipedia.
- **Fotos da Wikipedia** vêm do Commons e geralmente exigem atribuição (autor + licença), que precisa estar no template.
- **Sobrescrita:** o script só reescreve o que estiver entre `%% auto:inicio %%` e `%% auto:fim %%`. `categoria` e o resto da página são meus.

### Notícias

- Preferir arquivar na Wayback Machine e linkar o arquivo, em vez de guardar cópia local (direitos autorais, peso no repo).
- Sempre direcionado (uma URL ou um arquivo), nunca varredura do vault.

### Fora de escopo por enquanto

- Migrations de metadados: com poucos arquivos, um `corrigir` que adiciona campos faltantes a partir do `schema.py` resolve.
- Detectar "mudança relevante" para preencher `modified`.