import json
from datetime import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "data" / "agent_log.jsonl"
HOOK = None


def catat(jenis, isi):
    entri = {"waktu": datetime.now().isoformat(timespec="seconds"),
             "jenis": jenis, **isi}
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entri, ensure_ascii=False, default=str) + "\n")
    if HOOK is not None:
        HOOK(entri)
    if jenis == "tool_call":
        print(f"\n[TOOL] {isi['tool']}({isi['args']})")
        hasil = json.dumps(isi["hasil"], ensure_ascii=False, default=str)
        print(f"  -> {hasil[:300]}")
    else:
        print(f"\n[AGENT] {isi.get('teks', '')}")
