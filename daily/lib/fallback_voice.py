"""Free backup narrator (Piper, offline, CPU) for days when ElevenLabs credits run out.
usage: python daily/lib/fallback_voice.py <cz|en> <script.txt> <episode_dir>
Writes <episode_dir>/voice_raw.mp3 and words_raw.json ([[word, start, end], ...]) in the same format
as the ElevenLabs path, so episode.py works unchanged. Sentences are synthesised one by one; word times
inside a sentence are spread by syllable-ish weight (good enough for 2-4 word captions)."""
import json, os, re, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FF, ROOT

VOICES = {"cz": "cs_CZ-jirka-medium.onnx", "en": "en_US-ryan-medium.onnx"}
SPEED = {"cz": 0.74, "en": 0.92}  # piper length_scale (<1 = faster, natural pitch)
PAUSE = {".": 0.42, "?": 0.45, "!": 0.42, "…": 0.5, ",": 0.18, ":": 0.25}

def weight(w):
    core = re.sub(r"[^\w]", "", w, flags=re.UNICODE)
    return max(1.0, len(re.findall(r"[aeiouyáéěíóúůýAEIOUYÁÉĚÍÓÚŮÝ]+", core)) + 0.15 * len(core))

def main():
    lang, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        from piper import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(os.path.join(ROOT, "assets", "voices", VOICES[lang]))
    sr = voice.config.sample_rate
    text = re.sub(r"\s+", " ", open(script, encoding="utf8").read()).strip()
    # split into phrases at , . ? ! … : keeping the punctuation
    phrases = [p.strip() for p in re.findall(r"[^,.?!…:]+[,.?!…:]*", text) if p.strip()]
    audio, words, t = [], [], 0.05
    audio.append(np.zeros(int(0.05 * sr), np.int16))
    for ph in phrases:
        chunks = list(voice.synthesize(ph, syn_config=SynthesisConfig(length_scale=SPEED[lang])))
        pcm = np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in chunks]) if chunks else np.zeros(1, np.int16)
        # trim leading/trailing silence so word spreading is tighter
        nz = np.where(np.abs(pcm) > 400)[0]
        if len(nz): pcm = pcm[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.04 * sr)]
        d = len(pcm) / sr
        toks = ph.split()
        ws = [weight(w) for w in toks]; tot = sum(ws); acc = 0.0
        for w, wt in zip(toks, ws):
            s = t + d * acc / tot; acc += wt; e = t + d * acc / tot
            words.append([w, round(s, 3), round(e - 0.02, 3)])
        audio.append(pcm); t += d
        gap = PAUSE.get(ph[-1], 0.12)
        audio.append(np.zeros(int(gap * sr), np.int16)); t += gap
    pcm = np.concatenate(audio)
    tmp = os.path.join(out, "voice_fallback.wav")
    with wave.open(tmp, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(pcm.tobytes())
    # light warmth + presence so it sits closer to the ElevenLabs narrators
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=3:attack=5:release=80",
                    "-ar", "44100", "-b:a", "192k", os.path.join(out, "voice_raw.mp3")], check=True)
    os.remove(tmp)
    json.dump(words, open(os.path.join(out, "words_raw.json"), "w", encoding="utf8"), ensure_ascii=False)
    print(f"fallback voice {lang}: {t:.1f}s, {len(words)} words -> {out}")

if __name__ == "__main__":
    main()
