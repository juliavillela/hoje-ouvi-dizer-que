from auto.validate.base import Validation
from auto.problems import Problem
from auto.constants import FileType, ERROR, WARNING
import frontmatter
from auto.constants import *

# errors:

def template_not_found(page_type:FileType) -> Problem:
    return Problem(
            level= ERROR,
            message=f"Template não encontrado: '{page_type.template_name}': para arquivos da pasta `{page_type.folder_name}`",
            path = page_type.template_path,
            fix = "Manual: crie o template manualmente ou altere constants.py"
        )

def template_with_missing_fields(page_type:FileType, missing:list[str]) -> Problem:
    return Problem(
        level= ERROR,
        message= f"Template sem campos obrigatórios: `{page_type.template_name}` tem campos faltando: `{missing}`",
        path= page_type.template_path,
        fix = "Manual: adicione o campo obrigatório ao template."
    )

def template_with_extra_fields(page_type:FileType, extra:list[str]) -> Problem:
    return Problem(
        level=WARNING,
        message=f"Template contém campos não-obrigatórios: `{page_type.template_name}` tem campos extras: `{extra}`",
        path = page_type.template_path,
        fix=  "Manual: avaliar tornar campo obrigatório, remover ou ignorar"
    )

def template_not_registered(template_path:Path) -> Problem:
    return Problem(
        level= WARNING,
        message=f"Template existe, mas não está registrado: `{template_path.name}`",
        path = template_path,
        fix = "Manual: avaliar excluir ou registrar template"
    )

class ValidateTemplate(Validation):
    def __init__(self):
        category = "Validação de templates"
        super().__init__(category)

    def validate(self):
        for page_type in PAGE_TYPES:
            # ignorar tipos que não tem template declarado
            if page_type.template_name is None:
                continue
            # validar existência / consistência de nomeclatura
            (problems, validade_metadata) = self._check_template_exists(page_type)
            self.problems.extend(problems)
            # validar campos de metadados
            if validade_metadata:
                self.problems.extend(
                    self._check_template_metadata(page_type)
                )
        self.problems.extend(
            self._check_extra_templates()
        )

    def _check_template_exists(self, page_type) -> tuple[list[Problem], bool]:
            """
            Checa se um template declarado em código de fato existe no vault
    
            Returns tuple:
            - list[Problem]: lista de problemas encontrados
            - bool: se deve seguir para a avaliação do template
            """
            # tipo de página não tem template declarado: não há o que checar.
            if page_type.template_path is None:
                return ([], False)
            # template existe, seguir
            if page_type.template_path.exists():
                return ([], True)
            # template é declarado, mas não existe
            problem = template_not_found(page_type)
    
            return ([problem], False)
    
    def _check_template_metadata(self, page_type) -> list[Problem]:
        """
        Checa se metadados do template declarado em código bate 
        com os metadados do arquivo do vault.
        """

        # tipo de página não tem template declarado: não há o que checar.
        if page_type.template_path is None:
            return ([])
        problems = []
        with open (page_type.template_path, "r") as file:
            parsed = frontmatter.loads(file.read())
            existing_fields = parsed.keys()
            expected_fields = page_type.field_list()

            # campos faltando no template
            missing = list(set(expected_fields) - set(existing_fields))
            if missing:
                problems.append(
                    template_with_missing_fields(page_type, missing)
                )

            # campos sobrando no template
            extra = list(set(existing_fields) - set(expected_fields))
            if extra:
                problems.append(
                    template_with_extra_fields(page_type, extra)
                )
        return problems

    def _check_extra_templates(self) -> list[Problem]:
        """
        Todos os arquivos de template existentes devem estar registrados.
        """
        problems = []
        all_md_files = self.paths.get_all_md_files(self.paths.templates_dir)
        registered_templates = [p.template_name for p in PAGE_TYPES]
        for file in all_md_files:
            if file.stem not in registered_templates:
                problems.append(
                    template_not_registered(file)
                )
        return problems

if __name__ == '__main__':
    validade = ValidateTemplate()
    validade.run()