from fastapi import FastAPI, HTTPException

from agent.loop import jalankan_agent
from data.generator import buat_data
from data.scenarios import SCENARIOS, apply_scenario

app = FastAPI(title="Agent Logistik")


@app.get("/skenario")
def daftar_skenario():
    return list(SCENARIOS)


@app.post("/kejadian/{nama}")
def picu_kejadian(nama: str):
    if nama not in SCENARIOS:
        raise HTTPException(status_code=404, detail="Skenario tidak dikenal")
    buat_data()
    kejadian = apply_scenario(nama)
    ringkasan = jalankan_agent(
        "PERINGATAN OTOMATIS: " + kejadian["deskripsi"] +
        ". Tangani semua pengiriman terdampak sampai tuntas.")
    return {"kejadian": kejadian, "ringkasan": ringkasan}
