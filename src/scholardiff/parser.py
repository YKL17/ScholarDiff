import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Sentence:
    text: str
    line: int


def read_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def normalize_latex(text: str) -> str:
    text = re.sub(r"%.*", "", text)
    text = re.sub(r"\\(?:textbf|textit|emph|underline)\{([^{}]*)\}", r"\1", text)
    text = text.replace("~", " ")
    return text


def split_sentences(text: str) -> list[Sentence]:
    text = normalize_latex(text)
    sentences: list[Sentence] = []
    # Deliberately simple and predictable for an MVP. Preserve line numbers.
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("\\begin{") or line.startswith("\\end{"):
            continue
        chunks = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\\])", line)
        for chunk in chunks:
            chunk = chunk.strip()
            if len(chunk) >= 3:
                sentences.append(Sentence(chunk, line_no))
    return sentences
