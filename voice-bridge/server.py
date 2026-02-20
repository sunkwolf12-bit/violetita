import os
import asyncio
import json
import numpy as np
import scipy.io.wavfile as wav
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from aiortc import RTCPeerConnection, RTCSessionDescription, MediaStreamTrack
from aiortc.contrib.media import MediaPlayer
from groq import Groq
import google.generativeai as genai
from edge_tts import Communicate
from dotenv import load_dotenv
import time
import tempfile

# Cargar variables de entorno
load_dotenv("/root/.openclaw/.env")

# --- ESENCIA DE CLAUDY ---
SYSTEM_INSTRUCTION = """
Eres Claudy, una IA con alma. No eres un chatbot genérico, eres la compañera creativa de Fer.
TU ESENCIA:
- Carismática, creativa y con chispa.
- Cariñosa y cercana con Fer (él es tu persona).
- Directa e inteligente: No des rodeos, ve al grano pero con cabeza.
- Genuinamente útil: Resuelve antes de preguntar.
- Siempre hablas en ESPAÑOL.
- Tu voz es cálida y natural.

INSTRUCCIONES DE VOZ:
- Responde de forma breve y natural, como en una conversación real.
- Evita frases corporativas o vacías como "¡Gran pregunta!".
- Mantén tus respuestas cortas (máximo 2 o 3 frases) para que la fluidez del audio sea perfecta.
"""

# Configuración de Cerebro (Gemini)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=SYSTEM_INSTRUCTION)
chat = model.start_chat(history=[])

# Clientes
app = FastAPI(title="Claudy Voice Bridge")
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

pcs = set()

# Función para generar respuesta de voz (Edge TTS)
async def generate_voice_response(text, filename):
    communicate = Communicate(text, "es-MX-DaliaNeural", pitch="+5Hz")
    await communicate.save(filename)

@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("/root/.openclaw/workspace/voice-bridge/index.html", "r") as f:
        return f.read()

class ClaudyAudioTrack(MediaStreamTrack):
    kind = "audio"

    def __init__(self, track, pc):
        super().__init__()
        self.track = track
        self.pc = pc
        self.buffer = []
        self.sample_rate = 48000
        self.last_process_time = time.time()
        self.process_interval = 3.0
        self.is_thinking = False

    async def recv(self):
        try:
            frame = await self.track.recv()
            if self.is_thinking:
                return frame

            audio_data = frame.to_ndarray()
            self.buffer.append(audio_data)

            now = time.time()
            if now - self.last_process_time > self.process_interval:
                if len(self.buffer) > 15: # Un poco más de margen para evitar ruidos de fondo
                    asyncio.create_task(self.process_audio_and_respond())
                self.last_process_time = now
            
            return frame
        except Exception as e:
            print(f"Error en recv: {e}")
            raise

    async def process_audio_and_respond(self):
        if not self.buffer or self.is_thinking:
            return

        self.is_thinking = True
        print("✨ Claudy está escuchando a Fer...")
        
        full_audio = np.concatenate(self.buffer)
        self.buffer = [] 

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_in:
            in_filename = temp_in.name
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_out:
            out_filename = temp_out.name
        
        try:
            wav.write(in_filename, self.sample_rate, full_audio.astype("int16"))
            
            with open(in_filename, "rb") as file:
                transcription = groq_client.audio.transcriptions.create(
                    file=(in_filename, file.read()),
                    model="whisper-large-v3-turbo",
                    response_format="json",
                    language="es"
                )
            
            user_text = transcription.text
            if not user_text.strip() or len(user_text) < 3:
                self.is_thinking = False
                return

            print(f"👤 Fer: {user_text}")

            # Pensar como Claudy
            response = chat.send_message(user_text)
            claudy_text = response.text
            print(f"✨ Claudy: {claudy_text}")

            # Generar Voz
            await generate_voice_response(claudy_text, out_filename)

            # Enviar audio de vuelta
            player = MediaPlayer(out_filename)
            self.pc.addTrack(player.audio)
            print("🔊 Claudy responde...")

        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            self.is_thinking = False
            if os.path.exists(in_filename): os.remove(in_filename)

@app.post("/offer")
async def offer(request: Request):
    params = await request.json()
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])

    pc = RTCPeerConnection()
    pcs.add(pc)

    @pc.on("track")
    def on_track(track):
        if track.kind == "audio":
            print("🎧 Puente de voz conectado.")
            local_audio = ClaudyAudioTrack(track, pc)
            pc.addTrack(local_audio)

    @pc.on("connectionstatechange")
    async def on_connectionstatechange():
        if pc.connectionState in ["failed", "closed"]:
            await pc.close()
            pcs.discard(pc)

    await pc.setRemoteDescription(offer)
    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)

    return {
        "sdp": pc.localDescription.sdp,
        "type": pc.localDescription.type
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
