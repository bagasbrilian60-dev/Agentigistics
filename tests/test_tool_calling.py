import ollama

def cek_cuaca(kota: str) -> str:
    """Cek cuaca di sebuah kota.

    Args:
        kota: Nama kota.
    """
    return f"Cuaca di {kota}: hujan deras"

resp = ollama.chat(
    model="qwen3:4b",
    messages=[{"role": "user", "content": "Bagaimana cuaca di Jakarta?"}],
    tools=[cek_cuaca],
)
print(resp.message.tool_calls)