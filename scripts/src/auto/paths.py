from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]  # src/auto/constants.py → repo

# pastas e arquivos especiais
VAULT_FOLDER = "content"
TEMPLATE_FOLDER = "templates"
PRIVATE_FOLDER = "private"  # não é syncada ou publicada
MEDIA_FOLDER = "anexos"
PENDING_FILE = f"{PRIVATE_FOLDER}/pendências.md"
INDEX = "index.md"  # arquivo dentro de cada pasta correspondendo ao resumo da pasta


VAULT = REPO_ROOT / "content"
TEMPLATE_PATH = VAULT / "templates"
PENDING = VAULT / "private" / "pending.md"


class VaultPaths:
    def __init__(self, vault_dir: str | None = VAULT):
        self.vault_dir = Path(REPO_ROOT, vault_dir)
        self.templates_dir = Path(self.vault_dir, TEMPLATE_FOLDER)
        self.pending_file = Path(self.vault_dir, PENDING_FILE)
        self.private_dir = Path(self.vault_dir, PRIVATE_FOLDER)
        self.media_dir = Path(self.vault_dir, MEDIA_FOLDER)

    def get_all_md_files(
        self, dir: Path | None = None, ignore_private: bool = True
    ) -> list[Path]:
        """
        Retorna lista de paths de arquivos `.md` dentro do `dir`(opcional) e subpastas.
        Caso dir não seja informado, os arquivos são buscados em todo vault:
        path declarado em `self.vault_dir`

        Parameters:
        - dir: subpasta onde a busca deve ocorrer. Por default o vault inteiro.
        - ignore_private: se a busca deve incluir arquivos na pasta `private` (não publicada ou sincada).
        Por default ignorada.
        """
        if not dir:
            dir = self.vault_dir
        if not dir.is_dir():
            raise ValueError("parâmetro 'dir' não é uma pasta")

        all_md_files = []

        for path in dir.glob("**/*.md"):
            if ignore_private and path.is_relative_to(self.private_dir):
                continue
            all_md_files.append(path)

        return all_md_files

    def get_subfolders(self, dir: Path | None = None) -> list[Path]:
        """
        retorna todas as subpastas visíveis (1 nível) dentro de `dir`(opcional).
        caso `dir` não seja informado é usado o vault.

        - dir: subpasta onde a busca deve ocorrer. Por default o vault inteiro.
        """
        if not dir:
            dir = self.vault_dir
        if not dir.is_dir():
            raise ValueError("parâmetro 'dir' não é uma pasta")

        subfolders = []

        for child in dir.iterdir():
            if child.is_dir() and not child.name.startswith("."):
                subfolders.append(child)

        return subfolders

    def get_files(
        self, allowed_suffixes: list[str] | None, dir: Path | None = None
    ) -> list[Path]:
        """
        retorna todos os arquivos (1 nível) dentro de `dir`(opcional).
        caso `dir` não seja informado é usado o vault.

        - dir: subpasta onde a busca deve ocorrer. Por default o vault inteiro.
        - allowed_suffixes: lista de extensões a serem filtradas em caso de None,
        todos os tipos de arquivo serão retornados
        """
        if not dir:
            dir = self.vault_dir
        if not dir.is_dir():
            raise ValueError("parâmetro 'dir' não é uma pasta")

        files = []

        for child in dir.iterdir():
            if child.is_file():
                if allowed_suffixes:
                    if child.suffix in allowed_suffixes:
                        files.append(child)
                else:
                    files.append(child)

        return files

    def find_by_name(self, file_name: str, dir: Path | None = None):
        if not dir:
            dir = self.vault_dir
        if not dir.is_dir():
            raise ValueError("parâmetro 'dir' não é uma pasta")

        matches = []

        all_files = self.get_all_md_files(dir, False)
        for file in all_files:
            if file.name == file_name:
                matches.append(file)

        return matches


paths = VaultPaths()
