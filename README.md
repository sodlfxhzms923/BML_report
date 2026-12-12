# BML_report

제품 아이디어를 Build–Measure–Learn(BML) 방식으로 검증하기 위한 `lean-prd` 스킬과 적용 사례를 담은 대학 개인 과제다. 스킬은 가설·지표·MVP·실험·팀·기술 스택·마일스톤·전환 조건을 연결한 PRD 12개를 작성하고, 다음 호출에서 실험 근거를 반영한다. 이 프로젝트에서는 Claude Code 대신 **Codex**를 사용했다.

[PRD 개요](docs/prd/00-overview.md) · [스킬 호출 기록](docs/skill-session.md) · [첫 사이클](docs/prd/11-bml-log.md) · [회고 초안](RETROSPECTIVE.md)

## 첫 사이클 결과

**실제 참여자 0명, 가상 대학생 10명으로 수행한 시뮬레이션이다.** 참여자 확보가 어려워 가상 프로필을 사용했다. MVP 기능 테스트는 실제 코드로 실행했다.

| 항목 | 모의 결과 |
|---|---|
| H1 가치 가설의 첫 실험 E1 | 추천 1순위 선택 7명, 초대 후 168시간 미만에 해당 과제 착수 확인 4명 |
| M2 추천 1순위 착수율 | 4/10(40%). 통과 50% 이상, 실패 30% 미만 사이여서 판정 보류 |
| 전체 의사결정 시간 | 기존 평균 166.1초, 앱 평균 142.7초. 평균 기준 14.09% 단축, 개인별로는 5명 단축·5명 증가 |
| 가상 만족도 | 3.1/5점. 시뮬레이션 규칙으로 산출 |

첫 단계(MS0)는 독립 재측정 대기 상태다. Pivot·Persevere·Kill은 확정하지 않았다. 실제 사용자 자료가 생기면 가상 집단과 분리해 분석한다.

[가정과 한계](experiments/cycle-1/simulation-assumptions.md) · [가상 CSV](experiments/cycle-1/simulated-results.csv) · [결과와 민감도 분석](experiments/cycle-1/analysis.md) · [기능 테스트 증빙](experiments/cycle-1/build-evidence.md)

## Skill 사용 방법

저장소를 프로젝트 루트로 열고 아래 문장을 Codex 대화창에 입력한다. 첫 호출에서는 고객, 성공 행동, 인력과 예산을 최대 세 문항으로 확인한다. 새 제품으로 시험하려면 현재 PRD를 보존할 수 있도록 별도 작업 사본을 사용한다.

```text
$lean-prd 대학생이 과제의 마감일, 예상 소요 시간, 중요도를 입력하면 처리 우선순위를 자동으로 추천해 주는 웹 서비스.
```

### cycle 호출

해당 회차의 증빙을 `experiments/cycle-N/`에 준비한 뒤 가설과 실험, 데이터 구분을 명시한다. 아래는 이미 수행한 첫 호출이다. 다음 회차에는 새 증빙 경로를 사용한다.

```text
$lean-prd cycle
experiments/cycle-1/에 저장된 첫 번째 BML 시뮬레이션 실험 결과를 바탕으로 기존 PRD를 갱신해 줘.
```

스킬은 사전에 정한 기준과 결과를 비교하고 11번 로그에 근거와 변경 내용을 남긴다. 경계 구간이면 재측정 규칙을 적용한다. Claude Code용 호출 형식은 `/lean-prd <아이디어>`와 `/lean-prd cycle`이다.

## PRD 검증과 시뮬레이션 재현

저장소 루트에서 Python 표준 라이브러리로 실행한다. 확인한 환경은 Python 3.13이다. Windows에서 필요하면 `python` 대신 `py`, Linux에서는 `python3`를 사용한다.

```sh
python .claude/skills/lean-prd/scripts/validate_prd.py docs/prd
python .claude/skills/lean-prd/scripts/test_validate_prd.py
```

첫 명령은 기본 7개와 추가 6개 규칙을 검사하고 [VALIDATION.txt](docs/prd/VALIDATION.txt)를 UTF-8로 갱신한다. 종료 코드 0은 통과, 1은 검사 또는 저장 실패다. 문서 형식과 연결을 확인하며 실험의 진실성이나 시장성을 판정하지 않는다. 두 번째 명령은 임시 폴더에서 검증기를 테스트한다.

```sh
python -X utf8 experiments/cycle-1/simulate.py
```

고정 시드 `20261212`로 `simulated-results.csv`를 다시 쓰고 민감도 분석을 출력한다. 같은 시드로 재실행한 결과는 독립 표본에 포함하지 않는다.

## 주요 파일 구조

