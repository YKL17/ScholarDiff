from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Finding:
    code: str
    severity: str
    title: str
    message: str
    original: str = ""
    revised: str = ""
    original_line: Optional[int] = None
    revised_line: Optional[int] = None

    def to_dict(self):
        return asdict(self)
