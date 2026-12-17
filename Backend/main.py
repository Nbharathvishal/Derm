from fastapi import FastAPI, File, UploadFile, Request
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
from pydub import AudioSegment
from transcription import transcribe_audio
from  app import get_answer_from_medical_bot

app = FastAPI()

# CORS setup
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Save uploaded file
    temp_path = f"{UPLOAD_FOLDER}/{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Convert to .wav
    output_wav_path = f"{UPLOAD_FOLDER}/{file.filename.split('.')[0]}.wav"
    try:
        audio = AudioSegment.from_file(temp_path, format="webm")
        audio.export(output_wav_path, format="wav")
        os.remove(temp_path)

        # Transcribe audio
        transcription = transcribe_audio(output_wav_path)

        return {
            "message": "ok",
            "transcription": transcription,
        }
    
    except Exception as e:
        return {"error": str(e)}

# Optional: For direct text question (not audio)
@app.post("/chatbot")
async def chatbot_route(request: Request):
    data = await request.json()
    question = data.get("question", "")
    print(question)
    if not question.strip():
        return {"error": "Empty question"}
    response = get_answer_from_medical_bot(question)
    return {"answer": response}