| 경로 | 내용 |
|---|---|
| [.claude/skills/lean-prd/](.claude/skills/lean-prd/) | 공통 SKILL.md, 참조 문서 4종, 템플릿 12종, 검증기와 테스트 |
| [.agents/skills/lean-prd/SKILL.md](.agents/skills/lean-prd/SKILL.md) | Codex 진입점 |
| [docs/prd/](docs/prd/) | 00~11 PRD와 검증 결과 |
| [docs/skill-session.md](docs/skill-session.md) | 프롬프트, 질의응답, 수정 및 검증 이력 |
| [mvp/](mvp/) | 정적 웹 앱, 추천·기록 로직, 자동 테스트 |
| [experiments/cycle-1/](experiments/cycle-1/) | 실험 안내, Build 증빙, 시뮬레이션 코드·가정·결과·분석 |
| [RETROSPECTIVE.md](RETROSPECTIVE.md) | Part D 회고 초안 |

## Task Compass · 과제먼저

마감까지 남은 시간, 예상 소요 시간, 중요도로 먼저 시작할 과제를 추천한다. [첫 가치 가설](docs/prd/01-problem-and-hypotheses.md)의 E1 실험용 정적 웹 앱이다. 외부 라이브러리, 계정, API 키, 데이터베이스가 필요 없다.

### 실행

[mvp/index.html](mvp/index.html)을 내려받은 저장소에서 브라우저로 열면 된다. 반복 방문과 모바일 테스트에는 같은 주소를 계속 사용하는 로컬 서버 방식을 권장한다. 저장소 루트에서 실행한다.

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory mvp
```

Windows에서는 필요에 따라 `python`을 `py`로, Linux에서는 `python3`로 바꾼다. 브라우저에서 [로컬 앱](http://127.0.0.1:8000)을 연다. 서버 종료는 Ctrl+C다.

휴대폰에서 확인할 때는 신뢰할 수 있는 동일 Wi-Fi에서 `python -m http.server 8000 --bind 0.0.0.0 --directory mvp`를 실행하고 휴대폰에서 `http://PC의_로컬_IP:8000/`에 접속한다. 이 방식은 같은 네트워크에 mvp 폴더를 공개하므로 테스트 후 서버를 종료한다. 파이썬 기본 서버는 접속 주소를 콘솔에 표시할 수 있다. 실제 실험에서 접속 기록을 남기지 않으려면 기기에서 내려받은 파일을 직접 연다.

### 사용 순서

1. 실험에서는 과제 정보를 처음 보기 직전 **측정 시작**을 누른다. 미리 누르지 않으면 첫 입력부터 자동 측정한다.
2. 개인 식별 정보가 없는 과제 이름, 한국 시간 기준 미래 마감 일시, 예상 시간(1~10,080분), 중요도를 입력한다. 과제는 최대 20개까지 추가·수정·삭제할 수 있다.
3. 마감 전 과제가 2개 이상이면 원래 먼저 할 과제를 고르고 **추천 순서 확인**을 누른다. 마감까지 남은 분에서 예상 소요 시간과 중요도 보정값(높음 120분, 보통 60분, 낮음 0분)을 뺀다. 점수가 작을수록 우선이며 동점이면 마감이 빠른 순, 입력 순이다. 누적 시간 경고는 쉬지 않고 진행하는 경우의 참고 정보다.
4. 추천 이유를 읽고 원하는 항목의 **이 과제로 결정**을 누르면 전체 결정 시간 측정이 끝난다. 실제 작업을 시작했을 때만 **시작했어요**를 누른다. 선택한 과제가 목록에서 빠진다. 착수하지 않았다면 다음 비교로 넘어갈 수 있다.
5. **CSV 저장**으로 이 기기의 기록을 내려받는다. 참여 코드, 회차, 시각과 과제 번호를 사용하며 과제 이름과 입력 원문은 내보내지 않는다. 기록 파일은 저장소에 올리지 않는다.

과제와 기록은 브라우저 로컬 저장소에 남는다. 같은 기기·브라우저·주소에서 한 탭으로 사용한다. 공유 기기는 참여자 변경 전에 CSV를 저장하고 우측 상단 초기화 버튼으로 삭제한다. 기본 실험 범위는 MS0이다. LMS 연동이나 후속 성장 실험 기능은 제공하지 않는다.

[실험 진행 안내](experiments/cycle-1/README.md) · [빈 결과 수집 양식](experiments/cycle-1/results.csv)

### 자동 테스트

Node.js 20 이상에서 저장소 루트 기준으로 실행한다. 브라우저 테스트는 Windows의 기본 Edge 경로를 사용한다. 다른 환경에서는 환경 변수 `BROWSER_EXE`에 Chromium 계열 브라우저 실행 파일 경로를 지정한다.

```sh
node --test mvp/tests/core.test.js
node mvp/tests/browser.js
```

브라우저 검사는 임시 프로필에서만 동작한다. 자동 시험의 입력과 검사 결과는 참여자 관측 자료에 포함하지 않는다.
