import datetime
import re
from pathlib import Path

from pydantic import BaseModel

from auto.constants import *
from auto.paths import paths
from auto.utils import parse_md_file
from auto.write_md.write import overwrite_file

"""
Arquivos de coleção: EVENTS + THEMES
Arquivos de fontes de SNIPPET: CADERNO + FICHAS (futuro)

1. varrer todos os arquivos em caderno e obter NoteSnippets
2. agrupar note snippets por arquivo de referência + ordernar por data
3. decidir o que fazer se o arquivo de coleção ainda não existir
    - Opção 1: criar o arquivo e aplicar template
    - Opção 2: pular o preenchimento dos arquivos que não existem
        - criar um semelhante a pending.md com os agrupamentos pendentes
4. para cada coleção de snippets parsear o arquivo e checar se tags de auto existem
5. sobrescrever trechos de snippets com dados atualizados e salvar
"""

COLLECTION_FILE = Path(paths.private_dir, "collections.md")

internal_link_pttrn = r"\[\[(?P<ref>[^\]\|]+)\|?(?P<alias>.*?)\]\]"
start_pttrn = r"^<< "
snippet_start = start_pttrn + internal_link_pttrn


class Extractor(BaseModel):
    start: re.Pattern
    end: re.Pattern

    def find_all(self, text: str) -> tuple[list[re.Match], list[re.Match]]:
        """
        Retorna todas as ocorrências dos marcadores de início e fim.

        Returns:
        - tuple:
            - list[re.Match] - lista de matches para `start`
            - list[re.Match] - lista de matches para `end`
        """
        starts = list(self.start.finditer(text))
        ends = list(self.end.finditer(text))
        return (starts, ends)

    def find_pairs(self, text: str) -> list[tuple[re.Match, re.Match | None]]:
        """
        Casa cada marcador de início com o seu marcador de fim.

        Critério: `start` é o marcador obrigatório. `end` só é considerado
        quando aparece após um `start` válido. Em caso de `starts` subsequentes
        sem `end` identificado entre eles `end = None`.

        returns:
            - list:
                - tuple:
                    - Match: start.
                    - Match | None : end
        """
        starts_m = list(self.start.finditer(text))
        ends_m = list(self.end.finditer(text))

        starts = []
        ends = []

        for i in range(len(starts_m)):
            start = starts_m[i]
            limit = len(text)
            if i + 1 < len(starts_m):
                limit = starts_m[i + 1].start()

            end = None
            for e in ends_m:
                if e.start() >= start.end() and e.start() < limit:
                    end = e
                    break

            starts.append(start)
            ends.append(end)

        matches = [(s, e) for s, e in zip(starts, ends)]

        return matches


class NoteSnippet(BaseModel):
    date: datetime.date  # extraido de created
    ref_file_name: str  # arquivo que o snippet referencia
    content: str | None  # conteúdo do snippet
    src_file: Path  # path absoluto do arquivo de caderno

    def as_md(self):
        if self.content:
            link = f"[[{self.src_file.relative_to(paths.vault_dir)}|{self.date.isoformat()}]]"
            return f"### {link}:\n{clean_content(self.content)}"
        return ""


class NoteCollection(BaseModel):
    ref_file: Path | None  # path absoluto para o arquivo de ref
    snippets: list[NoteSnippet]  # coleção de snippets
    messages: list[str]  # mensagens de ajuda em caso de erro
    last_update: datetime.datetime | None = (
        None  # última vez que o arquivo foi sobrescrito
    )

    def as_md(self, file_name: str):

        ok = "✅"
        missing = "◻️"

        full = [s for s in self.snippets if s.content]

        content = [
            f"- {ok if self.ref_file else missing} [[{file_name}]]",
            f"atualizado em: {self.last_update.isoformat() if self.last_update else None}",
            f"snippets: {len(full)}/{len(self.snippets)} completos",
            f"notas: {', '.join(self.messages)}",
        ]
        return "\n\t".join(content)


note_snippet_extractor = Extractor(
    start=re.compile(snippet_start, flags=re.MULTILINE),
    end=re.compile(r"^-----$", flags=re.MULTILINE),
)


note_snippet_markers = Extractor(
    start=re.compile(r"^%%start-caderno%%", flags=re.MULTILINE),
    end=re.compile(r"^%%end-caderno%%", flags=re.MULTILINE),
)


