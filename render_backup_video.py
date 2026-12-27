#!/usr/bin/env python3
"""
Deterministic 3D Video Renderer for WEG SIW200H M050 W00 — Modo Backup.
Applies Remotion-style deterministic frame-by-frame capture:
  1. Generates pt-BR voice narration WAV per segment via espeak-ng
  2. Normalizes audio to 24 kHz mono PCM, adds silence padding & synthesized SFX
  3. Drives Playwright Chromium (?cinema=1) via window.__setVideoFrame(stepIdx, stepTime, opts)
  4. Pipes 1280x720 JPEG frames directly into ffmpeg H.264/AAC MP4 (+faststart)
"""
import math
import os
import shutil
import socket
import struct
import subprocess
import threading
import wave
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bbb6279d-622a-48e6-bcbb-99de1ba91707")
PROJ_DIR = Path("/home/antigravity/siw200h_m050_3d")
WORK_DIR = ART_DIR / "scratch" / "video_build"
OUT_MP4_PROJ = PROJ_DIR / "WEG_SIW200H_M050_Guia_Backup_3D.mp4"
OUT_MP4_ART = ART_DIR / "WEG_SIW200H_M050_Guia_Backup_3D.mp4"

FPS = 15
SR = 24000
WIDTH = 1280
HEIGHT = 720

HOST_THEME_CSS = """
html {
  background: #0f172a;
  color-scheme: dark;
  --background: #0f172a;
  --foreground: #f8fafc;
  --card: #1e293b;
  --card-border: #334155;
  --border: #334155;
  --primary: #00579d;
  --primary-foreground: #ffffff;
  --secondary: #334155;
  --muted-foreground: #94a3b8;
  --success: #22c55e;
}
"""

SEGMENTS = [
    {
        "preview": True,
        "step_idx": 0,
        "min_dur": 5.0,
        "narration": "Guia animado 3D de instalação do inversor WEG SIW200H M050 em modo Backup com uma bateria de alta tensão, saída EPS 220 volts, sem transformador e sem smart meter."
    },
    {
        "preview": False,
        "step_idx": 0,
        "min_dur": 6.0,
        "narration": "Passo 1: escolha uma parede sólida, nivelada em até cinco graus, com folga de trezentos milímetros nos lados. Fixe o suporte com broca de oito milímetros e cinco parafusos M6 a nove Newton-metros."
    },
    {
        "preview": False,
        "step_idx": 1,
        "min_dur": 5.5,
        "narration": "Passo 2: pendure o inversor SIW200H M050 de vinte e dois quilos nas ranhuras superiores do suporte e aperte a trava lateral M5 com dois Newton-metros."
    },
    {
        "preview": False,
        "step_idx": 2,
        "min_dur": 5.5,
        "narration": "Passo 3: aterre o terminal externo do inversor e o terminal de terra da bateria HV usando cabo verde e amarelo e parafusos M5 a dois Newton-metros."
    },
    {
        "preview": False,
        "step_idx": 3,
        "min_dur": 6.0,
        "narration": "Passo 4: obrigatório para uma única bateria. Com a manopla CC em OFF, encaixe os dois terminadores H2 nas portas LINK IN e LINK OUT."
    },
    {
        "preview": False,
        "step_idx": 4,
        "min_dur": 6.5,
        "narration": "Passo 5: ligue os cabos CC da bateria de oito AWG nos conectores azuis DC mais e DC menos, e o cabo BMS da porta K para PCS COM."
    },
    {
        "preview": False,
        "step_idx": 5,
        "min_dur": 6.0,
        "narration": "Passo 6: com o interruptor CC desligado, conecte PV1 e PV2 com cabo solar doze AWG, tensão abaixo de seiscentos volts e sem aterrar os polos."
    },
    {
        "preview": False,
        "step_idx": 6,
        "min_dur": 7.5,
        "narration": "Passo 7: quadro CA limpo com apenas EPS 220 volts e rede sessenta e três amperes, sem trafo e sem smart meter. Cabo seis milímetros no EPS e oito a dez na rede."
    },
    {
        "preview": False,
        "step_idx": 7,
        "min_dur": 6.5,
        "sfx": "chime",
        "narration": "Passo 8: gire a manopla CC da bateria para ON, segure Power por três segundos até os LEDs verdes acenderem e ligue o interruptor CC do inversor."
    },
    {
        "preview": False,
        "step_idx": 8,
        "min_dur": 9.0,
        "narration": "Passo 9: segure OK por três segundos. Selecione Português, norma NBR-220 BR2022, senha zero zero zero zero e modo Backup. Em Fora da Rede, ajuste Modo UPS, duzentos e vinte volts, sessenta hertz e INICIAR."
    },
    {
        "preview": False,
        "step_idx": 9,
        "min_dur": 8.0,
        "sfx": "relay",
        "narration": "Passo 10: desligue o disjuntor da rede de sessenta e três amperes. Em menos de vinte milissegundos, a bateria assume automaticamente mantendo as cargas EPS 220 volts ligadas."
    },
]


