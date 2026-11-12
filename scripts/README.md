# auto

Scripts em Python que verificam e mantêm o vault (`content/`) consistente. Ficam fora do vault e fora do Quartz: não alteram o site, só os arquivos `.md` e os anexos.

**Princípio:** nada muda sem que eu veja. Os scripts apontam problemas e sugerem correções; quem corrige (rodando um comando) e quem commita sou eu.

> Status: esqueleto criado (Poetry + `.venv`). Nenhum comando implementado ainda.

---

## Setup

Requisitos: [Python 3.14]() [Poetry](https://python-poetry.org/) 2.x.

```sh
cd scripts
poetry install
```