"""린 PRD 정적 검사. 종료 코드 0은 통과, 1은 검사 또는 저장 실패."""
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


TEMPLATES = GUIDE.parents[1] / "assets" / "prd-templates"
RULES = {
    "B01": "파일 수와 파일명", "B02": "필수 헤딩과 본문", "B03": "제목과 공통 정보",
    "B04": "ID 정의와 중복", "B05": "교차 참조와 필수 연결", "B06": "가치·성장 가설",
    "B07": "BML 로그 형식", "R01": "MVP 범위와 가설", "R02": "기술 스택 7계층 6열",
    "R03": "마일스톤과 전환 조건", "R04": "실행 지표별 목표와 측정",
    "R05": "역할별 투입량과 마일스톤", "R06": "실험별 표본·기간·판정 기준",
}


def specification():
    rows = re.findall(r"^\| (\d\d-[\w-]+\.md) \| ([^|]+) \|", GUIDE.read_text(encoding="utf-8-sig"), re.M)
    if [name[:2] for name, _ in rows] != [f"{i:02}" for i in range(12)]:
        raise ValueError("참조 문서의 00~11 파일 규격을 읽을 수 없습니다.")
    return [(name, headings.split(" · ")) for name, headings in rows]


def visible(text):
    """예시 코드의 헤딩과 링크는 검사에서 제외한다."""
    fence = ""
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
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


def ids(text, prefix, targets):
    """올바른 파일과 앵커에 연결된 정의만 유효한 참조로 센다."""
    return {key for key, dest in LINK.findall(text)
            if key.rstrip("0123456789") == prefix and targets.get(key) == dest}


def numeric(text):
    # ID, 링크 경로, 기간만 적은 문장을 목표 수치로 인정하지 않는다.
    plain = re.sub(r"\[[^]]*\]\([^)]*\)|(?:MS|[HMEP])\d+", "", text)
    plain = re.sub(r"\d+\s*명\s*(?:중|기준|대상)", "", plain)
    return bool(re.fullmatch(r"\s*\d+(?:\.\d+)?\s*", plain) or
                re.search(r"\d+(?:\.\d+)?\s*(?:%|명|건|회|점|원|배|초|분|시간|이상|이하|초과|미만|[↑↓])|[<>≤≥=]\s*\d", plain))


def filled(value):
    return "{{" not in value and value.strip(" *_") not in ("", "-", "—", "TBD", "TODO", "미정")


def table(body, schema, error, optional=()):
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
                if title not in optional and not filled(value):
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


