from auto.validate.base import Validation
from auto.problems import Problem
from auto.constants import FileType, ERROR, WARNING
from auto.constants import *
from auto.utils import parse_md_file
import re

def file_with_missing_fields(file_path:Path, missing:list[str]) -> Problem:
    return Problem(
        level= ERROR,
        message= f"Arquivo sem campos obrigatórios: `{file_path.name}` campos faltando: `{missing}`",
        path= file_path,
        fix = "Manual: adicione o campo obrigatório ao arquivo."
    )

def file_with_invalid_field(file_path, field_name, value):
    return Problem(
        level= ERROR,
        message= f"Arquivo `{file_path.name}` tem campo obrigatório inválido: `{file_path.name}` - campo `{field_name}: {value}`",
        path=file_path,
        fix= "Manual: verificar valor do campo"
    )

def file_with_extra_fields(file_path:Path, extra:list[str]) -> Problem:
    return Problem(
        level=WARNING,
        message=f"Arquivo `{file_path.name}` contém campos não-obrigatórios: `{extra}`",
        path = file_path,
        fix=  "Manual: avaliar tornar campo obrigatório, remover ou ignorar"
    )

class ValidateMetadata(Validation):
    def __init__(self):
        category = "Validação de metadados nos arquivos"
        super().__init__(category)

    def validate(self):
        self.problems.extend(
            self._check_valid_metadata()
        )

    def _check_valid_metadata(self) -> list[Problem]:
        all_md_files = self.paths.get_all_md_files()
        problems = []

        for file in all_md_files:
            missing_fields = []

            # pular validação de arquivos especiais
            if file.name == INDEX_FILE_NAME:
                continue
            if file.is_relative_to(self.paths.templates_dir):
                continue

            parsed = parse_md_file(file)
            existing_fields = parsed.keys()

            page_type = self._figure_page_type_from_path(file)

            if page_type:
                fields = page_type.fields
            else:
                fields = BASE_FIELDS

            for field in fields:
                # campos registrados faltando no arquivo
                if field.name not in existing_fields:
                    missing_fields.append(field.name)
                    continue
                
                # verificar se o valor do campo é válido
                value = parsed.get(field.name)
                is_valid_type = field.is_valid_type(value)
                follows_pattern = field.follows_pattern(value)
                if not is_valid_type or not follows_pattern:
                    problems.append(
                        file_with_invalid_field(file, field.name, value)
                    )

            # cria um único erro para todos os campos faltando
            if missing_fields:
                problems.append(
                    file_with_missing_fields(file, missing_fields)
                )

            # verifica se há campos extras não registrados
            expected_fields = [f.name for f in fields]
            extra_fields = list(set(existing_fields) - set(expected_fields))
            if extra_fields:
                problems.append(
                    file_with_extra_fields(file, extra_fields)
                )

        return problems

    def _figure_page_type_from_path(self, path:Path) -> FileType | None:
        for type in PAGE_TYPES:
            if path.is_relative_to(type.folder_path):
                return type
        return None

if __name__ == '__main__':
    validate = ValidateMetadata()
    validate.run()