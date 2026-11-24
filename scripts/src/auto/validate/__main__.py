import sys

from auto.constants import *
from auto.paths import paths
from auto.problems import Problem
from auto.validate.validate_file_metadata import ValidateMetadata
from auto.validate.validate_folders import ValidateFolders
from auto.validate.validate_templates import ValidateTemplate


def run_validation() -> int:
    """
    Roda todos os passos de validação, sobrescreve arquivo de pendências.md.

    retorna 1 se encontrar problema de nível `erro`, ou 0.
    """
    steps = [
        ValidateTemplate(),
        ValidateFolders(),
        ValidateMetadata(),
    ]

    problems = []

    for step in steps:
        problems.extend(step.run())

    errors = [p for p in problems if p.level == ERROR]
    warnings = [p for p in problems if p.level == WARNING]
    logs = [p for p in problems if p.level == LOG]

    update_pending(errors, warnings, logs)

    if errors:
        sys.exit(1)


def update_pending(errors: list[Problem], warnings: list[Problem], logs: list[Problem]):
    with open(paths.pending_file, "w") as file:
        error_heading = ["### Erros"]
        errors_md = [p.as_md() for p in errors]
        warning_heading = ["### Alertas"]
        warning_md = [p.as_md() for p in warnings]
        log_heading = ["### Registros"]
        log_md = [p.as_md() for p in logs]

        content = (
            error_heading
            + errors_md
            + warning_heading
            + warning_md
            + log_heading
            + log_md
        )

        file.write("\n".join(content))


if __name__ == "__main__":
    run_validation()