def check_documents(folder, spec, issues):
    """기본 규칙. 모든 정의를 모은 후에 순방향 링크까지 검사한다."""
    files = {p.name for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".md"}
    docs, targets, references = [], {}, []
    product = None
    for name in sorted(files - {name for name, _ in spec}):
        issues["B01"].append(f"{name} / 규격 외 Markdown 파일")

    for index, (name, required) in enumerate(spec):
        def fail(rule, message):
            issues[rule].append(f"{name} / {message}")

        template = (TEMPLATES / name).read_text(encoding="utf-8-sig")
        if [k for k, _ in blocks(template, 2)] != required:
            fail("B02", "assets/prd-templates의 헤딩과 참조 문서 불일치")
        docs.append({})
        if name not in files:
            fail("B01", "필수 파일 누락")
            continue
        try:
            lines = list(visible((folder / name).read_text(encoding="utf-8-sig")))
        except (OSError, UnicodeError) as exc:
            fail("B01", f"UTF-8 파일 읽기 실패 / {exc}")
            continue
        text = "\n".join(lines)
        meta = fields("\n".join(lines[1:5]), "제품명|버전|최종 수정일|관련 가설 ID",
                      lambda msg: fail("B03", "상단 / " + msg))
        current = meta.get("제품명", "")
        if not lines or not re.fullmatch(r"# " + re.escape(current) + r" — .+", lines[0]):
            fail("B03", "첫 줄에 '# 제품명 — 문서 제목' 필요")
        if product is None:
            product = current
        if current != product:
            fail("B03", f"제품명 불일치 / 기대 {product} / 실제 {current}")
        if not re.fullmatch(r"v\d+\.\d+", meta.get("버전", "")):
            fail("B03", "버전 형식 오류 / 예시 v1.0")
        day = meta.get("최종 수정일", "")
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            fail("B03", f"최종 수정일 오류 / 실제 {day!r}")
        if not re.fullmatch(r"\[H\d+\]\([^)]+\)(?:, \[H\d+\]\([^)]+\))*", meta.get("관련 가설 ID", "")):
            fail("B03", "관련 가설 ID에 H 링크 필요")

        parts = list(blocks(text, 2))
        docs[index] = dict(parts)
        actual = [title for title, _ in parts]
        if actual != required:
            fail("B02", f"필수 헤딩 또는 순서 오류 / 기대 {required} / 실제 {actual}")
        for title, body in parts:
            if not filled(body):
                fail("B02", f"{title} 본문 누락 또는 미입력 양식")
            if re.fullmatch(r"MS\d+", title):
                if index != 9 or title not in required or title in targets:
                    fail("B04", f"{title} 중복 또는 위치 오류")
                else:
                    targets[title] = f"{name}#{title.lower()}"
            for key, content in blocks(body, 3):
                match = re.fullmatch(r"(MS|[HMEP])(\d+)", key)
                if not match:
                    continue
                kind, number = match.groups()
                target, allowed = LOCATIONS.get(kind, (-1, ()))
                if number.startswith("0") or index != target or title not in allowed:
                    fail("B04", f"{title} / {key} 정의 번호 또는 위치 오류")
                    continue
                if key in targets:
                    fail("B04", f"{title} / {key} 중복 정의")
                targets[key] = f"{name}#{key.lower()}"
                if not filled(content):
                    fail("B04", f"{key} 본문 누락")
        for kind, (target, headings) in LOCATIONS.items():
            if index == target:
                for title in headings:
                    if not re.search(rf"^### {kind}[1-9]\d*$", docs[index].get(title, ""), re.M):
                        fail("B06" if kind == "H" else "B04", f"{title}에 {kind} 정의 필요")
                if kind + "1" not in targets:
                    fail("B04", f"{kind}1부터 정의 필요")
        location = "상단"
        for line in lines:
            if line.startswith("#"):
                location = line.lstrip("# ")
            references.extend((name, location, key, dest) for key, dest in LINK.findall(line))
            if not re.fullmatch(r"#{2,3} (?:MS|[HMEP])\d+", line):
                plain = re.sub(r"\[[^]]*\]\([^)]*\)", "", line)
                # 09의 GitHub Milestone 이름은 링크와 별도로 MS 번호로 시작한다.
                if index == 9 and location == "GitHub Milestones/Projects 매핑":
                    plain = re.sub(r"^\|\s*\|\s*MS[0-3]\b", "", plain)
                for key in re.findall(r"(?<![a-zA-Z0-9])(?:MS|[HMEP])\d+(?![a-zA-Z0-9])", plain):
                    references.append((name, location, key, None))

    for name, location, key, dest in references:
        if key not in targets:
            issues["B05"].append(f"{name} / {location} / 미정의 ID {key}")
        elif dest != targets[key]:
            issues["B05"].append(f"{name} / {location} / {key} 링크 필요 / 기대 {targets[key]}")
    return docs, targets


def check_links(docs, targets, report):
    experiments = {}
    for kind, required in (("M", ["H"]), ("E", ["H", "M"]), ("P", ["MS", "E", "H", "M"])):
        index, (heading,) = LOCATIONS[kind]
        for key, body in blocks(docs[index].get(heading, ""), 3):
            if key in targets:
                if kind == "E":
                    experiments[key] = body
                for prefix in required:
                    if not ids(body, prefix, targets):
                        report("B05", index, f"{heading} / {key}에 {prefix} 역참조 필요")

    def error(msg):
        report("B05", 1, "가설별 추적 표 / " + msg)

    rows = table(docs[1].get("가장 위험한 가정 순위", ""),
                 "가설|지표|03 기능|04 요구사항|실험|마일스톤|Pivot 옵션", error)
    covered = set()
    for row in rows:
        for col, prefix in [(0, "H"), (1, "M"), (4, "E"), (5, "MS"), (6, "P")]:
            if not ids(row[col], prefix, targets):
                error(f"{row[0]} 행의 {prefix} 링크 누락")
        hypotheses = ids(row[0], "H", targets)
        covered.update(hypotheses)
        for experiment in ids(row[4], "E", targets):
            body = experiments.get(experiment, "")
            for prefix, expected in (("H", hypotheses), ("M", ids(row[1], "M", targets))):
                missing = expected - ids(body, prefix, targets)
                if missing:
                    error(f"{experiment}의 06 정의에 {', '.join(sorted(missing))} 연결 누락")
    for key in sorted(targets):
        if key.startswith("H") and key not in covered:
            error(f"{key} 검증 경로 누락")


