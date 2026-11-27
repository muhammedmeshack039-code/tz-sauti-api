import tempfile
import edge_tts
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Tanzania Swahili TTS API (32 Characters)")

# Ruhusu website yako (Frontend) kuwasiliana na API hii
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wahusika 32 wa Kiswahili (Tanzania & Afrika Mashariki) wenye hisia na mitindo tofauti
CHARACTERS = {
    # --- SAUTI ZA KIUME (TANZANIA - DAUDI) ---
    "daudi_asili": {"name": "Daudi (Mtangazaji Asili - TZ)", "voice": "sw-TZ-DaudiNeural", "rate": "+0%", "pitch": "+0Hz"},
    "juma_tangazo": {"name": "Juma (Tangazo la Biashara)", "voice": "sw-TZ-DaudiNeural", "rate": "+12%", "pitch": "+3Hz"},
    "mzee_jongo": {"name": "Mzee Jongo (Busara na Hekima)", "voice": "sw-TZ-DaudiNeural", "rate": "-15%", "pitch": "-8Hz"},
    "baraka_habari": {"name": "Baraka (Msomaji wa Habari)", "voice": "sw-TZ-DaudiNeural", "rate": "+4%", "pitch": "-2Hz"},
    "dogo_janjaro": {"name": "Dogo Janja (Kijana Mchangamfu)", "voice": "sw-TZ-DaudiNeural", "rate": "+15%", "pitch": "+6Hz"},
    "mwalimu_nyerere_style": {"name": "Mwalimu (Hotuba Tulivu)", "voice": "sw-TZ-DaudiNeural", "rate": "-10%", "pitch": "-4Hz"},
    "sheikh_salim": {"name": "Salim (Mawaidha na Ibada)", "voice": "sw-TZ-DaudiNeural", "rate": "-12%", "pitch": "-5Hz"},
    "baba_mwajuma": {"name": "Baba Mwajuma (Sauti Nzito)", "voice": "sw-TZ-DaudiNeural", "rate": "-5%", "pitch": "-10Hz"},
    "mc_pilipili": {"name": "MC Kazi (Mshereheshaji)", "voice": "sw-TZ-DaudiNeural", "rate": "+18%", "pitch": "+5Hz"},
    "kaka_mkuu": {"name": "Kaka Mkuu (Ushauri na Elimu)", "voice": "sw-TZ-DaudiNeural", "rate": "-3%", "pitch": "-1Hz"},

    # --- SAUTI ZA KIKE (TANZANIA - REHEMA) ---
    "rehema_asili": {"name": "Rehema (Sauti Asili - TZ)", "voice": "sw-TZ-RehemaNeural", "rate": "+0%", "pitch": "+0Hz"},
    "asha_tangazo": {"name": "Asha (Tangazo Changamfu)", "voice": "sw-TZ-RehemaNeural", "rate": "+14%", "pitch": "+4Hz"},
    "neema_hadithi": {"name": "Neema (Msimulizi wa Hadithi)", "voice": "sw-TZ-RehemaNeural", "rate": "-8%", "pitch": "-2Hz"},
    "bibi_titi": {"name": "Bibi Mwajuma (Mhenga Tulivu)", "voice": "sw-TZ-RehemaNeural", "rate": "-16%", "pitch": "-7Hz"},
    "siti_habari": {"name": "Siti (Mtangazaji wa Redio)", "voice": "sw-TZ-RehemaNeural", "rate": "+6%", "pitch": "+1Hz"},
    "zainab_upendo": {"name": "Zainab (Sauti Laini na Upendo)", "voice": "sw-TZ-RehemaNeural", "rate": "-10%", "pitch": "+2Hz"},
    "halima_haraka": {"name": "Halima (Kasi ya Mitandao/TikTok)", "voice": "sw-TZ-RehemaNeural", "rate": "+20%", "pitch": "+5Hz"},
    "mama_amina": {"name": "Mama Amina (Malezi na Nasaha)", "voice": "sw-TZ-RehemaNeural", "rate": "-6%", "pitch": "-4Hz"},
    "dada_fatma": {"name": "Dada Fatma (Huduma kwa Wateja)", "voice": "sw-TZ-RehemaNeural", "rate": "+2%", "pitch": "+2Hz"},
    "subira_huzuni": {"name": "Subira (Sauti ya Simanzi/Polepole)", "voice": "sw-TZ-RehemaNeural", "rate": "-18%", "pitch": "-3Hz"},

    # --- SAUTI ZA ZIADA ZA KISWAHILI (RAFIKI & ZURI - KWA UTOFAUTI ZAIDI) ---
    "rafiki_asili": {"name": "Rafiki (Kijana wa Mjini)", "voice": "sw-KE-RafikiNeural", "rate": "+0%", "pitch": "+0Hz"},
    "kobe_mzee": {"name": "Mzee Kobe (Sauti Nzito Sana)", "voice": "sw-KE-RafikiNeural", "rate": "-14%", "pitch": "-9Hz"},
    "chui_msisimko": {"name": "Chui (Msisimko wa Michezo)", "voice": "sw-KE-RafikiNeural", "rate": "+18%", "pitch": "+4Hz"},
    "simba_mamlaka": {"name": "Simba (Sauti ya Mamlaka)", "voice": "sw-KE-RafikiNeural", "rate": "-6%", "pitch": "-6Hz"},
    "kipusa_kijana": {"name": "Kipusa (Sauti Nyembamba)", "voice": "sw-KE-RafikiNeural", "rate": "+10%", "pitch": "+7Hz"},
    "msimulizi_usiku": {"name": "Msimulizi wa Usiku (Simulizi)", "voice": "sw-KE-RafikiNeural", "rate": "-12%", "pitch": "-5Hz"},
    "zuri_asili": {"name": "Zuri (Sauti Angavu)", "voice": "sw-KE-ZuriNeural", "rate": "+0%", "pitch": "+0Hz"},
    "malaika_mtoto": {"name": "Malaika (Sauti ya Kitoto/Uchangamfu)", "voice": "sw-KE-ZuriNeural", "rate": "+12%", "pitch": "+9Hz"},
    "zawadi_biashara": {"name": "Zawadi (Mauzo na Promosheni)", "voice": "sw-KE-ZuriNeural", "rate": "+15%", "pitch": "+3Hz"},
    "bahati_utulivu": {"name": "Bahati (Tafakari na Utulivu)", "voice": "sw-KE-ZuriNeural", "rate": "-14%", "pitch": "-3Hz"},
    "faraja_elimu": {"name": "Faraja (Mwalimu wa Darasa)", "voice": "sw-KE-ZuriNeural", "rate": "-4%", "pitch": "-1Hz"},
    "pendo_simulizi": {"name": "Pendo (Riwaya na Mashairi)", "voice": "sw-KE-ZuriNeural", "rate": "-9%", "pitch": "-2Hz"},
}

