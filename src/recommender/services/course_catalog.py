"""Browse courses by what their handouts say about marks and exams. No model involved.

Weights are reported only when the parsed rows add up to 100. Everything else is
left as ``None`` (not stated), and the source table is always kept for the reader.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from recommender.ingestion.corpus import CorpusError, _read_connection

_CODE = re.compile(r"\b([A-Z]{2,5})[\s_-]*([A-Z]\d{3}[A-Z]?)\b")
_HEADING = re.compile(r"(?im)^[ \t]*(?:\(?[\dIVXa-z]{1,4}[.)][ \t]*)*\(?[a-z]?\)?[ \t]*evaluation[ \t]*(?:scheme|components?|plan|policy|pattern|criteria|details?)?\b.*$")
_NEXT = re.compile(
    r"(?i)^\s*(?:\(?[\dIVXa-z]{1,4}[.)]\s*)*(?:chamber|consultation|notices?|make[- ]?up|attendance\s*(?:policy|:)|grading|"
    r"mid[- ]?sem\w*\s+grading|general\s+instr|academic\s+(?:honesty|integrity)|closed?\s+book\s+(?:test|exam)\w*\s*:|open\s+book\s+(?:test|exam)\w*\s*:|"
    r"instructor|note\s*[:s]|minimum\s+criter|important|course\s+polic|ai\s+policy|nc\s+)"
)
_LETTERHEAD = re.compile(r"(?i)birla\s+institute|pilani\s+campus|AUGS|AGSR|instruction\s+division|academic\W.*(?:division|studies)|^\s*pilani\s*$|please consider|^\s*page\s+\d|^\s*\d{1,2}\s*$")
_PERCENT = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*%")
_BARE = re.compile(r"(?<![\w./:])(\d{1,3}(?:\.\d+)?)(?![\w./:])(?!\s{0,2}(?:min|hour|hr|week|month|out|of|best|day|am\b|pm\b))", re.I)
_PROJECT = re.compile(r"(?i)\bprojects?\b|term\s*paper|seminar|presentation|case\s+stud")


@dataclass(frozen=True)
class CatalogCourse:
    document_id: str
    code: str
    title: str
    instructor: str | None
    page: int | None
    table: str
    components: tuple[tuple[str, float], ...]
    midsem: bool | None
    compre: bool | None
    open_book: bool | None
    project: bool | None

    @property
    def level(self) -> str:
        return "First degree" if self.code.split()[1][0] == "F" else "Higher degree"


def _label(text: str, pattern: str) -> str | None:
    match = re.search(rf"(?im)^\s*(?:\(?[\da-z]{{1,2}}[.)]\s*)*{pattern}\s*[:\-–]+[ \t]*(\S.*)$", text)
    return " ".join(match[1].split()) if match else None


def evaluation_table(pages: list[tuple[int | None, str]]) -> tuple[int | None, str]:
    """Return the page and layout-preserved text of the evaluation scheme."""
    best: tuple[int, int | None, str] | None = None
    for index, (number, text) in enumerate(pages):
        for heading in _HEADING.finditer(text):
            tail = text[heading.start():] + "\n" + (pages[index + 1][1] if index + 1 < len(pages) else "")
            lines, blank = [], 0
            for position, line in enumerate(tail.splitlines()):
                if _LETTERHEAD.search(line):
                    continue
                if position and (_NEXT.match(line) and not _PERCENT.search(line)):
                    break
                blank = 0 if line.strip() else blank + 1
                if blank > 6 or len(lines) > 45:
                    break
                if line.strip():
                    lines.append(line.rstrip())
            body = "\n".join(lines)
            score = len(re.findall(r"(?i)weight|compre|mid[- ]?sem|quiz|%", body))
            if score >= 3 and (best is None or score > best[0]):
                best = (score, number, body)
    if best is None:
        return None, ""
    lines = best[2].splitlines()
    indent = min((len(x) - len(x.lstrip()) for x in lines[1:]), default=0)
    return best[1], "\n".join([lines[0].strip(), *(x[indent:] for x in lines[1:])])


def _name(line: str, stop: int) -> str:
    cell = re.sub(r"^\s*(?:\(?\d{1,2}[.)]?|\(?[a-z][.)]|[•*-])\s+", "", line[:stop])
    cell = re.split(r"\s{3,}", cell.strip())[0]
    return re.sub(r"\s+", " ", cell).strip(" :*-–|(")


def parse_components(table: str) -> tuple[tuple[str, float], ...]:
    """Read (name, weight) rows. Returns nothing unless the weights add up to 100."""
    lines = table.splitlines()[1:]
    header = next((x for x in lines[:6] if re.search(r"(?i)weigh|marks|%", x)), "")
    column = re.search(r"(?i)weigh\w*|marks|\(?%\)?", header)
    centre = (column.start() + column.end()) / 2 if column else None

    def rows(percent: bool) -> list[tuple[str, float]]:
        found: list[tuple[str, float]] = []
        for index, line in enumerate(lines):
            if line == header or re.match(r"(?i)\s*(?:grand\s+)?total\b", line):
                continue
            matches = list((_PERCENT if percent else _BARE).finditer(line))
            if not percent and centre is not None:
                matches = [m for m in matches if abs((m.start(1) + m.end(1)) / 2 - centre) <= 9 and m.start(1) > 6]
            if not matches:
                continue
            match = min(matches, key=lambda m: abs(m.start(1) - centre)) if centre is not None else matches[0]
            name = _name(line, match.start(1))
            above = lines[index - 1] if index else ""
            if not re.match(r"[A-Z]", name) or re.match(r"(?i)(?:hours?|exam\w*|tests?|component)\b", name):
                # The name began on the line above, unless that line is a row of its own.
                start = "" if above == header or _PERCENT.search(above) else _name(above, len(above))
                name = f"{start} {name}".strip() if re.match(r"[A-Z]", start) else name
            name = name.strip(" []*")
            if re.search(r"[A-Za-z]{3}", name):
                found.append((name[:60], float(match[1])))
        return found

    for percent in (True, False):
        if not percent and centre is None:
            continue
        found = rows(percent)
        if any(re.fullmatch(r"(?i)tba|tbd|min\.?|minutes?|marks|hours?", name) for name, _ in found):
            continue  # A date or duration was read as a name, so the rows cannot be trusted.
        if 2 <= len(found) <= 14 and abs(sum(weight for _, weight in found) - 100) < 0.01:
            return tuple(found)
    return ()


def _facts(table: str, components: tuple[tuple[str, float], ...]) -> dict[str, bool | None]:
    names = " ; ".join(name for name, _ in components)

    def stated(pattern: str) -> bool | None:
        if re.search(pattern, names or table, re.I):
            return True
        if components:  # A complete table that adds up to 100 and does not list it.
            return False if not re.search(pattern, table, re.I) else None
        return None

    has_open = bool(re.search(r"(?i)\bopen[\s-]*(?:book|notes?)|\bOB\b|\bCB\s*\+\s*OB\b", table))
    has_closed = bool(re.search(r"(?i)\bclosed?[\s-]*(?:book|notes?)|\bCB\b", table))
    return {
        "midsem": stated(r"mid[\s-]*(?:sem|term)"),
        "compre": stated(r"compre|\bcomp\.?\s*exam|end[\s-]*sem"),
        "open_book": True if has_open else False if has_closed else None,
        "project": stated(_PROJECT.pattern[4:]),
    }


KINDS = (
    ("compre", "Compre", r"compre|\bcomp\.?\s*exam|end[\s-]*sem"),
    ("midsem", "Midsem", r"mid[\s.-]*(?:sem|term|test|exam)"),
    ("lab", "Lab and practical", r"\blab|practical|experiment|workshop|day.to.day"),
    ("quiz", "Quizzes and tests", r"quiz|\btests?\b|tutorial|viva|class\s+assess"),
    ("project", "Projects and assignments", r"project|assign|paper|seminar|presentation|case|report|home|writing|problem"),
)


def kind_of(name: str) -> str:
    return next((key for key, _, pattern in KINDS if re.search(pattern, name, re.I)), "other")


def marks_by_kind(course: CatalogCourse) -> dict[str, float]:
    totals: dict[str, float] = {}
    for name, weight in course.components:
        totals[kind_of(name)] = totals.get(kind_of(name), 0) + weight
    return totals


def build_catalog(database: str | Path) -> tuple[CatalogCourse, ...]:
    if not Path(database).is_file():
        raise CorpusError(f"Corpus database not found: {database}")
    with _read_connection(database) as db:
        rows = db.execute(
            "SELECT d.document_id, d.primary_file_name, p.page_number, p.text FROM documents d "
            "JOIN pages p USING(document_id) WHERE d.document_type='handout' ORDER BY d.document_id, p.page_number"
        ).fetchall()
    documents: dict[tuple[str, str], list[tuple[int | None, str]]] = {}
    for row in rows:
        documents.setdefault((row["document_id"], row["primary_file_name"]), []).append((row["page_number"], row["text"]))
    courses: dict[str, CatalogCourse] = {}
    for (document_id, file_name), pages in documents.items():
        first = pages[0][1]
        code = _CODE.search(file_name) or _CODE.search(first)
        title = _label(first, r"(?:course\s+)?title(?:\s+of\s+the\s+course)?")
        if not code or not title:
            continue
        page, table = evaluation_table(pages)
        components = parse_components(table)
        instructor = _label(first, r"instructor[\s-]*in[\s-]*[- ]?charge(?:\s*\(.*?\))?")
        if instructor:
            instructor = re.split(r"\s*[(;,]|\s+e-?mail", instructor, flags=re.I)[0].strip().title() or None
        course = CatalogCourse(document_id, f"{code[1]} {code[2]}", title.strip(" .").title() if title.isupper() else title.strip(" ."),
                               instructor, page, table, components, **_facts(table, components))
        # Several files can describe one course. Keep the one that says most.
        previous = courses.get(course.code)
        if previous is None or (bool(course.components), len(course.table)) > (bool(previous.components), len(previous.table)):
            courses[course.code] = course
    return tuple(sorted(courses.values(), key=lambda item: item.code))


@lru_cache(maxsize=4)
def _cached(database: str, stamp: int) -> tuple[CatalogCourse, ...]:
    return build_catalog(database)


def load_catalog(database: str | Path) -> tuple[CatalogCourse, ...]:
    """The catalogue for this index, rebuilt when the index file changes."""
    path = Path(database)
    if not path.is_file():
        raise CorpusError(f"Corpus database not found: {database}")
    return _cached(str(path), path.stat().st_mtime_ns)


FILTERS = {
    "no_midsem": ("No midsem", lambda c: c.midsem is False),
    "no_compre": ("No compre", lambda c: c.compre is False),
    "open_book": ("Some open book", lambda c: c.open_book is True),
    "project": ("Has a project", lambda c: c.project is True),
}


def _exam_share(course: CatalogCourse) -> float:
    totals = marks_by_kind(course)
    return totals.get("compre", 0) + totals.get("midsem", 0)


ORDERS = {
    "code": ("Course code", lambda c: (0, c.code)),
    "exams": ("Fewest marks on midsem and compre", lambda c: (not c.components, _exam_share(c), c.code)),
    "project": ("Most marks on projects", lambda c: (not c.components, -marks_by_kind(c).get("project", 0), c.code)),
}


def search_catalog(courses: tuple[CatalogCourse, ...], text: str = "", filters: tuple[str, ...] = (), level: str = "",
                   order: str = "code") -> list[CatalogCourse]:
    """Every word must start a word of the code, title or instructor. Filters keep only what the handout states."""
    words = re.findall(r"[a-z0-9]+", re.sub(r"\b([a-z]{2,5})([a-z]\d{3})", r"\1 \2", text.casefold()))
    found = []
    for course in courses:
        tokens = re.findall(r"[a-z0-9]+", f"{course.code} {course.title} {course.instructor or ''}".casefold())
        if all(any(token.startswith(word) for token in tokens) for word in words) and all(FILTERS[key][1](course) for key in filters if key in FILTERS) \
                and level in ("", course.level):
            found.append(course)
    return sorted(found, key=ORDERS.get(order, ORDERS["code"])[1])
