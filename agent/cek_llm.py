import os

from agent import llm

if __name__ == "__main__":
    print("Key OpenRouter terisi:", bool(os.getenv("OPENROUTER_API_KEY")))
    print("Urutan model:", llm.RANTAI)
    msg = llm.chat([{"role": "user", "content": "Balas satu kata saja: siap"}])
    print("Jawaban:", msg.content)
