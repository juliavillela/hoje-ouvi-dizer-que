import argparse
import datetime
import re
from pathlib import Path

from pydantic import BaseModel

from auto.constants import *
from auto.paths import paths
from auto.utils import parse_md_file
from auto.write_md.write import md_quote_block, overwrite_file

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

# marcadores que definem trechos de caderno a serem extraídos
snippet_start = start_pttrn + internal_link_pttrn
snippet_end = r"^-----$"

# marcadores do trecho de ref files que podem ser sobrecritos
snippet_marker_start = r"^%%start-caderno%%$"
snippet_marker_end = r"^%%end-caderno%%$"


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

    def as_md_block(self):
        if self.content:
            title = f"{self.date.day}/{self.date.month}/{self.date.year}[[{self.src_file.relative_to(paths.vault_dir)}|*]]"
            return md_quote_block(
                "note", title, clean_content(self.content), collapse=False
            )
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
    end=re.compile(snippet_end, flags=re.MULTILINE),
)


note_snippet_markers = Extractor(
    start=re.compile(snippet_marker_start, flags=re.MULTILINE),
    end=re.compile(snippet_marker_end, flags=re.MULTILINE),
)


def update_note_collections(dry_run=False, auto_create=False):
    all = find_snippets_in_notes(NOTE.folder_path)
    groups = collect_by_ref(all)
    print(
        f"  foram encontrados {len(all)} snippets em {len(groups)} arquivos de coleção"
    )
    for name, collection in groups.items():
        if not dry_run:
            success = update_ref_file(collection, auto_create)
            if success:
                print(f"    ✓{name}")
                collection.last_update = datetime.datetime.now()
            else:
                print(f"    ❌{name}")
    fill_report(COLLECTION_FILE, groups, dry_run, auto_create)


def clean_content(content: str) -> str:
    """
    Remove linhas vazias do texto. polêmico.
    Quebra algumas formatações (blocks separados viram uma coisa só)
    """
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
                messages.append("arquivo não encontrado")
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


def fill_report(path: Path, groups: dict, dry_run, auto_create):
    """
    Preenche arquivo interno resumindo status de note_collections.
    """
    metadata = {
        "created": datetime.datetime.now(),
        "dry_run": dry_run,
        "auto_create": auto_create,
    }

    content = []

    for k, v in groups.items():
        content.append(v.as_md(k))

    content = "\n\n".join(content)

    overwrite_file(path, metadata, content)


def auto_create_file_from_type(file_type: FileType, name_stem: str) -> Path | None:
    """
    Cria arquivo a partir de template. Clona o conteúdo do template para dentro do arquivo.

    - file_type: tipo de arquivo a ser criado. Daqui será deduzido o path do arquivo
    e o template a ser clonado.
    - name_stem: nome do arquivo, sem suffixo.

    returns:
    - Path: path do arquivo, se tudo der certo.
    - None: se algo der errado
    """
    if not file_type.folder_path or file_type.template_path:
        return None

    path = Path(file_type.folder_path, f"{name_stem}.md")
    assert not path.exists()

    template = parse_md_file(file_type.template_path)
    metadata = template.metadata

    overwrite_file(path, metadata, template.content, create=True)
    return path


def deduce_file_type_from_name(name_stem: str) -> FileType | None:
    matches = []
    for type in PAGE_TYPES:
        if re.match(type.prefix_pattern, name_stem):
            matches.append(type)

    if len(matches) == 1:
        return matches[0]
    return None


def auto_create_ref_file(collection: NoteCollection) -> bool:
    f_name = collection.snippets[0].ref_file_name
    f_type = deduce_file_type_from_name(collection.snippets[0].ref_file_name)
    if f_type and f_name:
        new_file = auto_create_file_from_type(f_type, f_name)
        if new_file:
            collection.ref_file = new_file
            return True
    return False


def update_ref_file(collection: NoteCollection, auto_create=False):
    if not collection.ref_file:
        if auto_create and not auto_create_ref_file(collection):
            collection.messages.append("Não foi possível auto-criar arquivo")
        return False

    post = parse_md_file(collection.ref_file)
    content = post.content

    (start, end) = note_snippet_markers.find_all(content)

    if len(start) != 1 or len(end) != 1:
        collection.messages.append(
            f"A quantidade de marcadores encontrada não está correta -> start: {len(start)}; end: {len(end)}"
        )
        return False

    start = start[0]
    end = end[0]

    before = content[: start.end()]
    after = content[end.start() :]

    collection.snippets.sort(key=lambda s: s.date, reverse=True)

    snippets = "\n".join([s.as_md_block() for s in collection.snippets])

    final = f"{before}\n{snippets}\n{after}"

    metadata = post.metadata

    # atualizar `modified` para a data do último snippet
    # exceto se a data inserida já for mais recente (edições manuais ao restante do arquivo)
    updated = metadata.get(MODIFIED_FIELD.name)
    most_recent_snippet = collection.snippets[0].date

    if not updated or most_recent_snippet > updated:
        metadata[MODIFIED_FIELD.name] = collection.snippets[0].date

    # corrige `created` se necessário
    created = metadata.get(CREATED_FIELD.name)
    oldest_snippet = collection.snippets[-1].date

    # caso {{date}}
    # caso de snippet ser mais antigo que atual created
    if created == "{{date}}" or created > oldest_snippet:
        metadata[CREATED_FIELD.name] = oldest_snippet

    overwrite_file(collection.ref_file, metadata, final)

    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Atualiza arquivos de coleção a partir de notas"
    )
    parser.add_argument(
        "--create",
        action="store_true",
        help="tenta criar arquivos de ref citados que ainda não existem",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Varre as notas e agrupa, atualiza collections.md, mas não mexe nos arquivos de coleção",
    )
    args = parser.parse_args()

    if args.dry_run and args.create:
        parser.error(
            "auto_create and dry_run são incompatíveis. apenas um pode ser verdadeiro"
        )

    print(
        f"---- atualizando arquivos de coleção. dry_run: {args.dry_run} | auto_create: {args.create}"
    )
    update_note_collections(dry_run=args.dry_run, auto_create=args.create)
