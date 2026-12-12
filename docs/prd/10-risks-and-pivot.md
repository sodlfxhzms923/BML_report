# 과제먼저 — 리스크와 전환 전략
제품명: 과제먼저
버전: v1.1
최종 수정일: 2026-12-12
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

## 리스크 레지스터

| 위험 | 발생 가능성 | 영향 | 예방·완화책 | 담당자 |
|---|---|---|---|---|
| 입력 포기 | 높음, 반복 입력 | 착수 감소 | 오류 행 보존과 이탈 면담 | 개발자 |
| 중요도 과대 반영 | 중간, 보정 폭 미검증 | 촉박한 과제 지연 | 여유 분과 경고 병기 | 기획자 |
| 자기보고 과장 | 중간, 직접 확인 한계 | 가치 과대평가 | 시작한 첫 행동을 면담에서 확인 | 분석가 |
| 시험 주간 편향 | 높음, 과제량 변동 | 반복률 왜곡 | 학사 일정별 구분 | 기획자 |

## Pivot 트리거 지표

| 마일스톤 | 실험 | 지표 | 최소 표본 | 관측 기간 | 전환 조건 | 대응 |
|---|---|---|---|---|---|---|
| [MS0](09-milestones.md#ms0) | [E1](06-experiment-plan.md#e1) | [M2](05-metrics.md#m2) | 초대자 10명 | 초대 후 7일 | 30% 미만 1회 | [P1](10-risks-and-pivot.md#p1) |
| [MS1](09-milestones.md#ms1) | [E1](06-experiment-plan.md#e1) | [M2](05-metrics.md#m2) | 신규 초대자 10명 | 초대 후 7일 | 30% 미만 1회 | [P1](10-risks-and-pivot.md#p1) |
| [MS2](09-milestones.md#ms2) | [E1](06-experiment-plan.md#e1) | [M3](05-metrics.md#m3) | 첫 1순위 착수자 5명 | 첫 착수 후 7일 | 20% 미만 1회 | [P2](10-risks-and-pivot.md#p2) |
| [MS3](09-milestones.md#ms3) | [E2](06-experiment-plan.md#e2) | [M4](05-metrics.md#m4) | 신규 초대자 10명 | 초대 후 7일 | 10% 미만 1회 | [P3](10-risks-and-pivot.md#p3) |

## Pivot 옵션

### P1

입력 방식 전환 · [MS0](09-milestones.md#ms0) 또는 [MS1](09-milestones.md#ms1)의 [E1](06-experiment-plan.md#e1)에서 [M2](05-metrics.md#m2) 실패 시 같은 대학생과 순서 결정 문제를 유지하고 입력 절차를 한 화면으로 단축을 시도한다. [H1](01-problem-and-hypotheses.md#h1)의 변경 가정을 새 번호로 등록하고 새 실험에서 초대자 10명 기준 초대 후 7일 내 [M2](05-metrics.md#m2) 50% 이상을 재검증한다.

### P2

재사용 방식 전환 · [MS2](09-milestones.md#ms2)의 [E1](06-experiment-plan.md#e1)에서 [M3](05-metrics.md#m3) 실패 시 같은 대학생과 순서 결정 문제를 유지하고 직전 목록 복원을 시도한다. [H1](01-problem-and-hypotheses.md#h1)의 변경 가정을 새 번호로 등록하고 새 실험에서 첫 1순위 착수자 5명 기준 첫 착수 후 7일 내 [M3](05-metrics.md#m3) 40% 이상을 재검증한다.

### P3

추천 경로 전환 · [MS3](09-milestones.md#ms3)의 [E2](06-experiment-plan.md#e2)에서 [M4](05-metrics.md#m4) 실패 시 같은 대학생과 순서 결정 문제를 유지하고 수업 스터디용 초대 문구 제공을 시도한다. [H2](01-problem-and-hypotheses.md#h2)의 변경 가정을 새 번호로 등록하고 새 실험에서 신규 초대자 10명 기준 초대 후 7일 내 [M4](05-metrics.md#m4) 20% 이상을 재검증한다.

## Kill 조건

자료 유효성 확인 후 Kill → Pivot → Persevere 순으로 결정한다. 입력 방식 전환 후에도 독립 집단 2회 연속 초대자 각 10명 중 7일 내 [M2](05-metrics.md#m2)가 30% 미만이면 추천 개발을 중단한다. 무료 대안 없이 예산을 초과하는 경우도 중단한다. 성장 실패만으로 핵심 추천을 폐기하지 않는다.

### 사이클 1 트리거 점검

가상 [M2](05-metrics.md#m2) 40%는 [MS0](09-milestones.md#ms0)의 30% 미만 조건에 해당하지 않아 [P1](10-risks-and-pivot.md#p1)을 실행하지 않는다. 전환 이후의 연속 실패도, 대안 없는 예산 초과도 확인되지 않았다. 통과선 50%에도 미달해 판정을 보류한다. 입력 지연과 긴 과제 추천은 합성 반응에서 나온 후속 확인 항목이다. 민감도 분석에서 바뀐 수치로 트리거를 발동하지 않는다.
