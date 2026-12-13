#!/usr/bin/env python
# harness-perf-audit — DSH/Magpie 运行效能一键体检
# 用法: python audit_usage.py [--json out.json] [--days 7]
# 数据源: %USERPROFILE%\.config\magpie\usage.jsonl
import json, sys, os, collections, statistics, argparse, datetime
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def find_usage():
    home = os.path.expanduser("~")
    for p in (os.path.join(home, ".config", "magpie", "usage.jsonl"),
              r"C:\Users\c\.config\magpie\usage.jsonl"):
        if os.path.exists(p): return p
    return None

def num(x):
    try: return float(x)
    except Exception: return None

def stat(a):
    if not a: return {"n":0}
    b = sorted(a)
    return {"n":len(a), "median":b[len(b)//2], "mean":round(statistics.mean(a),1),
            "p90":b[int(len(b)*0.9)], "max":b[-1]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="把报告另存为 JSON")
    ap.add_argument("--days", type=int, default=0, help="只统计最近 N 天（0=全部）")
    args = ap.parse_args()

    path = find_usage()
    if not path:
        print("usage.jsonl not found"); sys.exit(1)

    records = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            try: records.append(json.loads(line))
            except Exception: pass

    if args.days > 0:
        cutoff = (datetime.datetime.now() - datetime.timedelta(days=args.days)).isoformat()
        records = [r for r in records if (r.get("t") or "") >= cutoff]

    print(f"=== harness-perf-audit · {datetime.datetime.now():%Y-%m-%d %H:%M} ===")
    print(f"source: {path}")
    print(f"records: {len(records)}  range: {records[0].get('t','?')} → {records[-1].get('t','?')}")

    # ---- 1. retry waste ----
    extra = sum(max(0, (num(r.get("tries")) or 1) - 1) for r in records)
    ratio = extra / len(records) if records else 0
    print(f"\n[1] 重试浪费: {int(extra)} 次额外上游尝试 / {len(records)} 调用 = {ratio:.1%}  (目标 <5%)")
    per = collections.defaultdict(lambda: [0,0])
    for r in records:
        p = r.get("provider") or "?"
        per[p][1] += 1
        per[p][0] += max(0, (num(r.get("tries")) or 1) - 1)
    worst = sorted(per.items(), key=lambda kv: -(kv[1][0]/max(1,kv[1][1])))[:8]
    for p,(e,n) in worst:
        if n >= 10: print(f"    {p:22s} 放大 {e/max(1,n):.2f}×  ({int(e)}/{n})")

    # ---- 2. prompt size ----
    sys_b=[]; tools_b=[]; comb=[]
    for r in records:
        up = r.get("up_parts") or {}
        if "system" in up: sys_b.append(float(up["system"]))
        if "tools" in up: tools_b.append(float(up["tools"]))
        if "system" in up and "tools" in up: comb.append(float(up["system"])+float(up["tools"]))
    s1, s2, s3 = stat(sys_b), stat(tools_b), stat(comb)
    print(f"\n[2] 上下文固定税: tools+system 中位 {s3.get('median',0)/1024:.0f}KB ≈ {s3.get('median',0)/4/1000:.1f}K tokens (目标 ≤30KB)")
    print(f"    system  中位 {s1.get('median',0)/1024:.0f}KB  p90 {s1.get('p90',0)/1024:.0f}KB  max {s1.get('max',0)/1048576:.1f}MB")
    print(f"    tools   中位 {s2.get('median',0)/1024:.0f}KB  p90 {s2.get('p90',0)/1024:.0f}KB  max {s2.get('max',0)/1048576:.1f}MB")

    # ---- 3. time split ----
    over=[]
    for r in records:
        ms, fl = num(r.get("ms")), num(r.get("flow_ms"))
        if ms is not None and fl is not None and ms>0: over.append(max(0,ms-fl)/ms)
    if over:
        print(f"\n[3] 非生成耗时占比(排队/TTFT/重试): 均值 {statistics.mean(over):.0%}  中位 {statistics.median(over):.0%}  (越低越好)")

    # ---- 4. errors ----
    st = collections.Counter(r.get("status") for r in records)
    ok = st.get(200,0)
    print(f"\n[4] 状态分布: 200={ok}({ok/len(records):.1%})", 
          " ".join(f"{k}={v}" for k,v in st.most_common(8) if k!=200))
    big = [r for r in records if (num(r.get("up_bytes")) or 0) > 1_000_000]
    print(f"    >1MB 巨型请求(多为图像内联): {len(big)} 次")

    if args.json:
        out = {"generated": datetime.datetime.now().isoformat(), "records": len(records),
               "retry_waste": {"extra": extra, "ratio": ratio},
               "prompt": {"system": s1, "tools": s2, "combined": s3},
               "non_flow_fraction": {"mean": round(statistics.mean(over),3)} if over else {},
               "status": dict(st), "oversize_requests": len(big)}
        with open(args.json, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"\nJSON saved: {args.json}")

if __name__ == "__main__":
    main()
