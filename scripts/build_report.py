#!/usr/bin/env python3
"""findings.json + verdicts.json 으로 리포트 뼈대를 조립한다 (audit-report-builder 의 결정적 부분).

규칙: rejected 는 본문에서 제외하고 부록에 사유만 남긴다 / weakened 는 suggested_rewrite 로 치환한다.
의미 있는 서술(관점 요지·총괄)은 사람이나 에이전트가 이 뼈대 위에 쓴다.

사용: python3 scripts/build_report.py [디렉터리] [출력 파일]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LENS = {1: "의사결정 루프", 2: "가격·조건 협상", 3: "정체·실주의 공통 구조", 4: "표현 패턴",
        5: "사고·판단의 습관", 6: "재접근", 7: "사내 연계", 8: "정량 vs 정성"}


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "examples" / "fixture"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else d / "report.sample.md"
    scope, metrics = load(d / "scope.json"), load(d / "metrics.json")
    findings, verdicts = load(d / "findings.json"), {v["finding_id"]: v for v in load(d / "verdicts.json")}

    lines = [f"# {scope['subject']} 商談行動カルテ (뼈대)", "",
             f"기준일 {scope['as_of']} · 기간 {scope['from']} ~ {scope['to']}", "",
             "## 근거 데이터에 대하여", ""]
    for src, c in metrics["coverage"].items():
        lines.append(f"- {src}: 조회 {c['listed']}건 / 본문 확인 {c.get('body_read', '-')}건 / 접근 실패 {c['failed']}건")
    lines += ["- 근거로 쓰지 않은 것: AI와의 과거 대화, 본인의 회상, 제3자 평판", ""]

    rejected = []
    for n in range(1, 9):
        items = [f for f in findings if f["lens"] == n]
        lines += [f"## 관점 {n:02d} · {LENS[n]}", ""]
        shown = 0
        for f in items:
            v = verdicts.get(f["id"])
            if not v:
                raise SystemExit(f"판정 없는 발견 사항: {f['id']} (validate.py 먼저 실행)")
            if v["verdict"] == "rejected":
                rejected.append((f["id"], v.get("alternative_explanation", "")))
                continue
            text = f["claim"] if v["verdict"] == "confirmed" else v["suggested_rewrite"]
            mark = "" if v["verdict"] == "confirmed" else " *(검증에서 약화됨)*"
            lines.append(f"- **{f['id']}** [{f['claim_type']}/{f['confidence']}] {text}{mark}")
            lines.append(f"  - 증거: {', '.join(f['evidence_ids'])}")
            lines.append(f"  - 대안 설명: {f['alternative_explanation']}")
            shown += 1
        if not shown:
            lines.append("해당 없음 (이 관점의 검증 통과 발견 사항 없음)")
        lines.append("")

    lines += ["## 총괄", "", "| 칸 | 내용 |", "|----|------|"]
    for k in ["최대 강점", "최대 맹점", "가장 중요한 개선점", "잘 되고 있다고 추정되는 것",
              "잘 안 되고 있다고 추정되는 것", "타인에게 공유하면 좋은 것"]:
        lines.append(f"| {k} | _(작성 필요)_ |")
    lines += ["", "## 부록 · 제외된 주장", ""]
    lines += [f"- {i}: {why}" for i, why in rejected] or ["- 없음"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
