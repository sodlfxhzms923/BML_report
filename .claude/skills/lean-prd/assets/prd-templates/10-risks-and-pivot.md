# {{제품명}} — 리스크와 전환 전략
제품명: {{제품명}}
버전: {{v주버전.부버전}}
최종 수정일: {{YYYY-MM-DD}}
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

<!-- 이 문서에 해당하는 가설 링크만 남기고 {{...}}를 채운다. ID와 연결은 실제 검증 계획에 맞춰 함께 조정한다. -->

## 리스크 레지스터

| 위험 | 발생 가능성 | 영향 | 예방·완화책 | 담당자 |
|---|---|---|---|---|
| {{위험 요인}} | {{수준과 근거}} | {{영향 범위}} | {{대응 조치}} | {{역할}} |

## Pivot 트리거 지표

| 마일스톤 | 실험 | 지표 | 최소 표본 | 관측 기간 | 전환 조건 | 대응 |
|---|---|---|---|---|---|---|
| [MS0](09-milestones.md#ms0) | [E1](06-experiment-plan.md#e1) | [M2](05-metrics.md#m2) | {{인원}}명 | {{기간}} | {{실패값}}% 미만 {{반복 횟수}} | [P1](10-risks-and-pivot.md#p1) |
| [MS1](09-milestones.md#ms1) | [E1](06-experiment-plan.md#e1) | [M2](05-metrics.md#m2) | {{인원}}명 | {{기간}} | {{실패값}}% 미만 {{반복 횟수}} | [P1](10-risks-and-pivot.md#p1) |
| [MS2](09-milestones.md#ms2) | [E1](06-experiment-plan.md#e1) | [M3](05-metrics.md#m3) | {{인원}}명 | {{기간}} | {{실패값}}% 미만 {{반복 횟수}} | [P1](10-risks-and-pivot.md#p1) |
| [MS3](09-milestones.md#ms3) | [E2](06-experiment-plan.md#e2) | [M4](05-metrics.md#m4) | {{인원}}명 | {{기간}} | {{실패값}}% 미만 {{반복 횟수}} | [P2](10-risks-and-pivot.md#p2) |

## Pivot 옵션

### P1
{{고객군 또는 해결책 전환}} · {{상태}}

[MS0](09-milestones.md#ms0), [MS1](09-milestones.md#ms1), [MS2](09-milestones.md#ms2) · [E1](06-experiment-plan.md#e1) · [H1](01-problem-and-hypotheses.md#h1) · [M2](05-metrics.md#m2), [M3](05-metrics.md#m3)
{{유지할 문제, 변경할 고객군 또는 기능, 새 가설과 재검증 절차}}

### P2
{{유입 채널 또는 성장 방식 전환}} · {{상태}}

[MS3](09-milestones.md#ms3) · [E2](06-experiment-plan.md#e2) · [H2](01-problem-and-hypotheses.md#h2) · [M4](05-metrics.md#m4)
{{유지할 가치, 변경할 채널, 새 가설과 재검증 절차}}

## Kill 조건

{{예산·시간 한도, 반복 실패 횟수, 대안 소진 기준과 중단 책임자}}. 표본과 계측이 유효하면 Kill → Pivot → Persevere 순으로 확인한다. {{판정 보류 시 재검토 기한}}
