from dataclasses import dataclass, field
from hashlib import sha256


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


@dataclass(frozen=True)
class Evidence:
    id: str
    document: str
    location: str
    text: str
    kind: str
    sha256: str


@dataclass
class Document:
    name: str
    sha256: str = ""
    format: str = ""
    status: str = "ok"
    evidence: list[Evidence] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)

    def add(self, location: str, text: str, kind: str = "text") -> None:
        if not text.strip():
            return
        if len(self.evidence) >= 50_000 or len(text) > 100_000:
            raise ValueError("Evidence size limit reached")
        h = digest(text.encode("utf-8"))
        key = digest(f"{self.name}\0{self.sha256}\0{location}\0{h}".encode())
        self.evidence.append(Evidence(key, self.name, location, text, kind, h))

    def partial(self, note: str) -> None:
        self.status = "partial"
        if note not in self.limitations:
            self.limitations.append(note)
