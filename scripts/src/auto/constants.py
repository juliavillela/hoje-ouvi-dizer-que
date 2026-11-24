import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from auto.paths import paths

# ----- Constantes reutilizáveis -----

INDEX_FILE_NAME = "index.md"

# Problem levels
ERROR = "erro"
WARNING = "alerta"
LOG = "registro"

PROBLEM_LEVELS = [ERROR, WARNING, LOG]

# ----- Estruturas de dados -----

@dataclass
class Field:
    """ Campo de metadado """
    name: str # nome do campo
    kind: type # str, bool, date
    required: bool # true: campo deve existir e conter valor válido; false: apenas existir
    pattern: str | None = None # pattern para verificar validade

    def is_valid_type(self, value) -> bool:
        types = [self.kind]
        if not self.required: types.append(type(None))
        return type(value) in types
    

    def follows_pattern(self, value) -> bool:
        if not self.required and value is None: return True
        if self.kind is str and self.pattern:
            return bool(re.match(self.pattern, value))
        return True
    
@dataclass
class FileType:
    """ Tipo de Arquivo: formatos específicos de .md """
    folder_name: str # pasta que agrupa esse tipo de arquivo
    prefix_pattern: str # regex do prefixo do arquivo
    fields: list[Field] # campos de metadado do tipo de arquivo
    template_name: str | None = None # nome do arquivo de template

    @property
    def template_path(self) -> Path | None:
        if self.template_name is None:
            return None
        return Path(f"{paths.templates_dir}/{self.template_name}.md")

    @property
    def folder_path(self) -> Path | None:
        if self.folder_name is None:
            return None
        return Path(f"{paths.vault_dir}/{self.folder_name}")

    def field_list(self) -> list[str]:
        return list(map(lambda f: f.name, self.fields))


# ----- Campos de metatados obrigatórios em todos os arquivos -----

# description: descrição breve
DESCRIPTION_FIELD = Field (
        name="description",
        kind= str,
        required=False
    )

# created: data de criação
CREATED_FIELD = Field(
        name="created",
        kind= datetime.date,
        required=True
    )

# modified: data da última modificação relevante
MODIFIED_FIELD = Field(
        name="modified",
        kind= datetime.date,
        required=False
    )

# draft: true: arquivo não é publicado.
DRAFT_FIELD = Field(
        name="draft",
        kind= bool,
        required=True,
    )

BASE_FIELDS = [ DESCRIPTION_FIELD, CREATED_FIELD, MODIFIED_FIELD, DRAFT_FIELD ]


# ----- Tipos de arquivo .md -----

PERSON = FileType(
    folder_name="pessoas",
    prefix_pattern=r"^@", #começa com @
    template_name="pessoas",
    fields= BASE_FIELDS
)

NOTE = FileType(
    folder_name="caderno",
    prefix_pattern=r"^\d{4}-\d{2}-\d{2}-+",
    fields=[
        *BASE_FIELDS,
        # title: sobrescreve nome do arquivo na publicação
        # obrigatório nesse tipo de arquivo por limpeza
        Field(
            name="title",
            kind= str,
            required=True,
            pattern=r"^\S{3}+" # Não pode conter apenas espaço
        )
    ],
    template_name = "acontecimentos"
)

PROFILE = FileType(
    folder_name="perfis-e-plataformas",
    prefix_pattern=r"^®", #começa com ®
    template_name= "perfil",
    fields= BASE_FIELDS
)

INSTITUTIONS = FileType(
    folder_name="instituições",
    prefix_pattern=r"^\$", #começa com $
    template_name="base",
    fields=BASE_FIELDS 
)

# lista de todos os tipos de página a serem validados
PAGE_TYPES = [PERSON, NOTE, PROFILE, INSTITUTIONS]