class TTSRequest(BaseModel):
    text: str
    character_id: str = "daudi_asili"
    custom_rate: str = None   # Mfano: "+10%" au "-10%" (hiari)
    custom_pitch: str = None  # Mfano: "+5Hz" au "-5Hz" (hiari)

@app.get("/")
def home():
    return {"status": "API ya Sauti ya Kiswahili iko hewani!", "total_characters": len(CHARACTERS)}

@app.get("/characters")
def get_characters():
    return [
        {"id": key, "name": val["name"]}
        for key, val in CHARACTERS.items()
    ]

@app.post("/generate")
async def generate_speech(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Tafadhali andika maandishi kwanza.")
    
    if req.character_id not in CHARACTERS:
        raise HTTPException(status_code=404, detail="Mhusika hajapatikana.")

    char = CHARACTERS[req.character_id]
    rate = req.custom_rate if req.custom_rate else char["rate"]
    pitch = req.custom_pitch if req.custom_pitch else char["pitch"]

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    temp_path = temp_file.name
    temp_file.close()

    try:
        communicate = edge_tts.Communicate(
            text=req.text,
            voice=char["voice"],
            rate=rate,
            pitch=pitch
        )
        await communicate.save(temp_path)
        return FileResponse(temp_path, media_type="audio/mp3", filename="sauti_tz.mp3")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hitilafu imetokea: {str(e)}")
