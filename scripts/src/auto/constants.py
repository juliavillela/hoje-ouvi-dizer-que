import datetime

from auto.schema import Field, FileType

# ----- Constantes reutilizáveis -----

INDEX_FILE_NAME = "index.md"

# Problem levels
ERROR = "erro"
WARNING = "alerta"
LOG = "registro"

PROBLEM_LEVELS = [ERROR, WARNING, LOG]

# ----- rascunhos de padrões utilizados na escrita -----
TEMP_MARKER = (
    r"\(\#temp\)"  # (#temp) marca bullet points que não agregam valor longo prazo
)
POSSIBLE_CARD_MARKER = (
    r"\(\#ficha\)"  # (#ficha) marca bullet point que tem potencial de virar ficha
)

# ----- Campos de metatados obrigatórios em todos os arquivos -----

# description: descrição breve
DESCRIPTION_FIELD = Field(name="description", kind=str, required=False)

# created: data de criação
CREATED_FIELD = Field(name="created", kind=datetime.date, required=True)

# modified: data da última modificação relevante
MODIFIED_FIELD = Field(name="modified", kind=datetime.date, required=False)

# draft: true: arquivo não é publicado.
DRAFT_FIELD = Field(
    name="draft",
    kind=bool,
    required=True,
)

UNLISTED_FIELD = Field(name="unlisted", kind=bool, required=True)

BASE_FIELDS = [DESCRIPTION_FIELD, CREATED_FIELD, MODIFIED_FIELD, DRAFT_FIELD]

# title: sobrescreve nome do arquivo na publicação
TITLE_FIELD = Field(
    name="title",
    kind=str,
    required=True,
    pattern=r"^\S{3}+",  # Não pode conter apenas espaço
)

# ----- Tipos de arquivo .md -----

PERSON = FileType(
    folder_name="pessoas",
    prefix_pattern=r"^@",  # começa com @
    template_name="pessoas",
    fields=BASE_FIELDS,
)

NOTE = FileType(
    folder_name="caderno",
    prefix_pattern=r"^\d{4}-\d{2}-\d{2}",
    fields=[*BASE_FIELDS, UNLISTED_FIELD],
    template_name="caderno",
)

PROFILE = FileType(
    folder_name="perfis-e-plataformas",
    prefix_pattern=r"^®",  # começa com ®
    template_name="perfil",
    fields=BASE_FIELDS,
)

INSTITUTIONS = FileType(
    folder_name="instituições",
    prefix_pattern=r"^\§",  # começa com §
    template_name="base",
    fields=BASE_FIELDS,
)

EVENTS = FileType(
    folder_name="acontecimentos",
    prefix_pattern=r"^‡",  # começa com ‡
    template_name="acontecimentos",
    fields=BASE_FIELDS,
)

THEMES = FileType(
    folder_name="temas",
    prefix_pattern=r"^$",  # começa com $
    template_name="temas",
    fields=BASE_FIELDS,
)

# rascunho, não registrado ainda
MEDIA_PIECES = FileType(
    folder_name="fichas",
    prefix_pattern=r"^¶",  # começa com ¶
    template_name="scraped-media",
    fields=[
        *BASE_FIELDS,
        TITLE_FIELD,
        Field(
            name="source",
            kind=list,
            required=True,
        ),
    ],
)

# lista de todos os tipos de página a serem validados
PAGE_TYPES = [PERSON, NOTE, PROFILE, INSTITUTIONS, EVENTS, THEMES]
