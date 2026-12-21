import inspect
import os
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1"
OLLAMA_URL = "http://localhost:11434/v1"
RANTAI = [m.strip() for m in os.getenv("MODEL_CHAIN", "ollama:qwen3:4b").split(",")
          if m.strip()]
TIMEOUT_API = float(os.getenv("TIMEOUT_API", "60"))
TIMEOUT_OLLAMA = float(os.getenv("TIMEOUT_OLLAMA", "600"))

_TIPE = {str: "string", int: "integer", float: "number", bool: "boolean"}


def _ket_argumen(doc):
    hasil = {}
    if "Args:" not in doc:
        return hasil
    for baris in doc.split("Args:")[1].splitlines():
        if ":" in baris:
            nama, _, ket = baris.strip().partition(":")
            hasil[nama.strip()] = ket.strip()
    return hasil


def buat_skema(fungsi):
    doc = inspect.getdoc(fungsi) or ""
    ket = _ket_argumen(doc)
    props, wajib = {}, []
    for nama, p in inspect.signature(fungsi).parameters.items():
        props[nama] = {"type": _TIPE.get(p.annotation, "string"),
                       "description": ket.get(nama, "")}
        if p.default is inspect.Parameter.empty:
            wajib.append(nama)
    params = {"type": "object", "properties": props}
    if wajib:
        params["required"] = wajib
    return {"type": "function", "function": {
        "name": fungsi.__name__,
        "description": doc.split("Args:")[0].strip(),
        "parameters": params}}


def _klien(model):
    if model.startswith("ollama:"):
        klien = OpenAI(base_url=OLLAMA_URL, api_key="ollama",
                       timeout=TIMEOUT_OLLAMA, max_retries=0)
        return klien, model[len("ollama:"):]
    kunci = os.getenv("OPENROUTER_API_KEY")
    if not kunci:
        raise RuntimeError("OPENROUTER_API_KEY belum diisi di .env")
    klien = OpenAI(base_url=OPENROUTER_URL, api_key=kunci,
                   timeout=TIMEOUT_API, max_retries=0)
    return klien, model


def chat(messages, tools=None):
    skema = [buat_skema(f) for f in tools] if tools else None
    gagal = []
    for model in RANTAI:
        try:
            klien, nama = _klien(model)
            mulai = time.time()
            kwargs = {"model": nama, "messages": messages, "temperature": 0}
            if skema:
                kwargs["tools"] = skema
            resp = klien.chat.completions.create(**kwargs)
            pesan = resp.choices[0].message
            print(f"[LLM] {model} ({time.time() - mulai:.0f} dtk)", flush=True)
            return pesan
        except Exception as e:
            gagal.append(f"{model}: {type(e).__name__}")
            print(f"[LLM] {model} gagal ({type(e).__name__}), coba model berikutnya",
                  flush=True)
    raise RuntimeError("Semua model gagal: " + "; ".join(gagal))