def update_note_collections(dry_run=False):
    all = find_snippets_in_notes(NOTE.folder_path)
    groups = collect_by_ref(all)
    for name, collection in groups.items():
        print("updating: ", name)
        if not dry_run:
            success = update_ref_file(collection)
            if success:
                print("  ✓arquivo atualizado com sucesso")
                collection.last_update = datetime.datetime.now()
            else:
                print("  ❌arquivo não pode ser atualizado")
    fill_report(COLLECTION_FILE, groups)


def clean_content(content: str) -> str:
    lines = content.split("\n")
    filled_lines = [l for l in lines if len(l) > 0]
    return "\n".join(filled_lines)


def extract_snippets(file_path: Path) -> list[NoteSnippet]:
    """
    Abre arquivo e extrai snippets que correspondem aos padrões.

    extractor define o padrão que inicia e finaliza o snippet
    Todo texto entre eles é considerado conteúdo.
    Se o padrão de finalização não for encontrado é gerado um snippet mesmo assim,
    mas content permanece vazio.
    """
    post = parse_md_file(file_path)
    body = post.content
    matches = note_snippet_extractor.find_pairs(body)
    snippets = []

    for start, end in matches:
        content = None
        if end:
            content = body[start.end() : end.start()]

        snippets.append(
            NoteSnippet(
                date=post.get(CREATED_FIELD.name),
                ref_file_name=start.group("ref"),
                content=content,
                src_file=file_path,
            )
        )

    return snippets


def find_snippets_in_notes(dir_path: Path) -> list[NoteSnippet]:
    """
    Busca por NoteSnippets em todos os arquivos detro do diretório
    """
    snippets = []
    for file in paths.get_all_md_files(dir_path):
        snippets.extend(extract_snippets(file))
    return snippets


def collect_by_ref(snippets: list[NoteSnippet]) -> dict[str, NoteCollection]:
    """
    Organiza os snippets em coleção `NoteCollection` por arquivo de referência.

    returns:
    - dict { "stem_do_arquivo_de_ref": NoteCollection }
    """
    refs = {}

    for snippet in snippets:
        if snippet.ref_file_name in refs:
            refs[snippet.ref_file_name].snippets.append(snippet)
        else:
            path = None
            matches = paths.find_by_name(snippet.ref_file_name + ".md")
            messages = []
            if not matches:
                messages.append("arquivo não encontrado.")
            if len(matches) == 1:
                path = matches[0]
            if len(matches) > 1:
                problem = [
                    f"mais de um arquivo com o nome {snippet.ref_file_name}:",
                    f"{[p.relative_to(paths.vault_dir) for p in matches]}",
                ]
                messages.append(" ".join(problem))

            refs[snippet.ref_file_name] = NoteCollection(
                ref_file=path,
                snippets=[snippet],
                messages=messages,
            )
    return refs


def fill_report(path: Path, groups: dict):
    metadata = {"created": datetime.datetime.now()}

    content = []

    for k, v in groups.items():
        content.append(v.as_md(k))

    content = "\n\n".join(content)

    overwrite_file(path, metadata, content)


def update_ref_file(collection: NoteCollection):
    if not collection.ref_file:
        return False

    post = parse_md_file(collection.ref_file)
    content = post.content

    (start, end) = note_snippet_markers.find_all(content)

    if len(start) != 1 or len(end) != 1:
        raise ValueError(
            f"A quantidade de marcadores encontrada não está correta -> start: {len(start)}; end: {len(end)}"
        )

    start = start[0]
    end = end[0]

    before = content[: start.end()]
    after = content[end.start() :]

    collection.snippets.sort(key=lambda s: s.date, reverse=True)

    snippets = "\n".join([s.as_md() for s in collection.snippets])

    final = f"{before}\n{snippets}\n{after}"

    metadata = post.metadata

    updated = metadata.get(MODIFIED_FIELD.name)
    most_recent_snippet = collection.snippets[0].date

    if not updated or most_recent_snippet > updated:
        metadata[MODIFIED_FIELD.name] = collection.snippets[0].date

    overwrite_file(collection.ref_file, metadata, final)

    return True


if __name__ == "__main__":
    update_note_collections()
