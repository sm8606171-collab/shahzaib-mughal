"""
Loads every .md file from the knowledge base directory.
"""
import os
from dataclasses import dataclass


@dataclass
class MarkdownDoc:
    filename: str
    text: str


def load_markdown_files(kb_dir: str) -> list[MarkdownDoc]:
    docs: list[MarkdownDoc] = []
    if not os.path.isdir(kb_dir):
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    for name in sorted(os.listdir(kb_dir)):
        if not name.lower().endswith(".md"):
            continue
        path = os.path.join(kb_dir, name)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        docs.append(MarkdownDoc(filename=name, text=text))

    if not docs:
        raise ValueError(f"No markdown files found in {kb_dir}")
    return docs
