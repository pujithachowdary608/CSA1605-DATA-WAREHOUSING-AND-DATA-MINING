"""Runs all queries at four sizes, saves results.json and draws graphs."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import setup_data, structures, q1, q2, q3
from common import connect, run_query, SCHEMAS
SIZES = [1000, 10000, 100000, 1000000]; res = []
for n in SIZES:
    oltp_s, star_s = setup_data.build(n); extra, fact, agg = structures.build()
    r = dict(n=n, oltp_s=oltp_s, star_s=star_s, extra=extra, fact=fact, agg=agg, q={})
    for i, q in enumerate([q1,q2,q3], 1):
        r["q"][f"Q{i}"] = {s:{k:v for k,v in m.items() if k not in ("result","plan")}
                           for s,m in run_query(connect(), q.TITLE, q.QUERIES).items()}
    res.append(r)
json.dump(res, open("results.json","w"))
for key, label in [("ms","Execution time (ms)"), ("rows","Rows read")]:
    fig, ax = plt.subplots(1,3,figsize=(12,3.6))
    for a, q in zip(ax, ["Q1","Q2","Q3"]):
        for s, name in SCHEMAS.items():
            a.loglog(SIZES, [max(r["q"][q][s][key], .001) for r in res], marker="o", label=name)
        a.set_title(q); a.set_xlabel("order lines")
    ax[0].set_ylabel(label); ax[0].legend(fontsize=7); fig.tight_layout(); fig.savefig(key+".png", dpi=150)
