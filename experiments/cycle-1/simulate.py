"""Task Compass 가상 실험 전용. 실측 자료를 읽지 않으며 실제 사용자 반응을 나타내지 않는다."""
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median

SEED = 20261212
OUTPUT = Path(__file__).with_name("simulated-results.csv")
KST = timezone(timedelta(hours=9))
# 과제 수, 수기 정리 습관, 기존 선택 기준, 건별 비교 초, 건별 입력 초, 가용 분
PROFILES = [
    (3, "종이 수첩", "마감", 8, 18, 45),
    (5, "메신저 메모", "짧은순", 21, 12, 90),
    (4, "주간 플래너", "중요도", 12, 16, 120),
    (7, "강의 공지 대조", "마감", 24, 14, 60),
    (3, "휴대폰 체크리스트", "짧은순", 9, 22, 30),
    (6, "강의별 노트", "중요도", 18, 12, 180),
    (4, "달력 직접 기입", "마감", 11, 15, 75),
    (8, "분산된 공지와 메모", "중요도", 25, 17, 150),
    (5, "포스트잇", "짧은순", 15, 20, 45),
    (6, "스프레드시트 수기 입력", "마감", 14, 10, 100),
]
WEIGHT = {"상": 120, "중": 60, "하": 0}
CASES = [
    ("기본", 1, 0, 0), ("입력 25% 단축", .75, 0, 0),
    ("입력 25% 증가", 1.25, 0, 0), ("추천 수용 -20%p", 1, -.2, 0),
    ("추천 수용 +20%p", 1, .2, 0), ("착수 확인 -20%p", 1, 0, -.2),
    ("착수 확인 +20%p", 1, 0, .2),
]


def simulate(entry_factor=1, accept_delta=0, start_delta=0):
    rng = random.Random(SEED)
    rows = []
    for i, (n, habit, strategy, compare, entry, budget) in enumerate(PROFILES):
        invite = datetime(2026, 12, 1 + i % 6, 9, tzinfo=KST)
        opened = invite + timedelta(hours=rng.randint(1, 156))
        # 각 건의 마감은 비교 시작 시각 기준이다. 두 조건에서 같은 과제 정보를 사용한다.
        tasks = [(rng.choice([4, 6, 8, 10, 12, 18, 24, 36, 48, 72]) * 60,
                  rng.choice([20, 30, 45, 60, 90, 120, 150, 180, 240]),
                  rng.choice(["상", "중", "하"])) for _ in range(n)]

        def manual(j):
            due, minutes, level = tasks[j]
            return {"마감": due, "짧은순": minutes, "중요도": -WEIGHT[level]}[strategy], due, j

        def score(j):
            due, minutes, level = tasks[j]
            return due - minutes - WEIGHT[level], due, j

        initial = min(range(n), key=manual)
        ranking = sorted(range(n), key=score)
        top = ranking[0]
        conflict = initial != top
        too_long = tasks[top][1] > budget
        read = rng.randint(4, 8) * n
        manual_time = read + compare * n + 3 * n * (n - 1) // 2 + 8
        typing = entry * n * entry_factor
        correction = 12 if rng.random() < .3 else 0
        review = 4 + 2 * n + 8 * conflict
        decision = 5 + 6 * too_long
        total = read + typing + correction + 1 + review + decision
        gain = (manual_time - total) / manual_time * 100

        # 모든 조건에서 같은 수와 순서로 난수를 뽑아 민감도 분석 시 입력을 고정한다.
        u, v = rng.random(), rng.random()
        delay = rng.randint(1, 45)
        accept = max(0, min(1, .75 - .4 * too_long + accept_delta))
        chosen = top if not conflict or u < accept else initial
        position = ranking.index(chosen) + 1
        probability = max(0, min(1, .85 - .20 * (tasks[chosen][1] > budget) + start_delta))
        at = opened + timedelta(seconds=total, minutes=delay)
        started = v < probability and at < opened + timedelta(minutes=tasks[chosen][0])
        hit = started and position == 1 and n >= 2 and invite <= at < invite + timedelta(hours=168)

        satisfaction = 3 + int(gain >= 10) - int(gain <= -10) + int(chosen == top) - int(too_long)
        reaction = ("다시 입력하는 시간이 길다" if gain <= -10 else
                    "후보를 비교하는 수고가 줄었다" if gain >= 10 else "시간 차이가 작다")
        reaction += " / " + ("가용 시간보다 긴 과제가 먼저 나온다" if too_long else
                             "원래 순서를 선호한다" if conflict and chosen != top else "추천 순서를 수용한다")
        details = " | ".join(
            f"{j+1}:{(opened+timedelta(minutes=d)).isoformat(timespec='minutes')}/{m}/{level}"
            for j, (d, m, level) in enumerate(tasks))
        rows.append({
            "자료구분": "가상 시뮬레이션", "코드": f"SIM{i+1:02}", "가설": "H1", "실험": "E1",
            "단계": "MS0", "초대경로": "수업 지인" if i < 6 else "학과 게시판",
            "초대_KST": invite.isoformat(), "비교시작_KST": opened.isoformat(),
            "관리습관": habit, "기존기준": strategy, "가용분": budget, "과제수": n,
            "과제번호:마감KST/예상분/중요도": details,
            "기존선택": initial+1, "추천순서": ">".join(str(j+1) for j in ranking),
            "최종선택": chosen+1, "선택순위": position, "착수확인_KST": at.isoformat() if started else "",
            "M2충족": int(hit), "기존초": manual_time, "정보확인초": read,
            "입력초": typing, "수정초": correction, "처리대기초": 1,
            "추천확인초": review, "결정초": decision, "MVP초": total,
            "감소율_pct": round(gain, 3), "가상만족도": satisfaction, "합성반응": reaction,
        })
    return rows


def summarize(rows):
    a = [r["기존초"] for r in rows]
    b = [r["MVP초"] for r in rows]
    rates = [(x-y)/x*100 for x, y in zip(a, b)]
    hits = sum(r["M2충족"] for r in rows)
    status = "통과" if hits >= 5 else "실패" if hits < 3 else "경계"
    return (f"평균 {mean(a):.2f}→{mean(b):.2f}초, 중앙값 {median(a):.2f}→{median(b):.2f}초, "
            f"평균시간 감소 {(1-mean(b)/mean(a))*100:.2f}%, 개인별 평균 {mean(rates):.2f}%, "
            f"개인별 중앙값 {median(rates):.2f}%, 단축 {sum(v>0 for v in rates)}명, "
            f"M2 {hits}/10 ({status}), 만족도 {mean(r['가상만족도'] for r in rows):.2f}")


if __name__ == "__main__":
    baseline = simulate()
    assert len({r["코드"] for r in baseline}) == 10
    assert all(1 <= r["가상만족도"] <= 5 for r in baseline)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(baseline[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(baseline)
    for name, *params in CASES:
        print("[가상 시뮬레이션]", name, summarize(simulate(*params)))
