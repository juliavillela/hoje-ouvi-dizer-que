from pathlib import Path

import frontmatter


# ---- blocos de formatação do obsidian
def md_quote_block(
    type: str, heading: str, content: str, collapse: bool = False
) -> str:
    """
    Retorna string formatada para ser um bloco de quote do obsidian
    """
    block = [f">[!{type}]{'-' if collapse else ''} {heading}"]

    paragraphs = content.split("\n")
    paragraphs = [f">{p}" for p in paragraphs]

    block.extend(paragraphs)
    return "\n".join(block) + "\n"


def overwrite_file(file_path: Path, metadata: dict, body: str, create=False) -> None:
    """
    reescreve um arquivo inteiro.
    """
    # checagem de validade
    if "content" in metadata:
        raise ValueError(
            f"keyword protegida `content` está nos metadados para arquivo {file_path}"
        )
    assert file_path.suffix == ".md"
    if not file_path.is_file() and not create:
        raise ValueError(f"path {file_path} não é um arquivo válido.")
    # montar conteudo e sobrescrever
    content = frontmatter.Post(**metadata, content=body)
    with open(file_path, "w") as md:
        frontmatter.dump(content, md)
