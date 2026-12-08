# data/

수집 결과와 중간 산출물을 두는 **로컬 작업 폴더**입니다. 이 폴더의 내용은 `.gitignore` 로 추적에서 제외됩니다.

| 파일 | 만드는 주체 | 내용 |
|------|-------------|------|
| `scope.json` | auditor | 대상자·기간·소스·기준일 |
| `evidence.jsonl` | evidence-collector | 증거 후보 1줄 1건 (원문 인용 포함) |
| `metrics.json` | evidence-collector | 집계 지표 |
| `findings.json` | lens-analysis / ops-rule-drift-check | 발견 사항 (`templates/finding.schema.json`) |
| `verdicts.json` | evidence-verifier | 발견 사항별 판정 |
| `inputs/` | 사용자 | 커넥터가 없을 때 쓰는 export 파일 |

실데이터가 들어가므로 이 폴더를 공유 드라이브나 다른 저장소로 옮기지 마세요.
