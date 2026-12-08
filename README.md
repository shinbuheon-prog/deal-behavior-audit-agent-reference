# deal-behavior-audit-agent-reference

> **商談行動カルテ (Deal Behavior Audit)** — 영업 담당자의 *실제 행동 기록*(보낸 메일·캘린더·자료 폴더)만으로 商談 행동 패턴을 8개 관점에서 감사하는 작업을, **AI 에이전트 + 스킬 구조**로 재현할 수 있게 남겨 둔 레퍼런스 설계 저장소입니다.

이 저장소에는 **분석 결과(고객명·금액·메일 원문)가 들어 있지 않습니다.** 들어 있는 것은 "어떤 에이전트가, 어떤 스킬을, 어떤 순서로, 어떤 증거 규칙 아래 돌리면 같은 종류의 감사 리포트가 나오는가"라는 **설계 구조**뿐입니다. 플러그인으로 설치해 써도 되고, 구조만 복제해 자기 환경에 맞게 바꿔도 됩니다.

## 핵심 아이디어

1. **일차 기록만 근거로 삼는다.** AI와의 과거 대화나 본인의 기억이 아니라, 이미 상대에게 보낸 메일·잡힌 일정·만든 자료처럼 *행동 자체가 남긴 흔적*을 읽습니다.
2. **증거 등급을 문장마다 붙인다.** 원문 인용 / 집계 수치 / 추정 / 데이터 없음(해당 없음)을 섞지 않습니다. 상관과 인과도 섞지 않습니다.
3. **분석자와 검증자를 분리한다.** 검증 에이전트는 분석 에이전트의 추론을 보지 못한 채 "이 주장을 반증해 보라"는 과제만 받습니다.
4. **강점과 맹점을 같은 무게로 쓴다.** 그리고 개선안은 가급적 *본인이 이미 한 번 성공시킨 패턴*을 다른 사례에 이식하는 형태로 냅니다.
5. **제도(설계)와 운영(실행)의 괴리를 별도로 점검한다.** 태그 체계·팔로업 캘린더·폴더 구조처럼 본인이 만든 규칙이 실제로 얼마나 쓰이는지를 수치로 봅니다.

## 구조

```
.
├── .claude-plugin/
│   ├── plugin.json               # 플러그인 매니페스트
│   └── marketplace.json          # 단독 마켓플레이스(설치용)
├── commands/
│   └── deal-audit.md             # /deal-audit  — 전체 파이프라인 진입점
├── agents/
│   ├── deal-behavior-auditor.md  # 오케스트레이터(범위 확정→수집→분석→검증→조립)
│   ├── evidence-collector.md     # 일차 데이터 수집·정규화 (읽기 전용)
│   └── evidence-verifier.md      # 반증 전용 검증자 (분석 추론을 보지 않음)
├── skills/
│   ├── collect-evidence/         # 소스별 수집 절차·지표 정의
│   ├── lens-analysis/            # 8개 관점 분석 + references/lenses.md
│   ├── reapproach-writer/        # '재접근 3요소' 문면 생성
│   ├── ops-rule-drift-check/     # 제도 vs 운영 괴리 점검
│   └── audit-report-builder/     # 리포트 조립(구조·증거카드·총괄)
├── docs/
│   ├── ARCHITECTURE.md           # 파이프라인과 역할 분담
│   ├── DIAGRAMS.md               # 신뢰 경계 시퀀스·파일 계약도·관점×지표×스킬 매핑
│   ├── LENSES.md                 # 8개 관점의 질문·지표·판정 기준
│   ├── DATA_SOURCES.md           # Gmail/Calendar/Drive 매핑과 지표 사전
│   ├── EVIDENCE_RULES.md         # 인용·추정·인과 표기 규칙
│   ├── PRIVACY.md                # 개인정보·공개 범위 원칙
│   └── DESIGN_DECISIONS.md       # 왜 이렇게 설계했는가
├── templates/
│   ├── report-skeleton.md        # 리포트 골격
│   ├── evidence-card.md          # 증거 카드 1장의 형식
│   ├── scope.schema.json         # 감사 범위·동의
│   ├── evidence.schema.json      # evidence.jsonl 한 줄
│   ├── metrics.schema.json       # coverage + 지표
│   ├── finding.schema.json       # 발견 사항 1건
│   └── verdicts.schema.json      # 검증 판정
├── scripts/
│   ├── validate.py               # 스키마 + 교차 규칙 검증 (조립 전 게이트)
│   └── build_report.py           # findings+verdicts → 리포트 뼈대 (반려 제외·약화 치환)
├── examples/
│   ├── fictional-findings.md     # 가상 데이터로 만든 발견 사항 예시
│   └── fixture/                  # 가상 데이터 한 세트 (scope→verdicts→report.sample.md)
└── data/                         # 수집 결과 작업 폴더 (git 추적 제외)
```

