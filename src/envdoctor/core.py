"""Core checks for envdoctor: diagnose a .env file without printing secrets."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PLACEHOLDERS = {
    "", "changeme", "change-me", "xxx", "xxxx", "todo", "your-key-here",
    "your_key_here", "replace-me", "example", "placeholder", "secret",
    "password", "123456", "test",
}
_SECRET_HINTS = ("KEY", "SECRET", "TOKEN", "PASSWORD", "PASSWD", "PRIVATE", "AUTH")


@dataclass
class Issue:
    level: str  # "error" or "warning"
    code: str
    line: int | None
    key: str | None
    message_en: str
    message_id: str

    def message(self, lang: str) -> str:
        return self.message_id if lang == "id" else self.message_en


@dataclass
class Report:
    issues: list[Issue] = field(default_factory=list)
    keys: list[str] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "warning"]

    @property
    def score(self) -> int:
        return max(0, 100 - 15 * len(self.errors) - 5 * len(self.warnings))


def parse_keys(text: str) -> list[str]:
    """Return the keys defined in .env text, in order, duplicates kept."""
    keys: list[str] = []
    for raw in text.splitlines():
        line = raw.strip().removeprefix("export ").strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        keys.append(line.split("=", 1)[0].strip())
    return keys


def check(text: str, example_text: str | None = None) -> Report:
    """Check .env *text*; optionally compare keys against a .env.example."""
    report = Report()
    seen: dict[str, int] = {}

    if text.startswith("\ufeff"):
        report.issues.append(Issue(
            "warning", "bom", 1, None,
            "file starts with a UTF-8 BOM, some parsers choke on it",
            "file diawali BOM UTF-8, sebagian parser gagal membacanya",
        ))
        text = text.lstrip("\ufeff")

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        body = line.removeprefix("export ").strip()
        if "=" not in body:
            report.issues.append(Issue(
                "error", "no-equals", number, None,
                "line has no '=', it will be ignored or crash the parser",
                "baris tanpa '=', akan diabaikan atau membuat parser error",
            ))
            continue
        key, _, value = body.partition("=")
        if key != key.strip() or value != value.strip():
            report.issues.append(Issue(
                "warning", "spaces-around-equals", number, key.strip(),
                "spaces around '=' — some parsers keep them in the value",
                "ada spasi di sekitar '=', sebagian parser menyimpannya ke nilai",
            ))
        key = key.strip()
        value = value.strip()
        report.keys.append(key)

        if not _KEY_RE.match(key):
            report.issues.append(Issue(
                "error", "invalid-key", number, key,
                f"key {key!r} is not a valid variable name (letters, digits, _)",
                f"kunci {key!r} bukan nama variabel yang valid (huruf, angka, _)",
            ))
            continue
        if key in seen:
            report.issues.append(Issue(
                "error", "duplicate", number, key,
                f"{key} is defined again (first on line {seen[key]}); "
                "the last value silently wins",
                f"{key} didefinisikan lagi (pertama di baris {seen[key]}); "
                "nilai terakhir yang diam-diam dipakai",
            ))
        seen.setdefault(key, number)

        quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'"
        inner = value[1:-1] if quoted else value
        if not quoted and " #" in value:
            report.issues.append(Issue(
                "warning", "inline-comment", number, key,
                "unquoted value contains ' #': many parsers treat the rest "
                "as a comment and truncate the value",
                "nilai tanpa tanda kutip mengandung ' #': banyak parser "
                "menganggap sisanya komentar dan memotong nilainya",
            ))
        if not quoted and " " in inner:
            report.issues.append(Issue(
                "warning", "unquoted-space", number, key,
                "value contains spaces but is not quoted",
                "nilai mengandung spasi tapi tidak diapit tanda kutip",
            ))
        if inner.lower() in _PLACEHOLDERS:
            report.issues.append(Issue(
                "error" if inner == "" else "warning",
                "empty" if inner == "" else "placeholder",
                number, key,
                f"{key} is empty" if inner == "" else
                f"{key} still holds a placeholder value",
                f"{key} kosong" if inner == "" else
                f"{key} masih berisi nilai contoh/placeholder",
            ))
        elif any(h in key.upper() for h in _SECRET_HINTS) and len(inner) < 12:
            report.issues.append(Issue(
                "warning", "short-secret", number, key,
                f"{key} looks like a secret but is only {len(inner)} characters",
                f"{key} terlihat seperti rahasia tapi hanya {len(inner)} karakter",
            ))

    if example_text is not None:
        expected = parse_keys(example_text)
        for key in expected:
            if key not in seen:
                report.issues.append(Issue(
                    "error", "missing", None, key,
                    f"{key} is in the example file but missing here",
                    f"{key} ada di file contoh tapi tidak ada di sini",
                ))
        for key, line_no in seen.items():
            if key not in expected:
                report.issues.append(Issue(
                    "warning", "extra", line_no, key,
                    f"{key} is not in the example file (typo, or update the example)",
                    f"{key} tidak ada di file contoh (salah ketik, atau perbarui contohnya)",
                ))
    return report
