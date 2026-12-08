# ARCHITECTURE

## 역할 분담

| 구성요소 | 종류 | 책임 | 쓰기 권한 |
|----------|------|------|-----------|
| `deal-behavior-auditor` | agent | 범위 확정, 단계 지휘, 규칙 준수 확인 | `data/scope.json`, `report.md` |
| `evidence-collector` | agent | 일차 데이터 수집·정규화 | `data/` 전용 |
| `evidence-verifier` | agent | 반증 전담. 분석 추론을 보지 않음 | 없음 (읽기 전용) |
| `collect-evidence` | skill | 소스별 연결부, 지표 계산 절차 | `data/` |
| `lens-analysis` | skill | 8관점 분석 | `data/findings.json` |
| `ops-rule-drift-check` | skill | 제도 vs 운영 괴리 | `data/findings.json` |
| `reapproach-writer` | skill | 재접근 문면 초안 | `data/reapproach/` |
| `audit-report-builder` | skill | 리포트 조립·표기 점검 | `report.md` |

**에이전트는 "누가 일하는가", 스킬은 "어떻게 하는가"** 입니다. 같은 스킬을 다른 에이전트가 불러도 결과 형식이 같도록 입출력을 파일(`data/*.json[l]`)로 고정했습니다.

## 데이터 흐름

```mermaid
flowchart TD
    U[/deal-audit/] --> A[auditor<br/>범위 확정]
    A -->|scope.json| C[evidence-collector]
    C -->|evidence.jsonl<br/>metrics.json<br/>raw/*.txt| L[lens-analysis]
    C --> D[ops-rule-drift-check]
    L -->|findings.json| V
    D -->|findings.json| V[evidence-verifier<br/>주장+증거ID만 입력]
    V -->|verdicts.json| B[audit-report-builder]
    L -. 정체 건 .-> R[reapproach-writer]
    R -->|reapproach/*.md| B
    B --> O[(report.md)]
```

시퀀스·파일 계약·관점별 지표 매핑은 [`DIAGRAMS.md`](DIAGRAMS.md) 를 참고하세요.

## 경계

1. **수집 ↔ 분석**: 분석 단계는 외부 소스를 다시 열지 않는다. 증거가 모자라면 *수집을 다시 요청*한다(분석 중 임의 조회 금지). 이렇게 해야 모든 주장이 같은 증거 풀에서 나온다.
2. **분석 ↔ 검증**: 검증자에게는 주장과 증거 ID만 전달한다. 해석 메모를 넘기면 검증이 "분석에 동의하는 일"로 변질된다.
3. **검증 ↔ 조립**: 조립 단계는 판정이 없는 발견 사항을 쓸 수 없다.
4. **읽기 ↔ 쓰기**: 수집·검증·분석은 읽기만 한다. 메일 발송·일정 등록·공유는 어느 단계에도 없다.

## 실패 처리

| 상황 | 처리 |
|------|------|
| 소스 접근 실패 | `coverage` 에 기록하고 계속. 리포트의 "근거 데이터" 절에 그대로 노출 |
| 증거 ID 없는 발견 사항 | auditor가 분석 단계로 반송 |
| 검증자가 반려한 비율이 30% 초과 | 분석 규칙(`lens-analysis`)을 재확인하고 전 관점 재분석 |
| 한 관점의 증거가 0 | `해당 없음` 1건으로 두고 억지로 채우지 않음 |

## 확장 포인트

- **소스 추가** (CRM·통화 전사·채팅): `collect-evidence` 2단계 표에 행을 추가하고 `DATA_SOURCES.md` 지표 사전에 정의를 더한다. 이후 단계는 수정 불필요.
- **관점 추가**: `lenses.md` 에 절을 추가하고 `lens-analysis` 의 최소 증거 표에 행을 더한다.
- **다인 비교**: `scope.json` 의 `subject` 를 배열로 확장하고 `findings.json` 에 `subject` 필드를 둔다(비교는 본인 동의가 있을 때만).
