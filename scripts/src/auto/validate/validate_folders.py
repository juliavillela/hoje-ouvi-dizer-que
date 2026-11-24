import re

from auto.constants import *
from auto.constants import ERROR, WARNING, FileType
from auto.problems import Problem
from auto.validate.base import Validation


def folder_missing(page_type:FileType) -> Problem:
    return Problem(
        level= ERROR,
        message=f"Pasta não encontrada: `{page_type.folder_path}`",
        path= page_type.folder_path,
        fix = "Manual: verifique se o nome da pasta mudou."
    )

def filename_without_prefix(page_type:FileType, file_path:Path) -> Problem:
    return Problem(
        level=ERROR,
        message=f"Arquivo sem prefixo: `{file_path.name}` em {page_type.folder_name} não corresponde ao padrão de nomeclatura.",
        path=file_path,
        fix="Manual: adicione o prefixo correto"
    )

def file_outside_folder(page_type:FileType, file_path) -> Problem:
    return Problem(
        level=WARNING,
        message=f"Arquivo fora da pasta adequada: `{file_path.name}` está fora da pasta esperada `{page_type.folder_name}`",
        path= file_path,
        fix="Manual: mover arquivo, renomear, ou ignorar"
    )

def folder_not_registered(folder_path:Path) -> Problem:
    return Problem(
        level=WARNING,
        message=f"Pasta não registrada: `{folder_path.name}` não consta em `constants`",
        path=folder_path,
        fix="Manual: registrar ou ignorar."
    )

def folder_without_index(page_type:FileType) -> Problem:
    return Problem(
        level=WARNING,
        message=f"Pasta registrada não tem index: `{page_type.folder_name}`",
        path= Path(page_type.folder_path, INDEX_FILE_NAME),
        fix="Manual: criar `index.md` dentro da pasta."
    )

class ValidateFolders(Validation):
    def __init__(self):
        category = "Validação de pastas e prefixos"
        super().__init__(category)

    def validate(self):
        all_md_files = self.paths.get_all_md_files()

        for page_type in PAGE_TYPES:
            # ignorar arquivos que não tem pasta declarada
            if page_type.folder_name is None:
                continue
            
            # validar existência
            (problems, validate_files) = self._check_folder_exists(page_type)
            self.problems.extend(problems)

            # validar consistência de nomeclatura dentro da pasta
            if validate_files and page_type.prefix_pattern:
                self.problems.extend(
                    self._check_files_in_folder_have_prefix(page_type)
                )

            # validar index customizado
            if validate_files:
                self.problems.extend(
                    self._check_folder_has_custom_index(page_type)
                )
            
            # checar arquivos com prefixo fora da pasta esperada
            if page_type.prefix_pattern:
                problems = self._check_files_with_prefix_outside_folder(page_type, all_md_files)
                self.problems.extend(problems)

        # checar se existem pastas comuns não registradas.
        self.problems.extend(
            self._check_unregistered_folders()
        )
    
    def _check_folder_exists(self, page_type) -> tuple[list[Problem], bool]:
        """
        Todas as pastas esperadas devem existir no vault
        """
        # Pasta associada não existe como pasta
        if not page_type.folder_path.exists() or not page_type.folder_path.is_dir():
            problem = folder_missing(page_type)
            return ([problem], False)
        # Pasta existe, verificar arquivos dentro da pasta
        return ([], True)

    def _check_files_in_folder_have_prefix(self, page_type:FileType) -> list[Problem]:
        """ 
        Todos os arquivos dentro de uma pasta controlada 
        devem ter o prefixo esperado.
        """
        problems = []
        # Checar todos os arquivos da pasta, incluindo subpastas
        all_files = self.paths.get_all_md_files(page_type.folder_path)
        for file_path in all_files:
            name = file_path.name
            prefix_match = re.match(page_type.prefix_pattern, name)
            if prefix_match is None and name != INDEX_FILE_NAME:
                problems.append(
                    filename_without_prefix(page_type, file_path)
                )
        return problems

    def _check_files_with_prefix_outside_folder(self, page_type:FileType, all_md_files:list[Path]) -> list[Problem]:
        """
        Todos os arquivos nomeados com prefixo esperado
        devem estar na pasta correspondente.
        """
        problems = []

        # checar se existem arquivos com prefixo fora da pasta esperada
        for path in all_md_files:
            if re.match(page_type.prefix_pattern, path.name):
                relative_path_parts = path.relative_to(self.paths.vault_dir).parts
                if page_type.folder_name not in relative_path_parts:
                    problems.append(
                        file_outside_folder(page_type, path)
                    )

        return problems

    def _check_folder_has_custom_index(self, page_type:FileType) -> list[Problem]:
        """
        Pastas registradas devem ter index.md
        """
        index_path = Path(page_type.folder_path, INDEX_FILE_NAME)
        if not index_path.is_file():
            return [folder_without_index(page_type)]
        return []

    def _check_unregistered_folders(self) -> list[Problem]:
        """
        Todas as subastas existentes no 1º nível do vault devem estar registradas
        """
        problems = []

        primary_subfolders = self.paths.get_subfolders()
        registered = [p.folder_path for p in PAGE_TYPES]
        ingnored = [paths.private_dir, paths.media_dir, paths.templates_dir]
        for subfolder in primary_subfolders:
            if subfolder in registered or subfolder in ingnored:
                continue
            problems.append(
                folder_not_registered(subfolder)
            )
        return problems


if __name__ == '__main__':
    validade = ValidateFolders()
    validade.run()