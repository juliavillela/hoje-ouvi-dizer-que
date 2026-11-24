from pathlib import Path

import frontmatter


def parse_md_file(file: Path) -> frontmatter.Post:
    with open(file, "r") as read_file:
        parsed = frontmatter.loads(read_file.read())
        return parsed
