"""
Build SentinelRT YouTube demo MP4 from real screenshots + title cards + TTS narration.
Requires: ffmpeg on PATH, Pillow, Windows SAPI (optional — falls back to silent).
"""
from __future__ import annotations

import os
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
OUT_DIR = ROOT / "docs" / "demo"
WORK = OUT_DIR / "_work"
FFMPEG = os.environ.get(
    "FFMPEG",
    str(Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"),
)
FONT = r"C:\Windows\Fonts\segoeui.ttf"
W, H, FPS = 1920, 1080, 30

# (label, image_or_None for title card, seconds, burn-in caption)
SEGMENTS: list[tuple[str, Path | None, float, str, str]] = [
    (
        "01_title",
        None,
        15,
        "SentinelRT — Real-Time Fault Recovery on QNX",
        "Industrial cells need a stop that holds when dashboards or AI fail.",
    ),
    (
        "02_arch",
        None,
        18,
        "Architecture honesty",
        "HOST_SIM for the live dashboard. Native QNX proven on QEMU QSTI — not physical WCET.",
    ),
    (
        "03_running",
        SHOTS / "video-01-running.png",
        20,
        "Live mission control",
        "WS LIVE · QNX bridge up · CELL-A1 RUNNING with live telemetry.",
    ),
    (
        "04_safe_stop",
        SHOTS / "video-02-safe-stop.png",
        22,
        "Inject overtemp → SAFE-STOP",
        "95°C · SAFE_STOP LATCHED. The latch is authoritative — AI only advises.",
    ),
    (
        "05_denied",
        SHOTS / "video-03-unauthorized-reset.png",
        15,
        "Unauthorized reset denied",
        "Supervisor approval required. Timeline shows reset_denied.",
    ),
    (
        "06_recovered",
        SHOTS / "video-04-recovered-running.png",
        15,
        "Supervisor reset → recovered",
        "Clear faults + authorized reset. Telemetry returns toward normal.",
    ),
    (
        "07_evidence",
        None,
        22,
        "Verified evidence",
        "Host pytest 31/31. Native: MsgSend handshake, fault matrix, latency CSV on QNX 8.0 QEMU.",
    ),
    (
        "08_outro",
        None,
        20,
        "Try it · Disclaimer",
        "github.com/LightLLM/SentinelRT · sentinelrt.vercel.app · Demo only — not certified safety.",
    ),
]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd[:6]), "...")
    subprocess.check_call(cmd)


def make_title_png(path: Path, title: str, subtitle: str) -> None:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (W, H), (8, 14, 18))
    draw = ImageDraw.Draw(img)
    # subtle grid
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(18, 32, 40), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(18, 32, 40), width=1)
    draw.rectangle([0, 0, W, 8], fill=(0, 200, 180))
    try:
        font_t = ImageFont.truetype(FONT, 64)
        font_s = ImageFont.truetype(FONT, 36)
        font_k = ImageFont.truetype(FONT, 28)
    except OSError:
        font_t = font_s = font_k = ImageFont.load_default()
    draw.text((96, 280), "QNX EVERYWHERE HACKATHON", fill=(0, 200, 180), font=font_k)
    # wrap title
    draw.text((96, 360), title, fill=(230, 240, 245), font=font_t)
    # wrap subtitle
    words = subtitle.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) > 70:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    y = 520
    for line in lines[:5]:
        draw.text((96, y), line, fill=(160, 180, 190), font=font_s)
        y += 48
    draw.text((96, 980), "SentinelRT v1.1 · Demonstration only", fill=(100, 120, 130), font=font_k)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def fit_screenshot(src: Path, dest: Path, caption: str = "") -> None:
    from PIL import Image, ImageDraw, ImageFont

    im = Image.open(src).convert("RGB")
    # letterbox to 16:9
    scale = min(W / im.width, (H - 120) / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (W, H), (8, 14, 18))
    canvas.paste(im, ((W - nw) // 2, max(0, (H - 120 - nh) // 2)))
    if caption:
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, H - 120, W, H], fill=(0, 0, 0))
        try:
            font = ImageFont.truetype(FONT, 32)
        except OSError:
            font = ImageFont.load_default()
        draw.text((48, H - 78), caption, fill=(240, 245, 250), font=font)
    canvas.save(dest)


def speak_wav(text: str, wav_path: Path) -> bool:
    try:
        import clr  # type: ignore

        _ = clr
    except Exception:
        pass
    try:
        import System.Speech.Synthesis as speech  # type: ignore

        synth = speech.SpeechSynthesizer()
        synth.SetOutputToWaveFile(str(wav_path))
        synth.Speak(text)
        synth.Dispose()
        return wav_path.exists()
    except Exception:
        pass
    # PowerShell SAPI fallback
    ps = f"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.Rate = 0
$s.SetOutputToWaveFile('{wav_path.as_posix()}')
$s.Speak(@'
{text}
'@)
$s.Dispose()
"""
    try:
        subprocess.check_call(
            ["powershell", "-NoProfile", "-Command", ps],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return wav_path.exists() and wav_path.stat().st_size > 1000
    except Exception as exc:
        print("TTS unavailable:", exc)
        return False


def silent_wav(path: Path, seconds: float) -> None:
    n = int(44100 * seconds)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(b"\x00\x00" * n)


def png_to_mp4(png: Path, seconds: float, mp4: Path) -> None:
    run(
        [
            FFMPEG,
            "-y",
            "-loop",
            "1",
            "-t",
            f"{seconds:.2f}",
            "-i",
            str(png),
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-an",
            str(mp4),
        ]
    )


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not Path(FFMPEG).exists():
        print("ffmpeg not found:", FFMPEG)
        return 1

    # Install pillow if needed
    try:
        import PIL  # noqa: F401
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow", "-q"])

    narration_parts: list[str] = []
    concat_list = WORK / "concat.txt"
    segment_files: list[Path] = []

    for name, shot, seconds, title, caption in SEGMENTS:
        png = WORK / f"{name}.png"
        mp4 = WORK / f"{name}.mp4"
        if shot and shot.exists():
            fit_screenshot(shot, png, caption)
        else:
            make_title_png(png, title, caption)
        png_to_mp4(png, seconds, mp4)
        segment_files.append(mp4)
        narration_parts.append(f"{title}. {caption}")

    full_script = " ".join(narration_parts)
    (OUT_DIR / "VOICEOVER_SCRIPT.txt").write_text(full_script, encoding="utf-8")

    narr_wav = WORK / "narration.wav"
    if not speak_wav(full_script, narr_wav):
        total = sum(s[2] for s in SEGMENTS)
        silent_wav(narr_wav, total)

    with concat_list.open("w", encoding="utf-8") as f:
        for p in segment_files:
            f.write(f"file '{p.as_posix()}'\n")

    silent_video = WORK / "video_silent.mp4"
    run(
        [
            FFMPEG,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(silent_video),
        ]
    )

    out_mp4 = OUT_DIR / "SentinelRT_Demo_YouTube.mp4"
    # Mux / pad audio to video length
    run(
        [
            FFMPEG,
            "-y",
            "-i",
            str(silent_video),
            "-i",
            str(narr_wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_mp4),
        ]
    )

    print("Wrote", out_mp4, "size", out_mp4.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
