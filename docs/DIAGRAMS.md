# DIAGRAMS

구조를 세 가지 관점으로 그린 도식 모음입니다. 모두 Mermaid이며 GitHub에서 바로 렌더링됩니다.

## 1. 신뢰 경계 시퀀스

누가 무엇을 볼 수 있고, 누가 무엇을 쓸 수 있는가. 핵심은 **검증자가 분석 추론을 보지 못한다**는 점과 **외부로 나가는 쓰기가 어느 단계에도 없다**는 점입니다.

```mermaid
sequenceDiagram
    autonumber
    actor U as 사용자(대상자 본인)
    participant A as auditor
    participant C as evidence-collector
    participant S as 외부 소스<br/>(메일·캘린더·드라이브)
    participant L as lens-analysis /<br/>ops-rule-drift-check
    participant V as evidence-verifier
    participant B as audit-report-builder

    U->>A: /deal-audit 대상·기간·소스
    A->>U: 동의 확인 (본인 또는 위임)
    A->>C: scope.json
    C->>S: 읽기 전용 조회 (목록 → 선별 → 본문)
    S-->>C: 스레드·일정·파일 목록
    C->>C: data/raw/*.txt, evidence.jsonl, metrics.json 저장
    C-->>A: coverage 보고 (실패 소스 포함)
    A->>L: evidence.jsonl + metrics.json
    Note over L: 외부 소스를 다시 열지 않는다
    L-->>A: findings.json (증거 ID 필수)
    A->>V: 주장 문장 + 증거 ID 만 전달
    Note over V: 분석 추론·해석 메모는 받지 않는다<br/>data/raw 저장본만 읽는다 (읽기 전용)
    V-->>A: verdicts.json (확인 / 약화 / 반려)
    A->>B: findings + verdicts
    B-->>A: report.md (반려 제외, 약화는 재작성)
    A-->>U: 총괄 + 리포트 위치
    Note over U,B: 어느 화살표도 메일 발송·일정 변경·공유를 하지 않는다
```

## 2. 파일 계약도

단계 간 인터페이스는 파일이며, 각 파일은 스키마로 고정됩니다. `scripts/validate.py` 가 이 계약과 교차 규칙을 검사합니다.

```mermaid
flowchart LR
    subgraph IN[입력 계약]
        SC[scope.json<br/><i>scope.schema.json</i>]
    end
    subgraph COL[수집 산출]
        EV[evidence.jsonl<br/><i>evidence.schema.json</i>]
        ME[metrics.json<br/><i>metrics.schema.json</i>]
        RW[raw/*.txt<br/>검증용 원본 저장본]
    end
    subgraph ANA[분석 산출]
        FI[findings.json<br/><i>finding.schema.json</i>]
    end
    subgraph VER[검증 산출]
        VE[verdicts.json<br/><i>verdicts.schema.json</i>]
    end
    RP[report.md]

    SC --> EV
    SC --> ME
    EV --> FI
    ME --> FI
    FI -- 증거 ID 참조 --> EV
    FI --> VE
    VE -- finding_id 참조 --> FI
    RW -. 재확인 .-> VE
    FI --> RP
    VE --> RP
```

교차 규칙(`validate.py`):

| 규칙 | 위반 시 |
|------|---------|
| 모든 `evidence_ids`·`counterexample` 이 `evidence.jsonl` 에 존재 | 조립 중단 |
| 모든 발견 사항에 판정이 있고 고아 판정이 없음 | 조립 중단 |
| 비교쌍(`pair_with`)은 상호 참조 | 조립 중단 |
| `scope.sources` 가 모두 `metrics.coverage` 에 있음 | 조립 중단 |
| 강점/맹점 분량 2배 규칙, 실패 소스 | 경고 |

## 3. 관점 × 지표 × 스킬 매핑

| 관점 | 주 지표 | 분석 스킬 | 연결되는 후속 |
|------|---------|-----------|----------------|
| 1 의사결정 루프 | `resp_latency` `first_to_meeting_days` `post_meeting_memo` `silence_days` | lens-analysis | → 6 (공을 놓은 건이 재접근 대상) |
| 2 가격·조건 협상 | `concession_order` `rule_vs_quote` | lens-analysis | → 5 drift (규칙 vs 실제 견적) |
| 3 정체 구조 | `stall_stage_dist` `proposal_delta` `quote_to_next_touch` | lens-analysis | → 6 |
| 4 표현 패턴 | `opening_type_progress` `phrase_freq` `conclusion_position` | lens-analysis | → 8 (문형이 상대 역할에 맞는가) |
| 5 사고 습관 | 관점 횡단 + `tag_usage_rate` `followup_open_count` `empty_folder_count` `stated_followup_executed` | lens-analysis + **ops-rule-drift-check** | → 총괄 개선점 |
| 6 재접근 | `second_touch_to_nonresponders` `unanswered_inbound` `reapproach_response` | lens-analysis | → **reapproach-writer** (문면 초안) |
| 7 사내 연계 | `attendee_by_stage` `self_vs_escalate` | lens-analysis | → 총괄 "공유하면 좋은 것" |
| 8 정량·정성 | `lead_block_by_role` `figure_bias` `comparison_asset` | lens-analysis | → 4 |

## 4. 단계별 실패 시 되돌아가는 곳

```mermaid
flowchart TD
    S1[수집] -->|소스 접근 실패| N1[coverage 에 기록하고 계속]
    S2[분석] -->|증거 ID 없는 발견 사항| B1[분석으로 반송]
    S2 -->|증거가 모자람| B2[수집 재요청<br/>분석 중 임의 조회 금지]
    S3[검증] -->|반려율 30% 초과| B3[분석 규칙 재확인 후 전 관점 재분석]
    S3 -->|약화| W1[suggested_rewrite 로 문장 교체]
    S4[조립] -->|판정 없는 발견 사항| B4[조립 중단 - validate.py 오류]
```
