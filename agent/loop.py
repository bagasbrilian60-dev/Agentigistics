import inspect
import json

from agent import llm
from agent.logger import catat
from agent.prompts import get_system_prompt
from tools.registry import SEMUA_TOOLS, TOOLS_BY_NAME

MAKS_LANGKAH = 25


def jalankan_agent(tugas: str, lang: str = "id") -> str:
    pesan = [
        {"role": "system", "content": get_system_prompt(lang)},
        {"role": "user", "content": tugas},
    ]
    for _ in range(MAKS_LANGKAH):
        print("[AGENT] berpikir...", flush=True)
        msg = llm.chat(pesan, SEMUA_TOOLS)

        if not msg.tool_calls:
            teks = msg.content or ""
            catat("jawaban_akhir", {"teks": teks, "_lang": lang})
            return teks

        ids = [tc.id or f"call_{i}" for i, tc in enumerate(msg.tool_calls)]
        pesan.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": ids[i], "type": "function",
                 "function": {"name": tc.function.name,
                              "arguments": tc.function.arguments or "{}"}}
                for i, tc in enumerate(msg.tool_calls)
            ],
        })

        for i, tc in enumerate(msg.tool_calls):
            nama = tc.function.name
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            fungsi = TOOLS_BY_NAME.get(nama)
            if fungsi is None:
                hasil = {"error": f"Tool {nama} tidak ada"}
            else:
                try:
                    hasil = fungsi(**args)
                except TypeError as e:
                    param = list(inspect.signature(fungsi).parameters)
                    hasil = {"error": str(e), "parameter_yang_benar": param}
                except Exception as e:
                    hasil = {"error": str(e)}
            catat("tool_call", {"tool": nama, "args": args, "hasil": hasil, "_lang": lang})
            pesan.append({
                "role": "tool",
                "tool_call_id": ids[i],
                "content": json.dumps(hasil, ensure_ascii=False, default=str),
            })

    catat("jawaban_akhir", {"teks": "Berhenti: batas langkah tercapai.", "_lang": lang})
    return "Berhenti: batas langkah tercapai."
