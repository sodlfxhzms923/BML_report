"""린 PRD 정적 검사. 종료 코드 0은 통과, 1은 문서 오류, 2는 실행 오류."""
import argparse
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

GUIDE = Path(__file__).resolve().parents[1] / "references" / "prd-section-guide.md"
LINK = re.compile(r"\[((?:MS|[HMEP])\d+)\]\(([^)]*)\)")
LOCATIONS = {
    "H": (1, ("가치 가설", "성장 가설")),
    "M": (5, ("AARRR별 지표",)),
    "E": (6, ("가설별 실험 설계",)),
    "P": (10, ("Pivot 옵션",)),
}
STACK = "계층|선택|선택 근거 (MVP 관점)|검토한 대안|월 비용(예상)|리스크/전환 조건"
LAYERS = "프론트 백엔드/API 데이터 인증 호스팅/배포 분석·실험 CI/CD".split()
SCOPE = "구분|기능|검증 가설|측정 지표|포함·제외 이유|재검토 조건"


def specification():
    rows = re.findall(r"^\| (\d\d-[\w-]+\.md) \| ([^|]+) \|", GUIDE.read_text(encoding="utf-8-sig"), re.M)
    if [name[:2] for name, _ in rows] != [f"{i:02}" for i in range(12)]:
        raise ValueError("참조 문서의 00~11 파일 규격을 읽을 수 없습니다.")
    return [(name, headings.split(" · ")) for name, headings in rows]


def visible(text):
    """예시 코드의 헤딩과 링크는 검사에서 제외한다."""
    fence = ""
    for line in text.splitlines():
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line.strip()):
                fence = ""
        elif match := re.match(r"^ {0,3}(\x60{3,}|~{3,})", line):
            fence = match[1]
        else:
            yield line.rstrip()


def blocks(text, level):
    matches = list(re.finditer(r"^" + "#" * level + r" +(.+)$", text, re.M))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        yield match[1].strip(), text[match.end():end].strip()


def has_id(text, prefix):
    return any(key.rstrip("0123456789") == prefix for key, _ in LINK.findall(text))


def numeric(text):
    # ID, 링크 경로, 기간만 적은 문장을 목표 수치로 인정하지 않는다.
    plain = re.sub(r"\[[^]]*\]\([^)]*\)|(?:MS|[HMEP])\d+", "", text)
    return bool(re.search(r"\d+(?:\.\d+)?\s*(?:%|명|건|회|점|원|배|이상|이하|초과|미만|[↑↓])|[<>≤≥=]\s*\d", plain))


def filled(value):
    return value.strip(" *_") not in ("", "-", "—", "TBD", "TODO", "미정")


def table(body, schema, error):
    columns = schema.split("|")
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line[1:-1].split("|")]
        if cells != columns or not line.endswith("|"):
            continue
        if i + 1 >= len(lines) or not re.fullmatch(r"\|(?:\s*:?-+:?\s*\|){%d}" % len(columns), lines[i + 1]):
            error("표 구분선 누락 또는 열 수 오류")
        rows = []
        for line in lines[i + 2:]:
            if not line.startswith("|"):
                break
            row = [c.strip() for c in line[1:-1].split("|")]
            if not line.endswith("|") or len(row) != len(columns):
                error(f"{len(columns)}열 필요 / 실제 {line}")
                continue
            for title, value in zip(columns, row):
                if not filled(value):
                    error(f"{row[0]} 행의 {title} 값 누락 / 실제 {value!r}")
            rows.append(row)
        if not rows:
            error("표에 데이터 행이 없습니다.")
        return rows
    error(f"필수 표 헤더 누락 / 기대 {schema}")
    return []


def fields(body, names, error):
    pairs = re.findall(r"^([^:\n]+): (.*)$", body, re.M)
    expected = names.split("|")
    found = [k for k, v in pairs if k in expected and filled(v)]
    if found != expected:
        error(f"필수 필드 또는 순서 오류 / 기대 {expected} / 실제 {found}")
    return dict(pairs)


def extra_checks(index, sections, error):
    # 과제 A-3 추가 검사 1. In 기능마다 가설과 지표를 각 열에서 확인한다.
    if index == 3:
        rows = table(sections.get("In/Out 범위", ""), SCOPE, error)
        for kind, feature, hypothesis, metric, *_ in rows:
            if kind not in ("In", "Out"):
                error(f"범위는 In 또는 Out이어야 합니다 / 실제 {kind}")
            if kind == "In" and not (has_id(hypothesis, "H") and has_id(metric, "M")):
                error(f"In 기능 {feature}의 가설 또는 지표 링크 누락")
        if not any(row[0] == "In" for row in rows):
            error("In 기능이 없습니다.")
    # 추가 검사 2. 지표 ID에 포함된 숫자는 목표값에서 제외한다.
    if index in (3, 5):
        title = "MVP 성공 기준" if index == 3 else "목표 수치"
        if not numeric(sections.get(title, "")):
            error(f"{title}에 단위 또는 비교 기호가 있는 수치 필요")
    # 추가 검사 3. 기술 스택의 일곱 계층과 근거·대안을 포함한 모든 셀을 검사한다.
    if index == 8:
        rows = table(sections.get("계층별 기술 스택", ""), STACK, error)
        actual = [row[0] for row in rows]
        if Counter(actual) != Counter(LAYERS):
            error(f"기술 스택 계층 오류 / 기대 {LAYERS} / 실제 {actual}")
    # 추가 검사 4. 마일스톤별 종료 조건과 전환 경로를 검사한다.
    if index == 9:
        for i in range(4):
            key = f"MS{i}"
            values = fields(sections.get(key, ""),
                            "기간|담당자|검증 가설|실험|산출물|종료 조건|Go|No-Go",
                            lambda msg: error(f"{key} {msg}"))
            for field, prefix in [("검증 가설", "H"), ("실험", "E"), ("종료 조건", "M"), ("No-Go", "P")]:
                if not has_id(values.get(field, ""), prefix):
                    error(f"{key} {field}에 {prefix} 링크 필요")
            if not numeric(values.get("종료 조건", "")):
                error(f"{key} 종료 조건에 수치 필요")
    if index == 11:
        cycles = [(k, v) for k, v in blocks(sections.get("BML 사이클 로그", ""), 3) if k.startswith("사이클")]
        for n, (title, body) in enumerate(cycles, 1):
            if title != f"사이클 {n}":
                error(f"사이클 {n} 기대 / 실제 {title}")
            values = fields(body, "날짜|데이터 구분|가설|실험|Build|Measure|Learn|결정|증빙|변경된 섹션",
                            lambda msg: error(f"{title} {msg}"))
            if "Pivot" in values.get("결정", "") and not has_id(values["결정"], "P"):
                error(f"{title} Pivot 결정에 P 링크 필요")


