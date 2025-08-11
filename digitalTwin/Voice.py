import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import openai
import tkinter as tk
import threading

openai.api_key = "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"  # 🔐 Ta clé API OpenAI ici

samplerate = 16000
index_micro = 18  # À adapter selon ta config


def upload_and_transcribe():
    result = {"text": None}
    is_recording = {"flag": False}
    audio_data = []

    def start_recording():
        sd.default.device = index_micro
        sd.default.samplerate = samplerate
        sd.default.channels = 1

        def callback(indata, frames, time_info, status):
            if is_recording["flag"]:
                audio_data.append(indata.copy())
                amp = np.max(np.abs(indata))
                root.after(0, amplitude_var.set, f"🎙️ Amplitude : {amp:.2f}")

        is_recording["flag"] = True
        stream = sd.InputStream(callback=callback)
        stream.start()

        def wait_stop():
            while is_recording["flag"]:
                sd.sleep(100)
            stream.stop()
            stream.close()
            root.quit()

        threading.Thread(target=wait_stop).start()

    def stop_recording():
        is_recording["flag"] = False

    def on_exit():
        result["text"] = "exit"
        is_recording["flag"] = False
        root.quit()

    # Interface utilisateur
    root = tk.Tk()
    root.title("Assistant vocal")
    root.geometry("300x150")
    root.attributes("-topmost", True)

    amplitude_var = tk.StringVar(value="Amplitude : ?")

    tk.Button(root, text="🎤 Parler", command=start_recording).pack(pady=5)
    tk.Label(root, textvariable=amplitude_var).pack()
    tk.Button(root, text="✅ Fin de parole", command=stop_recording).pack(pady=5)
    tk.Button(root, text="❌ Exit", command=on_exit).pack(pady=5)

    root.mainloop()
    root.destroy()

    if result["text"] == "exit":
        return "exit"

    if not audio_data:
        print("❌ Aucun son capté.")
        return ""

    # === Reprise EXACTE de ton code fonctionnel ===
    audio = np.concatenate(audio_data, axis=0)

    amp = np.max(np.abs(audio))
    print(f"📈 Amplitude captée : {amp}")
    if amp < 0.01:
        print("⚠️ Signal trop faible. Essaie de parler plus fort ou change de micro.")
        return ""

    # === Sauvegarde ===
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
        sf.write(tmpfile.name, audio, samplerate)
        path = tmpfile.name
        print(f"💾 Audio sauvegardé : {path}")

    # === Whisper ===
    try:
        with open(path, "rb") as f:
            client = openai.OpenAI(api_key=openai.api_key)
            transcription = client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                response_format="text"
            )
        print("📝 Transcription :", transcription)
        return transcription
    except Exception as e:
        print(f"❌ Erreur Whisper : {e}")
        return ""


from kokoro import KPipeline
import sounddevice as sd
import numpy as np

# ✅ Instanciation du pipeline français
kp = KPipeline(lang_code="a")

def speak_kokoro(text, voice='af_heart'):
    sd.default.device = (None, 3)  # à adapter selon ton système
    try:
        for _, _, audio in kp(text, voice=voice):
            audio = np.squeeze(audio)
            sd.play(audio, samplerate=24000)
            sd.wait()
    finally:
        sd.stop()