def check_log(sections, error, targets):
    cycles = [(k, v) for k, v in blocks(sections.get("BML 사이클 로그", ""), 3) if k.startswith("사이클")]
    for n, (title, body) in enumerate(cycles, 1):
        if title != f"사이클 {n}":
            error(f"사이클 {n} 기대 / 실제 {title}")
        values = fields(body, "날짜|데이터 구분|가설|실험|Build|Measure|Learn|결정|증빙|변경된 섹션",
                        lambda msg: error(f"{title} {msg}"))
        for field, kind in (("가설", "H"), ("실험", "E"), ("Measure", "M"), ("결정", "MS")):
            if not ids(values.get(field, ""), kind, targets):
                error(f"{title} / {field}에 {kind} 링크 필요")
        if "Pivot" in values.get("결정", "") and not ids(values["결정"], "P", targets):
            error(f"{title} Pivot 결정에 P 링크 필요")


# 자체 규칙 R01~R06
def check_mvp(sections, error, targets):
    rows = table(sections.get("In/Out 범위", ""), SCOPE, error)
    for kind, feature, hypothesis, metric, *_ in rows:
        if kind not in ("In", "Out"):
            error(f"범위는 In 또는 Out이어야 합니다 / 실제 {kind}")
        if kind == "In" and not (ids(hypothesis, "H", targets) and ids(metric, "M", targets)):
            error(f"In 기능 {feature}의 유효한 가설 또는 지표 링크 누락")
    if not any(row[0] == "In" for row in rows):
        error("In/Out 범위에 In 기능이 없습니다.")
    if not numeric(sections.get("MVP 성공 기준", "")):
        error("MVP 성공 기준에 수치 필요")


def check_stack(sections, error, targets):
    rows = table(sections.get("계층별 기술 스택", ""), STACK, error)
    actual = [row[0] for row in rows]
    if Counter(actual) != Counter(LAYERS):
        error(f"기술 스택 계층 오류 / 기대 {LAYERS} / 실제 {actual}")


def check_milestones(sections, error, targets):
    for i in range(4):
        key = f"MS{i}"
        values = fields(sections.get(key, ""),
                        "기간|담당자|검증 가설|실험|산출물|종료 조건|Go|No-Go",
                        lambda msg: error(f"{key} {msg}"))
        for field, prefix in [("검증 가설", "H"), ("실험", "E"), ("종료 조건", "M"), ("No-Go", "P")]:
            if not ids(values.get(field, ""), prefix, targets):
                error(f"{key} {field}에 유효한 {prefix} 링크 필요")
        if not numeric(values.get("종료 조건", "")):
            error(f"{key} 종료 조건에 수치 필요")


def check_metrics(sections, error, targets):
    classes = table(sections.get("Actionable vs Vanity", ""),
                    "지표|구분|판단에 미치는 영향 또는 참고용인 이유", error)
    goals = table(sections.get("목표 수치", ""), "지표|기준선 또는 측정 계획|최소 표본|목표 수치|기한과 근거", error)
    methods = table(sections.get("측정 방법", ""),
                    "지표|이벤트와 발생 조건|수집 도구|중복·누락 처리|집계 주기와 담당", error)
    active = {k for ref, kind, _ in classes if kind.strip("* ").lower() == "actionable"
              for k in ids(ref, "M", targets)}
    if not active:
        error("Actionable vs Vanity / 유효한 Actionable 지표가 최소 1개 필요")
    for key in sorted(active):
        if not any(key in ids(row[0], "M", targets) and numeric(row[3]) for row in goals):
            error(f"목표 수치 / {key}의 수치 목표 누락")
        if not any(key in ids(row[0], "M", targets) and all(map(filled, row[1:])) for row in methods):
            error(f"측정 방법 / {key}의 측정 정보 누락")