def synth_tone_samples(freq0: float, freq1: float, dur: float, amp: float, wave_type: str = "sine"):
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        u = i / max(1, n - 1)
        freq = freq0 * ((freq1 / freq0) ** u) if freq0 > 0 and freq1 > 0 else freq0
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-4.5 * u)
        if wave_type == "square":
            v = 1.0 if math.sin(phase) >= 0 else -1.0
        else:
            v = math.sin(phase)
        out.append(v * env * amp)
    return out


def mix_at(buf: list, offset_sec: float, samples: list):
    start = int(offset_sec * SR)
    for i, s in enumerate(samples):
        idx = start + i
        if 0 <= idx < len(buf):
            buf[idx] = max(-0.98, min(0.98, buf[idx] + s))


def build_audio():
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    full_samples = []
    timeline = []
    cur_t = 0.0

    for idx, seg in enumerate(SEGMENTS):
        raw_wav = WORK_DIR / f"seg_{idx:02d}_raw.wav"
        pcm_wav = WORK_DIR / f"seg_{idx:02d}.wav"
        subprocess.run(
            ["espeak-ng", "-v", "pt-br", "-s", "152", "-p", "46", "-w", str(raw_wav), seg["narration"]],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(raw_wav), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(pcm_wav)],
            check=True,
        )
        with wave.open(str(pcm_wav), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
            vals = [s / 32768.0 for (s,) in struct.iter_unpack("<h", frames)]

        # Append 0.5s breathing silence and honor min_dur
        pad_samples = int(0.5 * SR)
        vals.extend([0.0] * pad_samples)
        min_samples = int(seg["min_dur"] * SR)
        if len(vals) < min_samples:
            vals.extend([0.0] * (min_samples - len(vals)))

        dur = len(vals) / SR

        # Subtle SFX aligned with deterministic animation moments
        if seg.get("sfx") == "chime":
            mix_at(vals, dur * (1.8 / 5.2), synth_tone_samples(523.0, 523.0, 0.18, 0.14, "sine"))
            mix_at(vals, dur * (1.8 / 5.2) + 0.13, synth_tone_samples(659.0, 659.0, 0.25, 0.14, "sine"))
        elif seg.get("sfx") == "relay":
            relay_t = dur * (4.4 / 9.0)
            mix_at(vals, relay_t, synth_tone_samples(900.0, 180.0, 0.055, 0.28, "square"))
            mix_at(vals, relay_t + 0.06, synth_tone_samples(700.0, 140.0, 0.045, 0.22, "square"))

        full_samples.extend(vals)
        timeline.append({
            "idx": idx,
            "preview": seg["preview"],
            "step_idx": seg["step_idx"],
            "start": cur_t,
            "dur": dur,
        })
        cur_t += dur
        print(f"  [AUDIO] seg_{idx:02d} (preview={seg['preview']}, step={seg['step_idx']+1}): {dur:.2f}s")

    full_wav = WORK_DIR / "video_audio_full.wav"
    pcm_bytes = struct.pack("<" + "h" * len(full_samples), *(int(max(-1.0, min(1.0, v)) * 32767) for v in full_samples))
    with wave.open(str(full_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm_bytes)

    print(f"  [AUDIO] Full narration track: {cur_t:.2f}s ({len(full_samples)} samples)")
    return full_wav, timeline, cur_t


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_static_server(directory: Path):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    handler = partial(QuietHandler, directory=str(directory))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def find_segment(t: float, timeline: list):
    for seg in timeline:
        if seg["start"] <= t < seg["start"] + seg["dur"]:
            return seg, t - seg["start"]
    last = timeline[-1]
    return last, min(last["dur"], max(0.0, t - last["start"]))


def main():
    print("=== Building pt-BR Narration & SFX Audio ===")
    full_wav, timeline, total_dur = build_audio()
    total_frames = int(math.ceil(total_dur * FPS))
    print(f"\n=== Rendering {total_frames} frames ({WIDTH}x{HEIGHT} @ {FPS} fps, {total_dur:.2f}s) ===")

    server, port = start_static_server(ART_DIR)
    url = f"http://127.0.0.1:{port}/weg_siw200h_m050_backup_animado_3d.html?cinema=1"

    ff_cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-i", str(full_wav),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "21",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        str(OUT_MP4_PROJ),
    ]
    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)

    try:
        with sync_playwright() as p:
            args = [
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
            ]
            chrome_path = "/usr/bin/google-chrome"
            browser = p.chromium.launch(headless=True, executable_path=chrome_path if os.path.exists(chrome_path) else None, args=args)
            ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
            page = ctx.new_page()
            page.goto(url, wait_until="load", timeout=30000)
            page.add_style_tag(content=HOST_THEME_CSS)
            page.evaluate("() => window.dispatchEvent(new Event('themechange'))")
            page.wait_for_timeout(800)

            for f in range(total_frames):
                t = f / FPS
                seg, local_t = find_segment(t, timeline)
                u = max(0.0, min(1.0, local_t / max(0.01, seg["dur"])))

                if seg["preview"]:
                    sim_t = local_t
                    yaw_off = -0.18 + 0.36 * u
                    opts = {
                        "cinema": True,
                        "preview": True,
                        "showHud": True,
                        "showCaption": True,
                        "showCallout": False,
                        "progress": t / total_dur,
                        "yawOffset": yaw_off,
                        "distOffset": 240,
                        "globalTimeSec": t,
                    }
                    si = 0
                else:
                    si = seg["step_idx"]
                    if si == 8:  # Step 9: cycle all 5 LCD screens smoothly (0..11.2s)
                        sim_t = u * 11.2
                    elif si == 9:  # Step 10: Normal (<4.4s) then Outage/Backup (>=4.4s)
                        sim_t = u * 9.0
                    else:
                        sim_t = u * 5.2
                    yaw_off = 0.045 * math.sin(2.0 * math.pi * u * 0.5)
                    opts = {
                        "cinema": True,
                        "preview": False,
                        "showHud": True,
                        "showCaption": True,
                        "showCallout": True,
                        "progress": t / total_dur,
                        "yawOffset": yaw_off,
                        "globalTimeSec": t,
                    }

                page.evaluate("([si, st, o]) => window.__setVideoFrame(si, st, o)", [si, sim_t, opts])
                if seg["preview"]:
                    page.evaluate("""() => {
                      document.getElementById('step-badge').textContent = 'INTRODUÇÃO';
                      document.getElementById('caption-text').textContent =
                        'Guia animado 3D de instalação do inversor WEG SIW200H M050 W00 em Modo Backup: 1 bateria HV, saída EPS 220 V, sem transformador e sem smart meter/TC.';
                    }""")
                jpg = page.screenshot(type="jpeg", quality=90)
                ff_proc.stdin.write(jpg)

                if f == 0 or (f + 1) % 150 == 0 or f == total_frames - 1:
                    print(f"  [FRAME] {f+1}/{total_frames} ({(f+1)/total_frames*100:.1f}%) — t={t:.1f}s seg={seg['idx']}")

            ctx.close()
            browser.close()
    finally:
        if ff_proc.stdin:
            ff_proc.stdin.close()
        ret = ff_proc.wait()
        server.shutdown()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret}")

    shutil.copy2(OUT_MP4_PROJ, OUT_MP4_ART)
    print(f"\nMP4 READY: {OUT_MP4_PROJ} ({OUT_MP4_PROJ.stat().st_size / 1024 / 1024:.2f} MB)")
    print(f"COPY READY: {OUT_MP4_ART}")


if __name__ == "__main__":
    main()
