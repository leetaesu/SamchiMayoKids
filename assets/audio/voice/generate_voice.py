#!/usr/bin/env python3
"""동물마을 배움터 음성 안내 MP3 생성 스크립트.

clips.json의 문구(단어·조각·고정 문장)를 ko-KR-SunHiNeural 음성으로
속도 +15%, 음높이 +15Hz로 생성하고, 카테고리별 MP3 팩(greet.mp3 등)으로
합친 뒤 voice-manifest.json(문구 -> 팩/시작/길이)을 만듭니다.
같은 문구는 한 번만 생성해 재사용합니다.

준비:  pip install edge-tts   (ffmpeg도 필요해요)
실행:  python generate_voice.py

주의: edge-tts는 Microsoft Edge의 온라인 음성 서비스를 쓰는 비공식
도구예요. 생성한 음성을 공개 배포하거나 상업적으로 쓰려면 이용 조건을
먼저 확인하세요. 자세한 내용은 README.md를 봐 주세요.
"""
import asyncio
import hashlib
import io
import json
import os
import ssl
import subprocess
import sys
import wave

VOICE = "ko-KR-SunHiNeural"
RATE = "+15%"
PITCH = "+15Hz"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("VOICE_CACHE", "/tmp/samchi-voice-cache")
CONCURRENCY = 16
SAMPLE_RATE = 24000


def cache_path(text):
    return os.path.join(CACHE, hashlib.sha1(text.encode("utf-8")).hexdigest() + ".mp3")


async def generate_all(texts):
    import edge_tts
    import edge_tts.communicate as ec

    # 프록시 환경(SSL_CERT_FILE로 CA가 지정된 경우)에서도 연결되게 해요.
    ca = os.environ.get("SSL_CERT_FILE")
    if ca and os.path.exists(ca):
        try:
            ec.SSL_CTX = ssl.create_default_context(cafile=ca)
        except Exception:
            pass
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    os.makedirs(CACHE, exist_ok=True)
    todo = [t for t in texts if not (os.path.exists(cache_path(t)) and os.path.getsize(cache_path(t)) > 1000)]
    print(f"전체 {len(texts)}개 중 {len(todo)}개 새로 생성해요.")
    sem = asyncio.Semaphore(CONCURRENCY)
    done = [0]

    async def one(text):
        async with sem:
            for attempt in range(4):
                try:
                    comm = edge_tts.Communicate(
                        text, VOICE, rate=RATE, pitch=PITCH, proxy=proxy)
                    await comm.save(cache_path(text))
                    if os.path.getsize(cache_path(text)) > 1000:
                        break
                    raise RuntimeError("빈 파일")
                except Exception as e:
                    if attempt == 3:
                        raise RuntimeError(f"생성 실패: {text!r} ({e})")
                    await asyncio.sleep(2 * (attempt + 1))
            done[0] += 1
            if done[0] % 100 == 0:
                print(f"  {done[0]}/{len(todo)}")

    await asyncio.gather(*[one(t) for t in todo])


def trimmed_pcm(text):
    """MP3를 디코딩해 앞뒤 무음을 잘라낸 16비트 PCM 바이트를 돌려줘요."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", cache_path(text),
         "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "wav", "-"],
        capture_output=True, check=True).stdout
    with wave.open(io.BytesIO(raw)) as w:
        frames = w.readframes(w.getnframes())
    import array
    samples = array.array("h")
    samples.frombytes(frames[: len(frames) // 2 * 2])
    threshold = 700
    first = next((i for i, v in enumerate(samples) if abs(v) > threshold), 0)
    last = next((i for i in range(len(samples) - 1, -1, -1)
                 if abs(samples[i]) > threshold), len(samples) - 1)
    pad = int(SAMPLE_RATE * 0.06)
    first = max(0, first - pad)
    last = min(len(samples), last + pad)
    return samples[first:last].tobytes()


def main():
    clips = json.load(open(os.path.join(HERE, "clips.json"), encoding="utf-8"))
    texts = sorted({c["text"] for c in clips})
    asyncio.run(generate_all(texts))

    # 같은 문구는 같은 오디오를 재사용해요.
    pcm_by_text = {t: trimmed_pcm(t) for t in texts}
    packs = []
    for c in clips:
        if c["pack"] not in packs:
            packs.append(c["pack"])

    manifest = {}
    gap = b"\x00\x00" * int(SAMPLE_RATE * 0.16)
    head = b"\x00\x00" * int(SAMPLE_RATE * 0.2)
    for pack in packs:
        pack_clips = [c for c in clips if c["pack"] == pack]
        # 팩 안에서 같은 문구는 한 번만 넣어요.
        seen = {}
        audio = bytearray(head)
        cursor_ms = 200
        for c in pack_clips:
            if c["text"] in seen:
                start_ms, dur_ms = seen[c["text"]]
            else:
                pcm = pcm_by_text[c["text"]]
                dur_ms = round(len(pcm) / 2 / SAMPLE_RATE * 1000)
                start_ms = cursor_ms
                seen[c["text"]] = (start_ms, dur_ms)
                audio += pcm + gap
                cursor_ms += dur_ms + 160
            manifest[c["key"]] = [packs.index(pack), start_ms, dur_ms]
        wav_path = os.path.join(CACHE, pack + ".wav")
        with wave.open(wav_path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes(bytes(audio))
        out = os.path.join(HERE, pack + ".mp3")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", wav_path,
             "-codec:a", "libmp3lame", "-b:a", "32k",
             "-ar", str(SAMPLE_RATE), "-ac", "1", out],
            check=True)
        print(pack + ".mp3", round(os.path.getsize(out) / 1024), "KB",
              round(cursor_ms / 1000, 1), "초")

    # 긴 문구부터 맞추도록 길이순으로 정렬해 저장해요.
    ordered = sorted(manifest.items(), key=lambda kv: -len(kv[0]))
    with open(os.path.join(HERE, "voice-manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"voice": VOICE, "rate": RATE, "pitch": PITCH,
                   "packs": packs, "clips": ordered}, f, ensure_ascii=False)
    print("voice-manifest.json", len(ordered), "개 문구")


if __name__ == "__main__":
    sys.exit(main())
