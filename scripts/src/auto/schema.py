import re
from pathlib import Path

from pydantic import BaseModel

from auto.paths import paths


class Field(BaseModel):
    """Campo de metadado"""

    name: str  # nome do campo
    kind: type  # str, bool, date
    required: (
        bool  # true: campo deve existir e conter valor válido; false: apenas existir
    )
    pattern: str | None = None  # pattern para verificar validade

    def is_valid_type(self, value) -> bool:
        types = [self.kind]
        if not self.required:
            types.append(type(None))
        return type(value) in types

    def follows_pattern(self, value) -> bool:
        if not self.required and value is None:
            return True
        if self.kind is str and self.pattern:
            return bool(re.match(self.pattern, value))
        return True


class FileType(BaseModel):
    """Tipo de Arquivo: formatos específicos de .md"""

    folder_name: str  # pasta que agrupa esse tipo de arquivo
    prefix_pattern: str  # regex do prefixo do arquivo
    fields: list[Field]  # campos de metadado do tipo de arquivo
    template_name: str | None = None  # nome do arquivo de template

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
        return [f.name for f in self.fields]
