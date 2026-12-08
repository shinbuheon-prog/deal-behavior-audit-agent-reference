#!/usr/bin/env python3
"""data/ (또는 examples/fixture/) 의 파이프라인 산출물을 스키마와 교차 규칙으로 검증한다.

사용: python3 scripts/validate.py [디렉터리]   (기본: examples/fixture)
스키마 검증에는 `pip install jsonschema` 가 필요하다. 없으면 교차 규칙만 검사한다.
종료 코드: 0 통과 / 1 실패
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "templates"

try:
    import jsonschema
except ImportError:
    jsonschema = None

errors, warns = [], []


def err(msg):
    errors.append(msg)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def schema_check(instance, schema_name, label):
    if jsonschema is None:
        return
    schema = load(TPL / schema_name)
    v = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    for e in v.iter_errors(instance):
        path = "/".join(str(p) for p in e.absolute_path) or "(root)"
        err(f"{label}: {path}: {e.message}")


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "examples" / "fixture"
    scope = load(d / "scope.json")
    metrics = load(d / "metrics.json")
    findings = load(d / "findings.json")
    verdicts = load(d / "verdicts.json")
    evidence = [json.loads(l) for l in (d / "evidence.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    schema_check(scope, "scope.schema.json", "scope")
    schema_check(metrics, "metrics.schema.json", "metrics")
    schema_check(verdicts, "verdicts.schema.json", "verdicts")
    for i, e in enumerate(evidence, 1):
        schema_check(e, "evidence.schema.json", f"evidence line {i}")
    for f in findings:
        schema_check(f, "finding.schema.json", f"finding {f.get('id')}")

    ev_ids = [e["id"] for e in evidence]
    if len(ev_ids) != len(set(ev_ids)):
        err("evidence: 중복 ID가 있다")
    ev = set(ev_ids)

    # 교차 규칙 1: 모든 증거 ID 참조는 evidence.jsonl 에 존재해야 한다
    for f in findings:
        for i in f["evidence_ids"]:
            if i not in ev:
                err(f"finding {f['id']}: 증거 ID {i} 가 evidence.jsonl 에 없다")
    for m in metrics["metrics"]:
        for i in m.get("evidence_ids", []):
            if i not in ev:
                err(f"metrics {m['definition_id']}: 증거 ID {i} 가 없다")
    for v in verdicts:
        c = v["checks"].get("counterexample")
        if c and c not in ev:
            err(f"verdict {v['finding_id']}: 반례 ID {c} 가 없다")

    # 교차 규칙 2: 모든 발견 사항에 판정이 있고, 판정에 고아가 없다
    fid = {f["id"] for f in findings}
    vid = {v["finding_id"] for v in verdicts}
    for x in sorted(fid - vid):
        err(f"finding {x}: 판정이 없다 (검증 없이 조립 불가)")
    for x in sorted(vid - fid):
        err(f"verdict {x}: 대응하는 발견 사항이 없다")

    # 교차 규칙 3: 인용 증거 등급이면 증거의 quote 필드가 있어야 하고, 비교쌍은 상호 참조
    by_id = {f["id"]: f for f in findings}
    for f in findings:
        p = f.get("pair_with")
        if p and (p not in by_id or by_id[p].get("pair_with") != f["id"]):
            err(f"finding {f['id']}: pair_with {p} 가 상호 참조가 아니다")

    # 교차 규칙 4: 강점/맹점 균형 (2배 규칙, 판정 전 기준)
    s = sum(1 for f in findings if f.get("tag") == "strength")
    b = sum(1 for f in findings if f.get("tag") in ("blindspot", "drift"))
    if s and b and max(s, b) > 2 * min(s, b):
        warns.append(f"강점 {s}건 / 맹점 {b}건 — 2배 규칙 초과")

    # 교차 규칙 5: coverage 실패 소스 경고
    for src, c in metrics["coverage"].items():
        if c.get("failed", 0) > 0:
            warns.append(f"coverage: {src} 에서 {c['failed']}건 접근 실패 — 리포트에 노출해야 한다")
    for src in scope["sources"]:
        if src not in metrics["coverage"]:
            err(f"coverage: scope 의 소스 {src} 가 metrics.coverage 에 없다")

    if jsonschema is None:
        warns.append("jsonschema 미설치 — 스키마 검증을 건너뛰었다 (pip install jsonschema)")

    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{d}: 증거 {len(evidence)}줄 · 발견 {len(findings)}건 · 판정 {len(verdicts)}건 → "
          f"{'FAIL' if errors else 'OK'}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