def check_team(sections, error, targets):
    rows = table(sections.get("역할과 책임", ""), "역할|책임|필요 역량|주당 시간|FTE|담당 마일스톤",
                 error, optional=("주당 시간", "FTE"))
    for role, _, _, hours, fte, milestone in rows:
        if not any(re.fullmatch(r"(?:주\s*)?\d+(?:\.\d+)?\s*(?:시간|h|FTE)?", s, re.I)
                   and re.search("[1-9]", s) for s in (hours, fte)):
            error(f"역할과 책임 / {role}에 양수인 주당 시간 또는 FTE 필요")
        if not ids(milestone, "MS", targets):
            error(f"역할과 책임 / {role} 담당 마일스톤 링크 누락")


def check_experiments(sections, error, targets):
    samples = table(sections.get("표본 크기와 기간", ""),
                    "실험|모집 대상과 방식|최소 유효 표본과 근거|제외 기준|모집·제공 기간|관찰 시작점과 기간", error)
    limits = table(sections.get("판단 기준", ""),
                   "실험|지표|통과|실패|경계 구간·표본 부족 시 조치", error)
    for key, body in blocks(sections.get("가설별 실험 설계", ""), 3):
        if key not in targets:
            continue
        matched = [r for r in samples if key in ids(r[0], "E", targets)]
        if not matched:
            error(f"표본 크기와 기간 / {key} 행 누락")
        for row in matched:
            if not re.search(r"(?<!\d)[1-9]\d*\s*(?:명|건|개|팀|$)", row[2]):
                error(f"표본 크기와 기간 / {key} 표본 수 누락")
            window = row[5]
            if not (re.search(r"[1-9]\d*\s*(?:일|주|개월|시간|분)", re.sub(r"\d{4}-\d\d-\d\d", "", window))
                    or len(re.findall(r"\d{4}-\d\d-\d\d", window)) >= 2):
                error(f"표본 크기와 기간 / {key} 관찰 기간 누락")
        for metric in sorted(ids(body, "M", targets)):
            rows = [r for r in limits if key in ids(r[0], "E", targets) and metric in ids(r[1], "M", targets)]
            if not rows or any(not numeric(r[2]) or not numeric(r[3]) for r in rows):
                error(f"판단 기준 / {key} {metric} 통과·실패 수치 필요")


def validate(folder):
    issues = {rule: [] for rule in RULES}
    spec = specification()
    docs, targets = check_documents(folder, spec, issues)

    def report(rule, index, message):
        issues[rule].append(f"{spec[index][0]} / {message}")

    check_links(docs, targets, report)
    for rule, index, check in [
        ("B07", 11, check_log), ("R01", 3, check_mvp), ("R02", 8, check_stack),
        ("R03", 9, check_milestones), ("R04", 5, check_metrics),
        ("R05", 7, check_team), ("R06", 6, check_experiments),
    ]:
        check(docs[index], lambda msg: report(rule, index, msg), targets)
    return issues


def render(issues):
    lines = ["문서 형식과 연결만 검사합니다. 실험의 진실성과 사업적 타당성은 별도 검토가 필요합니다."]
    for rule, problems in issues.items():
        lines.append(f"[{'FAIL' if problems else 'PASS'}] {rule} {RULES[rule]}")
        lines.extend(f"  {rule} / {msg}" for msg in problems)
    failed = sum(bool(problems) for problems in issues.values())
    lines.append(f"전체 {len(issues)}개 / 성공 {len(issues) - failed}개 / 실패 {failed}개")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="린 PRD 12개 문서의 구조와 교차 참조를 검사합니다.")
    parser.add_argument("folder", type=Path, nargs="?", default=Path("docs/prd"), help="PRD 폴더")
    parser.add_argument("--save", action="store_true", help="이전 호출 방식과 호환됩니다. 결과는 항상 저장합니다.")
    args = parser.parse_args()
    try:
        args.folder.mkdir(parents=True, exist_ok=True)
        issues = validate(args.folder)
        report = render(issues)
        (args.folder / "VALIDATION.txt").write_text(report, encoding="utf-8")
        print(report, end="")
        return int(any(issues.values()))
    except (OSError, ValueError) as exc:
        print(f"[FAIL] 실행 또는 저장 오류 / {exc}\n전체 1개 / 성공 0개 / 실패 1개", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
