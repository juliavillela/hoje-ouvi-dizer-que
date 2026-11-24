from dataclasses import dataclass, field
from auto.constants import ERROR, WARNING, LOG
from auto.paths import paths
from pathlib import Path

icons = {
    WARNING: "⚠️",
    ERROR: "🔴",
    LOG: "⚪️"
}

@dataclass
class Problem:
    level: str
    message: str
    path: Path | None = None
    fix: str | None = None

    def __str__(self):
        return f"{icons.get(self.level)} {self.message}"

    def as_md(self):
        content = [
            f"- [ ] {icons.get(self.level)}: {self.message}",
            f"  - **arquivo ou pasta afetada**: [[{self.path.relative_to(paths.vault_dir)}]]",
            f"  - **sugestão**: {self.fix}",
            ""
        ]
        return "\n".join(content)