# 과제먼저 — 문제와 가설
제품명: 과제먼저
버전: v1.1
최종 수정일: 2026-12-12
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

## 문제 정의

과제가 매주 세 개 이상 겹칠 때 마감이 늦어도 오래 걸리는 과제를 뒤늦게 시작할 수 있다. 실제 빈도와 지연 피해는 첫 면담에서 최근 일주일의 사례로 확인한다.

## 현재 대안

LMS 달력은 마감 순서를 보여 준다. 메모에 소요 시간과 성적 비중을 적으면 일정이 바뀔 때마다 직접 다시 비교해야 한다. 기존 선택과 추천이 같은 경우도 따로 센다.

## 가치 가설

### H1

가치 가설 · 미검증. 수기로 정리하던 대학생에게 세 조건을 함께 보여 주면 초대 후 7일 내 10명 중 5명 이상이 추천 1순위에 착수했다고 확인하고, 첫 착수자 5명 중 2명 이상이 이후 7일 내 다른 날 재착수한다. 각각 [M2](05-metrics.md#m2) 30% 미만 또는 [M3](05-metrics.md#m3) 20% 미만이면 해당 단계가 반증된다.

**사이클 1 · 가상 자료, 판정 보류.** [MS0](09-milestones.md#ms0)에서 [E1](06-experiment-plan.md#e1)의 [M2](05-metrics.md#m2)는 4/10이었다. 1위를 선택한 7명 중 3명은 착수 확인이 없었다. 선택과 착수 사이 이탈, 반복 입력 부담, 가용 시간과 추천 과제 길이의 불일치를 별도 관찰한다. 직접 입력할 가치가 있는지는 여전히 미검증이며 [M3](05-metrics.md#m3)도 미측정이다. 위험도 1위와 기존 추적 경로를 유지한다.

## 성장 가설

### H2

성장 가설 · 미검증. 과제 정보를 숨긴 링크를 제공하면 초대 학생 10명 중 2명 이상이 7일 안에 친구에게 소개 링크를 보냈다고 확인한다. [M4](05-metrics.md#m4) 10% 미만이면 반증된다.

## 가장 위험한 가정 순위

| 순위 | 가설 | 실패 영향 | 불확실성 | 곱 | 평가 근거 |
|---|---|---|---|---|---|
| 1 | [H1](01-problem-and-hypotheses.md#h1) | 3 | 3 | 9 | 직접 입력할 만큼 추천이 유용한지 근거가 없고 실패하면 핵심 가치가 사라진다 |
| 2 | [H2](01-problem-and-hypotheses.md#h2) | 2 | 3 | 6 | 친구에게 소개할지 불명확하나 수업 단위 모집으로 전환 가능하다 |

### 가설별 추적 표

| 가설 | 지표 | 03 기능 | 04 요구사항 | 실험 | 마일스톤 | Pivot 옵션 |
|---|---|---|---|---|---|---|
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [과제 입력](03-solution-and-mvp.md) | [과제 입력](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS0](09-milestones.md#ms0) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [순위 추천](03-solution-and-mvp.md) | [순위 추천](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS0](09-milestones.md#ms0) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [착수 확인](03-solution-and-mvp.md) | [착수 확인](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS0](09-milestones.md#ms0) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [과제 입력](03-solution-and-mvp.md) | [과제 입력](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS1](09-milestones.md#ms1) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [순위 추천](03-solution-and-mvp.md) | [순위 추천](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS1](09-milestones.md#ms1) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [착수 확인](03-solution-and-mvp.md) | [착수 확인](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS1](09-milestones.md#ms1) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M3](05-metrics.md#m3) | [착수 확인](03-solution-and-mvp.md) | [착수 확인](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS2](09-milestones.md#ms2) | [P2](10-risks-and-pivot.md#p2) |
| [H2](01-problem-and-hypotheses.md#h2) | [M4](05-metrics.md#m4) | [친구 초대](03-solution-and-mvp.md) | [친구 초대](04-requirements.md) | [E2](06-experiment-plan.md#e2) | [MS3](09-milestones.md#ms3) | [P3](10-risks-and-pivot.md#p3) |
