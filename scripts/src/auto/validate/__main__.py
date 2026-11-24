from auto.validate.validate_templates import ValidateTemplate
from auto.validate.validate_folders import ValidateFolders
from auto.validate.validate_file_metadata import ValidateMetadata
from auto.constants import *
from auto.problems import Problem
from auto.paths import paths

"""
Arquivo de rascunho por enquanto
"""

PROBLEMS = []
STEPS = [
    ValidateTemplate(),
    ValidateFolders(),
    ValidateMetadata(),
]


def update_pending(problems:Problem):
    errors = [p for p in problems if p.level == ERROR]
    warning = [p for p in problems if p.level == WARNING]
    logs = [p for p in problems if p.level == LOG]

    with open(paths.pending_file, "w") as file:
        error_heading = ["### Erros"]
        errors_md = [p.as_md() for p in errors]
        warning_heading = ["### Alertas"]
        warning_md = [p.as_md() for p in warning]
        log_heading = ["### Registros"]
        log_md = [p.as_md() for p in logs]

        content = error_heading + errors_md + warning_heading + warning_md + log_heading + log_md

        file.write("\n".join(content))

def run():
    for step in STEPS:
        PROBLEMS.extend(
            step.run()
        )
    update_pending(PROBLEMS)


if __name__ == '__main__':
    problems  = run()