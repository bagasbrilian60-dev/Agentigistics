import sys

from data.generator import buat_data
from data.scenarios import apply_scenario
from agent.loop import jalankan_agent

if __name__ == "__main__":
    nama = sys.argv[1] if len(sys.argv) > 1 else "jalan_tutup"
    buat_data()
    kejadian = apply_scenario(nama)
    print("\nKEJADIAN:", kejadian["deskripsi"])
    tugas = ("PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
             ". Tangani semua pengiriman terdampak sampai tuntas.")
    jalankan_agent(tugas)
