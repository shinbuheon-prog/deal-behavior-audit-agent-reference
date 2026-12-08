# 가상 데이터 예시 (실제 사례 아님)

아래는 형식을 보여 주기 위해 **전부 지어낸** 데이터로 만든 발견 사항 예시입니다. 인물·회사·수치는 실제와 무관합니다.

## 예 1 — 관점 6 (재접근) · 비교쌍

```json
{
  "id": "F-06-01",
  "lens": 6,
  "tag": "strength",
  "claim": "같은 상대(예산 담당 A)에게 보낸 두 번의 독촉 중, 선택지 2개·자기 쪽 기한·거절 허용 세 요소를 갖춘 문면(T+18일)만 7분 안에 회신을 얻었고, 기한만 상대에게 요구한 문면(T+0일)은 무응답이었다.",
  "evidence_ids": ["E-M-0012", "E-M-0031"],
  "evidence_grade": "quote",
  "claim_type": "correlation",
  "metric_refs": ["reapproach_response"],
  "confidence": "medium",
  "alternative_explanation": "두 번째 발송 시점에 상대 내부 검토가 마침 끝났을 가능성",
  "pair_with": "F-06-02"
}
```

```json
{
  "id": "F-06-02",
  "lens": 6,
  "tag": "blindspot",
  "claim": "같은 3요소 중 '자기 쪽 기한 선언'이 빠진 재접근 메일 6건은 모두 상대 회신이 없었다(0/6).",
  "evidence_ids": ["E-M-0044", "E-M-0045", "E-M-0046"],
  "evidence_grade": "aggregate",
  "claim_type": "correlation",
  "metric_refs": ["reapproach_response"],
  "confidence": "medium",
  "alternative_explanation": "해당 6건의 상대가 처음부터 관심이 낮았을 가능성",
  "pair_with": "F-06-01"
}
```

## 예 2 — 관점 5 (사고 습관) · 제도 vs 운영

```json
{
  "id": "F-05-04",
  "lens": 5,
  "tag": "drift",
  "claim": "팔로업 전용 캘린더의 등록 12건이 모두 첫 3주 안에 몰려 있고, 종결 규칙(완료 시 삭제)이 지켜진 건은 0/12다.",
  "evidence_ids": ["E-C-0020", "E-C-0021", "E-C-0031"],
  "evidence_grade": "aggregate",
  "claim_type": "correlation",
  "metric_refs": ["followup_open_count"],
  "confidence": "high",
  "alternative_explanation": "팔로업 관리를 다른 도구로 옮겼을 가능성(해당 도구는 수집 범위 밖)"
}
```

## 예 3 — 관점 1 (의사결정 루프) · 데이터 부족 처리

```json
{
  "id": "F-01-09",
  "lens": 1,
  "tag": "not_applicable",
  "claim": "해당 없음 — 체결까지 간 건이 1건뿐이라 결착 건과 정체 건의 비교쌍을 만들 수 없다.",
  "evidence_ids": ["E-M-0003"],
  "evidence_grade": "none",
  "claim_type": "descriptive",
  "confidence": "low",
  "alternative_explanation": "기간을 넓히면 비교쌍이 생길 수 있음"
}
```

## 검증 판정 예

```json
{
  "finding_id": "F-06-02",
  "verdict": "weakened",
  "checks": {"evidence_exists": true, "numbers_reproduced": false, "counterexample": "E-M-0049", "notation_ok": true},
  "alternative_explanation": "수신자 중 1곳은 다른 경로(전화)로 답했을 가능성",
  "suggested_rewrite": "자기 쪽 기한 선언이 빠진 재접근 메일 7건 중 메일 회신이 확인된 것은 1건이다(1/7)."
}
```

## 총괄 칸 예 (형식만)

| 칸 | 예 |
|----|----|
| 최대 강점 | 불리한 결론을 먼저 말하고도 다음 대안을 붙여 관계를 유지하는 문형(증거 4건) |
| 최대 맹점 | 무응답 상대에게 2차 접촉을 하지 않는 습관(0/18) |
| 가장 중요한 개선점 | 재접근 3요소를 정체 상위 3건에 적용 (적용 순서: 견적 제출 후 무음 기간이 긴 건 → 면담 후 메모 없는 건) |