## 파이프라인

```
/deal-audit
   │
   ▼
[auditor] 범위 확정 (대상자·기간·소스·기준일)
   │
   ▼
[evidence-collector] ──► data/evidence.jsonl  +  data/metrics.json
   │                      (원문 인용 후보 / 집계 지표)
   ▼
[skill: lens-analysis] 8개 관점별 발견 사항 → data/findings.json
[skill: ops-rule-drift-check] 제도 vs 운영 괴리 → data/findings.json 에 추가
   │
   ▼
[evidence-verifier] 분석 추론을 보지 않고 반증 시도 → 판정(확인/약화/반려)
   │
   ▼
[skill: reapproach-writer] (선택) 정체 건에 대한 재접근 문면 초안
   │
   ▼
[skill: audit-report-builder] report.md  (총괄: 강점/맹점/개선/공유 가치)
```

## 8개 관점

| # | 관점 | 한 줄 질문 |
|---|------|-----------|
| 1 | 의사결정 루프 | 결착이 빨랐던 건과 오래 멈춘 건을 가른 것은 무엇인가? |
| 2 | 가격·조건 협상 | 압박받을 때 어떤 순서로 카드를 쓰고, 원칙과 실무가 어디서 어긋나는가? |
| 3 | 정체·실주의 공통 구조 | 어느 단계에서 멈추고, 초기 가설은 어디서 틀렸는가? |
| 4 | 표현 패턴 | 반복되는 문형·구성 습관과 그 효과는? |
| 5 | 사고 습관(자유 발견) | 카테고리를 넘어 반복되는 '형'에 이름을 붙이면? |
| 6 | 재접근 | 어떤 문면이 반응을 얻었고, 어떤 문면이 방치됐는가? |
| 7 | 사내 연계 | 누구를 언제 끌어들이고, 어디서 혼자 완결하는가? |
| 8 | 정량 vs 정성 | 상대 역할에 따라 주축을 어떻게 바꾸는가? |

자세한 질문·지표·판정 기준은 [`docs/LENSES.md`](docs/LENSES.md).

## 사용법

### 플러그인으로 설치

```
/plugin marketplace add <owner>/deal-behavior-audit-agent-reference
/plugin install deal-behavior-audit@deal-behavior-audit-agent-reference
```

실행 전 아래 커넥터(또는 동등한 데이터 경로)가 필요합니다.

| 용도 | 필요한 것 | 없을 때 |
|------|-----------|---------|
| 보낸 메일 | Gmail 또는 메일 export(mbox/eml) | `data/inputs/mail/` 에 export를 두고 수집 |
| 일정 | Google Calendar 또는 ics | `data/inputs/calendar/*.ics` |
| 자료 폴더 | Google Drive 또는 로컬 폴더 목록 | `data/inputs/files.txt` |

### 가상 데이터로 먼저 돌려 보기

외부 연결 없이 구조가 동작하는지 확인할 수 있습니다.

```bash
pip install jsonschema                 # 없어도 교차 규칙은 검사됨
python3 scripts/validate.py            # examples/fixture 검증 → OK
python3 scripts/build_report.py        # examples/fixture/report.sample.md 생성
python3 scripts/validate.py data       # 실제 실행 결과(data/)를 조립 전에 검증
```

`validate.py` 가 실패하면(증거 ID 누락, 판정 없는 발견 사항, 비교쌍 상호 참조 오류 등) 리포트를 조립하지 않는 것이 규칙입니다.

### 구조만 복제

`agents/` 와 `skills/` 의 마크다운은 그대로 다른 에이전트 런타임의 시스템 프롬프트·지침으로 옮겨 쓸 수 있도록 도구 이름에 의존하는 부분을 최소화했습니다. 소스별 연결부는 `skills/collect-evidence/SKILL.md` 한 곳에 모여 있으니 그 파일만 자기 환경에 맞게 교체하면 됩니다.

## 이 저장소에 *없는* 것

- 실제 분석 대상자의 리포트, 고객·거래처명, 금액, 메일·캘린더 원문
- 커넥터 인증 정보, 토큰, 수집한 원본 데이터 (`data/` 는 `.gitignore` 로 제외)

공개 여부와 무관하게, 실데이터를 이 저장소에 커밋하지 않는 것을 전제로 설계했습니다. 자세한 내용은 [`docs/PRIVACY.md`](docs/PRIVACY.md).

## 라이선스

MIT — [LICENSE](LICENSE)
