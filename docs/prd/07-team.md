# 과제먼저 — 팀 구성
제품명: 과제먼저
버전: v1.0
최종 수정일: 2026-12-12
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

## 역할과 책임

| 역할 | 책임 | 필요 역량 | 주당 시간 | FTE | 담당 마일스톤 |
|---|---|---|---|---|---|
| 기획자 1인 | 본인, 모집·면담지 | 사용성 면담과 동의 관리 | 4시간 | 0.10 | [MS0](09-milestones.md#ms0) [MS1](09-milestones.md#ms1) [MS2](09-milestones.md#ms2) [MS3](09-milestones.md#ms3) |
| 개발자 겸임 | 본인, 추천 화면·배포본 | HTML·CSS·JavaScript 정렬 및 테스트 | 12시간 | 0.30 | [MS0](09-milestones.md#ms0) [MS1](09-milestones.md#ms1) [MS2](09-milestones.md#ms2) [MS3](09-milestones.md#ms3) |
| 분석가 겸임 | 본인, 집계표와 판정 | Python CSV 검증·GitHub Actions | 4시간 | 0.10 | [MS0](09-milestones.md#ms0) [MS1](09-milestones.md#ms1) [MS2](09-milestones.md#ms2) [MS3](09-milestones.md#ms3) |

### 1인 프로젝트 대응

세 역할 모두 본인이 맡고 반복 집계만 자동화한다. 외주비는 0원이다.

## 필요 역량과 시간 투입

주 40시간을 1 FTE로 잡으면 주 20시간은 0.5 FTE다. 표는 1주차 기준이며 개발자가 테스트와 이벤트 구현 일부를 분석가에게 넘긴다. 2주차에는 기획 8시간, 개발 4시간, 분석 8시간으로 재배분한다. 이후 각 단계는 주 20시간 이내에서 모집과 면담을 우선한다.

## 담당 마일스톤

[MS0](09-milestones.md#ms0) 배포와 첫 판정 → [MS1](09-milestones.md#ms1) 재현성 비교 → [MS2](09-milestones.md#ms2) 재착수 분석 → [MS3](09-milestones.md#ms3) 발송 검증 순으로 진행한다. 각 단계에서 코드 버전과 집계표를 함께 보관한다.

## 채용/외주 우선순위

1순위는 모바일 입력 오류가 2개 이상 기종에서 재현될 때 동료 테스트 요청, 2순위는 집계 차이가 1명 이상이면 분석 검토 요청이다. 예산 확보 전 채용과 유료 외주는 보류한다.

## 의사결정 규칙

매주 기획자가 진행 상황을 제안하고 2주마다 본인이 결정한다. 면담과 수치가 엇갈리면 원기록부터 대조한다. 계측 오류가 없으면 사전 임계값을 우선한다.