def validate(folder):
    spec = specification()
    errors = []
    definitions = {}
    links = []
    product = None
    files = {p.name for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".md"}
    for name in sorted(files - {name for name, _ in spec}):
        errors.append(f"{name} / 규격 외 Markdown 파일")

    for index, (name, required) in enumerate(spec):
        def error(message):
            errors.append(f"{name} / {message}")

        if name not in files:
            error("필수 파일 누락")
            continue
        lines = list(visible((folder / name).read_text(encoding="utf-8-sig")))
        text = "\n".join(lines)
        meta = fields("\n".join(lines[1:5]), "제품명|버전|최종 수정일|관련 가설 ID", error)
        current = meta.get("제품명", "")
        if not re.fullmatch(r"# " + re.escape(current) + r" — .+", lines[0] if lines else ""):
            error("첫 줄에 '# 제품명 — 문서 제목' 필요")
        if product is None:
            product = current
        if current != product:
            error(f"제품명 불일치 / 기대 {product} / 실제 {current}")
        if not re.fullmatch(r"v\d+\.\d+", meta.get("버전", "")):
            error("버전 형식 오류 / 예시 v1.0")
        day = meta.get("최종 수정일", "")
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            error(f"최종 수정일 오류 / 실제 {day!r}")
        if not re.fullmatch(r"\[H\d+\]\([^)]+\)(?:, \[H\d+\]\([^)]+\))*", meta.get("관련 가설 ID", "")):
            error("관련 가설 ID에 H 링크 필요")

        parts = list(blocks(text, 2))
        actual = [title for title, _ in parts if title in required]
        if actual != required:
            error(f"필수 헤딩 또는 순서 오류 / 기대 {required} / 실제 {actual}")
        for title, body in parts:
            if title in required and not filled(body):
                error(f"{title} 본문 누락")
            if re.fullmatch(r"MS\d+", title):
                if index == 9 and title in required:
                    definitions[title] = name
                else:
                    error(f"{title} 정의 위치 또는 번호 오류")
            for key, content in blocks(body, 3):
                match = re.fullmatch(r"(MS|[HMEP])(\d+)", key)
                if not match:
                    continue
                kind, number = match.groups()
                target, allowed = LOCATIONS.get(kind, (-1, ()))
                if number.startswith("0") or index != target or title not in allowed:
                    error(f"{key} 정의 번호 또는 위치 오류 / 실제 {title}")
                    continue
                if key in definitions:
                    error(f"{key} 중복 정의")
                definitions[key] = name
                if not filled(content):
                    error(f"{key} 본문 누락")
                for prefix in {"H": (), "M": ("H",), "E": ("H", "M"), "P": ("MS", "E", "H", "M")}[kind]:
                    if not has_id(content, prefix):
                        error(f"{key}에서 {prefix} 역참조 누락")
        sections = dict(parts)
        for kind, (target, headings) in LOCATIONS.items():
            if index == target:
                for title in headings:
                    if not re.search(rf"^### {kind}[1-9]\d*$", sections.get(title, ""), re.M):
                        error(f"{title}에 {kind} 정의 필요")
                if kind + "1" not in definitions:
                    error(f"{kind}1부터 정의 필요")
        links.extend((name, key, dest) for key, dest in LINK.findall(text))
        extra_checks(index, sections, error)

    for name, key, dest in links:
        if key not in definitions:
            errors.append(f"{name} / 미정의 ID {key}")
        else:
            expected = f"{definitions[key]}#{key.lower()}"
            if dest != expected:
                errors.append(f"{name} / {key} 링크 오류 / 기대 {expected} / 실제 {dest}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="린 PRD 12개 문서의 구조와 교차 참조를 검사합니다.")
    parser.add_argument("folder", type=Path, nargs="?", default=Path("docs/prd"), help="PRD 폴더")
    parser.add_argument("--save", action="store_true", help="검사 결과를 대상 폴더의 VALIDATION.txt에 저장")
    args = parser.parse_args()
    try:
        errors = validate(args.folder)
        summary = f"검증 실패 / 오류 {len(errors)}건" if errors else "검증 통과 / PRD 12개 파일"
        report = "\n".join([summary, *errors])
        if args.save:
            (args.folder / "VALIDATION.txt").write_text(report + "\n", encoding="utf-8")
        print(report)
        return int(bool(errors))
    except (OSError, ValueError) as exc:
        print(f"검증 실행 오류 / {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
