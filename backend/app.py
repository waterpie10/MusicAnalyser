from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
import tempfile
import os
from analysis.preprocess import save_upload_to_wav
from analysis.beats_key_chords import analyze_chords_key_bpm
from analysis.transcription import transcribe_melody_to_midi

app = FastAPI()

# Electron UI will call this locally
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    with tempfile.TemporaryDirectory() as tmp:
        wav_path = os.path.join(tmp, "input.wav")
        await save_upload_to_wav(file, wav_path)

        result = analyze_chords_key_bpm(wav_path)
        return JSONResponse(result)

@app.post("/transcribe_melody")
async def transcribe_melody(file: UploadFile = File(...)):
    with tempfile.TemporaryDirectory() as tmp:
        wav_path = os.path.join(tmp, "input.wav")
        await save_upload_to_wav(file, wav_path)

        produced_midi_path = transcribe_melody_to_midi(wav_path)

        return FileResponse(
            produced_midi_path,
            media_type="audio/midi",
            filename="melody.mid"
        )

