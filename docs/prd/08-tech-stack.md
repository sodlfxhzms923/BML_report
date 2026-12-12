# 과제먼저 — 기술 스택
제품명: 과제먼저
버전: v1.1
최종 수정일: 2026-12-12
관련 가설 ID: [H1](01-problem-and-hypotheses.md#h1), [H2](01-problem-and-hypotheses.md#h2)

## 아키텍처 개요

현재 로컬 MVP는 브라우저에서 계산하고 기기에 기록하며 CSV를 내보낸다. 첫 사이클의 가상 자료는 별도 Python 스크립트로 생성했다. 아래의 공개 배포, 비공개 저장소 집계, 예약 작업과 플래그 운영은 향후 설계다. 이번 사이클에서 실행한 기능은 [Build 증빙](../../experiments/cycle-1/build-evidence.md)에 구분했다.

공개 교육용 정적 페이지 → 모바일 브라우저에서 입력·계산 → 기기 내 기록 → 참여자가 동의한 이벤트 파일만 개별 전달 → 운영자 로컬에서 초대 대장과 대조 → 비식별 집계표만 별도 비공개 저장소에 반영 → GitHub Actions 재계산. 공개 사이트에는 참여 기록을 올리지 않는다.

## 계층별 기술 스택

| 계층 | 선택 | 선택 근거 (MVP 관점) | 검토한 대안 | 월 비용(예상) | 리스크/전환 조건 |
|---|---|---|---|---|---|
| 프론트 | HTML·CSS·JavaScript | 설치 없이 즉시 계산 | 앱은 설치 필요 | 0원, 자체 작성 | 앱 내 오류 시 외부 브라우저 안내 |
| 백엔드/API | 서버 없이 파일 회수 | 10명 직접 확인 가능 | API 서버는 운영 부담 | 0원, 요청 0건 | 회수 누락 2건이면 수집 API 검토 |
| 데이터 | 기기 로컬 저장과 CSV | 재착수 구분 가능 | DB는 동기화 부담 | 0원, 기존 기기 | 기기 변경 시 누락 점검 |
| 인증 | 무작위 참여 코드 | 학번 없이 중복 구분 | 학교 로그인은 승인 필요 | 0원, 수동 발급 | 재사용 발견 시 대장 대조 |
| 호스팅/배포 | GitHub Pages | 교육용 정적 화면 | 상시 서버는 관리 필요 | 0원 예상, 공개 GitHub Free | 상용화 전 이전 |
| 분석·실험 | Python과 설정 파일 | 분모와 배정 직접 검산 | 외부 분석 SDK는 추가 수집 | 0원, 로컬 실행 | 주 4시간 초과 시 자동 수집 검토 |
| CI/CD | GitHub Actions 표준 Linux | 테스트·요약 재현 | 수동 계산은 누락 위험 | 0원 예상, 월 100분 | 잔여량 부족 시 로컬 실행 |

방문 1회당 0.5MB를 가정하면 월 100회에 50MB, 500회에 250MB다. 비공개 저장소에서 표준 Linux x64 실행기를 월 50회 × 2분 사용하면 100분 × 0.006달러 = 0.60달러 상당이다. 계정의 남은 포함 사용량과 저장공간이 충분한 경우에만 추가 지출 0원을 예상한다. 매주 계정 전체 사용량을 확인하고 80%에서 자동 실행을 중지한다.

## 분석 및 Feature Flag 도구

이벤트 발생 조건은 [성과 지표](05-metrics.md)를 따른다. 운영자가 매일 코드·실험·이벤트별 최초 기록을 취합하고 [M3](05-metrics.md#m3)는 날짜와 과제 번호까지 대조한다. 미회수 시 직접 확인하고 증빙이 없으면 보류한다. 원본은 판정 14일 뒤 삭제한다. 매일 21시 17분 KST 예약 작업으로 [M1](05-metrics.md#m1)~[M5](05-metrics.md#m5)의 분자·분모와 비율 중 수집한 항목만 재검산하고 실패 시 동일 파일로 수동 재실행한다.

[E1](06-experiment-plan.md#e1)의 rank_v1은 [MS0](09-milestones.md#ms0)~[MS2](09-milestones.md#ms2), [E2](06-experiment-plan.md#e2)의 invite_v1은 [MS3](09-milestones.md#ms3)에 추천과 함께 켠다. 단계별 등록 코드 100%에 고정하고 기본값은 꺼짐이다. 최초 노출 시 코드·버전·시각·플래그를 남긴다. 2·4·6·8주차 말 본인이 해당 집단 설정을 해제한다.

변경 제출 시 동점·마감 경계 테스트와 정적 빌드를 수행한다. 배포 전 모의 이벤트를 검산하고 배포 후 2건 입력부터 착수까지 점검한다. 실패하면 직전 태그를 복원하고 버전별 관찰을 분리한다.

## 지금은 하지 않을 것

학교 인증은 재학 증명이 필요할 때, 서버 동기화는 기기 변경 누락이 2건 이상일 때 검토한다. 학생 할인은 적용하지 않는다.

## 출처

2026-12-12 확인 · [GitHub Pages 제공 범위](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages), [사용 제한](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) 월 100GB 소프트 한도, [Actions 과금](https://docs.github.com/en/billing/concepts/product-billing/github-actions) GitHub Free 월 포함 컴퓨팅 사용량 12달러 상당, 표준 Linux x64 2코어 분당 0.006달러, [예약 실행](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). 실제 계정 잔여량은 미확인이므로 배포 전 직접 확인한다.
