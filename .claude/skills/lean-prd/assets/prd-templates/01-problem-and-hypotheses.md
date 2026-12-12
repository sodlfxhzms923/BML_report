# {{제품명}} — 문제와 가설
제품명: {{제품명}}
버전: {{v주버전.부버전}}
최종 수정일: {{YYYY-MM-DD}}
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

<!-- 이 문서에 해당하는 가설 링크만 남기고 {{...}}를 채운다. ID와 연결은 실제 검증 계획에 맞춰 함께 조정한다. -->

## 문제 정의

{{누가 어떤 상황에서 얼마나 자주 겪는 문제인지, 시간·비용 영향과 근거}}

## 현재 대안

{{현재 해결 방식과 선택 이유, 남는 불편, 전환 장벽}}

## 가치 가설

### H1
{{가설명}} · {{상태}}

{{대상}}이 {{조건}}에서 {{기한}} 안에 핵심 과업을 완료하거나 다시 사용할 것이다.
반증 조건: [M2](05-metrics.md#m2) {{표본과 실패 임계값}}

## 성장 가설

### H2
{{가설명}} · {{상태}}

{{대상}}이 {{조건}}에서 {{기한}} 안에 신규 사용자가 특정 경로로 유입되어 활성화될 것이다.
반증 조건: [M4](05-metrics.md#m4) {{표본과 실패 임계값}}

## 가장 위험한 가정 순위

실패 영향과 불확실성을 각각 1~3점으로 평가한다. 곱이 큰 순서로 정렬하고 동점이면 선행 가설과 검증 비용을 비교한다.

| 순위 | 가설 | 실패 영향 | 불확실성 | 곱 | 평가 근거 |
|---|---|---|---|---|---|
| {{순위}} | [H1](01-problem-and-hypotheses.md#h1) | {{점수}} | {{점수}} | {{위험도}} | {{근거}} |
| {{순위}} | [H2](01-problem-and-hypotheses.md#h2) | {{점수}} | {{점수}} | {{위험도}} | {{근거}} |

### 가설별 추적 표

| 가설 | 지표 | 03 기능 | 04 요구사항 | 실험 | 마일스톤 | Pivot 옵션 |
|---|---|---|---|---|---|---|
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [{{기능명}}](03-solution-and-mvp.md) | [{{기능명}}](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS0](09-milestones.md#ms0) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M2](05-metrics.md#m2) | [{{기능명}}](03-solution-and-mvp.md) | [{{기능명}}](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS1](09-milestones.md#ms1) | [P1](10-risks-and-pivot.md#p1) |
| [H1](01-problem-and-hypotheses.md#h1) | [M3](05-metrics.md#m3) | [{{기능명}}](03-solution-and-mvp.md) | [{{기능명}}](04-requirements.md) | [E1](06-experiment-plan.md#e1) | [MS2](09-milestones.md#ms2) | [P1](10-risks-and-pivot.md#p1) |
| [H2](01-problem-and-hypotheses.md#h2) | [M4](05-metrics.md#m4) | [{{기능명}}](03-solution-and-mvp.md) | [{{기능명}}](04-requirements.md) | [E2](06-experiment-plan.md#e2) | [MS3](09-milestones.md#ms3) | [P2](10-risks-and-pivot.md#p2) |
