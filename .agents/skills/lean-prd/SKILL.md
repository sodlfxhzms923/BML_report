---
name: lean-prd
description: 제품 아이디어로 BML 기반 린 PRD 12종을 작성하고 cycle 모드에서 실험 결과로 문서를 갱신한다. PRD, 제품 기획서, MVP 정의, 린 캔버스, 아이디어 검증 또는 BML 사이클 기록을 요청할 때 사용한다.
---

# Codex에서 린 PRD 실행

저장소 루트 기준으로 `.claude/skills/lean-prd/SKILL.md` 전체를 먼저 읽고 그 지침을 적용한다.
`$lean-prd <아이디어>`는 PRD 생성, `$lean-prd cycle <실험 결과>`는 기존 PRD의 사이클 추가로 해석한다.
사용자의 입력과 제약을 그대로 유지한다. 모든 참조 문서, 템플릿, 스크립트는 `.claude/skills/lean-prd/` 아래에서 찾는다.

두 모드 모두 저장소 루트에서 `python .claude/skills/lean-prd/scripts/validate_prd.py docs/prd`를 실행한다. Linux에서 필요하면 `python3`를 사용한다.
검사 결과는 `docs/prd/VALIDATION.txt`에 UTF-8로 자동 저장된다. 종료 코드 1이면 FAIL에 표시된 규칙·파일·위치를 확인해 수정 후 재실행한다. 종료 코드 0은 형식 검사 통과만 뜻한다. 실험 증빙의 진실성과 사업적 타당성은 별도로 검토한다.
