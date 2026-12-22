#!/usr/bin/env python3
"""One Prompt Anime Studio — prompt-to-video pipeline.

One command turns a single prompt into a finished vertical anime-style reel:

    python studio.py create "A night guard finds wet footprints in a lift
    that stops on a floor that does not exist" --outdir out

Pipeline: prompt -> scenes.json (LLM API if a key is set, else a built-in
story template) -> scene clips (local procedural anime renderer, Google
Veo API, or guided Google Flow) -> narration TTS (Gemini / OpenAI / local
flite) -> captions (.srt, burned in) -> FFmpeg assembly -> final.mp4.

Only the Python standard library is required, plus FFmpeg. The local
renderer additionally uses Pillow if available (pip install pillow).
API keys are read from the environment only; nothing is stored in the repo:
  GEMINI_API_KEY (or GOOGLE_API_KEY)  Gemini text + TTS + Veo video
  OPENAI_API_KEY                      OpenAI text + TTS (alternative)
"""
import argparse
import base64
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

REQUIRED = ("scene", "beat", "duration_s", "characters", "setting", "action",
            "camera", "image_prompt", "motion_prompt", "narration", "sfx_cue")
BEATS = {"hook", "escalation", "twist", "climax", "cta"}
W, H, FPS = 720, 1280, 24
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"


def die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    raise SystemExit(code)


def run(cmd, **kw):
    proc = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if proc.returncode != 0:
        die("command failed: {}\n{}".format(" ".join(map(str, cmd[:4])),
                                            (proc.stderr or proc.stdout)[-1500:]))
    return proc


def http_json(url, payload, headers, timeout=120):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        die("API HTTP {} from {}: {}".format(
            exc.code, url.split("?")[0], exc.read().decode(errors="replace")[:600]))


def gemini_key():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")


# ---------------------------------------------------------------- scenes
def validate(scenes):
    errors, total, climax_starts = [], 0.0, []
    if not isinstance(scenes, list) or not scenes:
        return ["top-level JSON value must be a non-empty array of scenes"], 0.0
    for i, s in enumerate(scenes, 1):
        p = "scene {}: ".format(i)
        if not isinstance(s, dict):
            errors.append(p + "must be a JSON object"); continue
        missing = [k for k in REQUIRED if k not in s]
        if missing:
            errors.append(p + "missing fields: " + ", ".join(missing)); continue
        if s["scene"] != i:
            errors.append(p + "scene must be numbered {} in sequence".format(i))
        if s["beat"] not in BEATS:
            errors.append(p + "beat must be one of " + ", ".join(sorted(BEATS)))
        d = s["duration_s"]
        if isinstance(d, bool) or not isinstance(d, (int, float)) or d <= 0 or d > 8:
            errors.append(p + "duration_s must be a number in (0, 8]"); d = 0
        if s["beat"] == "hook" and d > 3:
            errors.append(p + "hook duration must be 3 seconds or less")
        if s["beat"] == "climax":
            climax_starts.append(total)
        total += d
        if not isinstance(s["characters"], list) or not s["characters"]:
            errors.append(p + "characters must be a non-empty array")
        for k in ("setting", "action", "camera", "image_prompt",
                  "motion_prompt", "narration", "sfx_cue"):
            if not isinstance(s[k], str) or (k != "narration" and not s[k].strip()):
                errors.append(p + k + " must be a non-empty string")
    if len(climax_starts) != 1:
        errors.append("story must contain exactly one climax beat")
    elif total > 0 and not 0.70 <= climax_starts[0] / total <= 0.85:
        errors.append("climax must start at 70-85% of total duration (currently {:.1%})"
                      .format(climax_starts[0] / total))
    return errors, total


def load_scenes(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        die("cannot read valid JSON from {}: {}".format(path, exc), 2)


def checked(scenes):
    errors, total = validate(scenes)
    if errors:
        for e in errors:
            print("ERROR: " + e, file=sys.stderr)
        raise SystemExit(1)
    print("Valid: {} scenes, {:.1f}s total.".format(len(scenes), total))
    return scenes


# ------------------------------------------------------- prompt -> scenes
GENRES = {
    "horror": ("lift floor ghost haunted dark night whisper shadow mirror "
               "footprint register voice dead curse abandoned doll stair"),
    "action": ("fight duel sword warrior battle chase explosion rival blade "
               "war arena punch kick dragon samurai ninja"),
    "romance": ("love letter cafe rain meeting heart wedding promise"),
}


def detect_genre(prompt):
    words = set(re.findall(r"[a-z]+", prompt.lower()))
    best, score = "horror", 0
    for genre, keys in GENRES.items():
        s = len(words & set(keys.split()))
        if s > score:
            best, score = genre, s
    return best


STYLE = ("Cinematic anime, vertical 9:16, dramatic lighting, original "
         "characters only, no text, no logos, no existing IP. ")
HERO = {"horror": "Arjun, a tired young night guard in a navy uniform with a red scarf",
        "action": "Ren, a lean young swordsman with silver-streaked black hair and a torn teal coat",
        "romance": "Meera, a young illustrator with a long braid and a mustard coat"}


def template_scenes(prompt, genre=None):
    """Deterministic story template: works with no API key at all."""
    genre = genre or detect_genre(prompt)
    hero = HERO[genre]
    name = hero.split(",")[0]
    premise = prompt.strip().rstrip(".")
    plans = {
        "horror": [
            ("hook", 3, "Dark interior, one cold light source",
             "Something impossible is already waiting in frame one.",
             "It should not exist."),
            ("escalation", 5, "Same place, deeper shadow",
             "{} follows the first clue and it moves when unobserved.".format(name),
             "Then it moved."),
            ("escalation", 5, "Narrow corridor of the location",
             "A second clue proves this happened before, to someone else.",
             "Someone else saw it first."),
            ("twist", 5, "Close on the evidence",
             "The evidence names {} personally.".format(name),
             "And it knew my name."),
            ("climax", 5, "The forbidden place, fully revealed",
             "The presence confronts {}; the light dies.".format(name),
             "It was standing behind me."),
            ("cta", 2, "Black frame, one distant light",
             "A final detail changes meaning; cut to black.",
             "Would you go back?"),
        ],
        "action": [
            ("hook", 3, "Rain-slick arena at dusk",
             "The rival's blade stops a breath from {}'s throat.".format(name),
             "One breath. That is all he got."),
            ("escalation", 5, "Broken rooftop, city below",
             "{} is driven back across cracking tiles.".format(name),
             "Every step back cost him ground."),
            ("escalation", 5, "Stairwell of falling sparks",
             "The rival reveals the technique {} thought was lost.".format(name),
             "That technique died ten years ago."),
            ("twist", 5, "Close on two identical scars",
             "They were trained by the same master.".format(name),
             "Same master. Same scar."),
            ("climax", 5, "Lightning splits the arena",
             "One final exchange decides everything in a single frame.",
             "One strike. No second chance."),
            ("cta", 2, "Embers over a silent arena",
             "The loser smiles; cut before the answer.",
             "Who really won?"),
        ],
        "romance": [
            ("hook", 3, "Rainy cafe window, evening",
             "A stranger is sketching {} from across the street.".format(name),
             "He was drawing me."),
            ("escalation", 5, "Old bookshop aisle",
             "They reach for the same last copy.".format(name),
             "One book. Two hands."),
            ("escalation", 5, "Station platform, departing train",
             "A letter changes hands a second too late.",
             "The train took the answer."),
            ("twist", 5, "Close on the letter's date",
             "The letter was written a year before they met.",
             "Dated before we ever met."),
            ("climax", 5, "Rooftop in clearing rain",
             "{} runs the last flight of stairs as the sun breaks.".format(name),
             "Some doors only open once."),
            ("cta", 2, "Two cups, one empty chair",
             "A second cup is poured; cut to black.",
             "Would you wait?"),
        ],
    }
    scenes = []
    for i, (beat, dur, setting, action, narration) in enumerate(plans[genre], 1):
        scenes.append({
            "scene": i, "beat": beat, "duration_s": dur,
            "characters": [name], "setting": setting, "action": action,
            "camera": "Vertical composition, slow push-in, face in upper third.",
            "image_prompt": STYLE + "Premise: {}. {} in {}. {}".format(
                premise, hero, setting.lower(), action),
            "motion_prompt": STYLE + "Motivated anime motion: {} Keep {} "
                "identical in every scene.".format(action, hero),
            "narration": narration,
            "sfx_cue": {"hook": "Silence, then one sharp sound.",
                        "climax": "Impact, then ringing quiet.",
                        "cta": "Single soft note, cut."}.get(
                            beat, "Low ambient tension."),
        })
    return scenes


LLM_INSTRUCTION = """Turn this premise into a vertical anime short. Return ONLY a
JSON array of exactly 6 scene objects, no markdown. Fields per scene: scene
(1-6), beat (hook, escalation, escalation, twist, climax, cta in that order),
duration_s (3,5,5,5,5,2), characters (array of original names), setting,
action, camera, image_prompt, motion_prompt, narration (one short spoken
line), sfx_cue. One consistent original protagonist described identically in
every image_prompt. Cinematic anime, vertical 9:16, no text/logos/existing IP.
Premise: """


def llm_scenes(prompt, provider):
    if provider == "gemini":
        key = gemini_key()
        if not key:
            die("GEMINI_API_KEY is not set (needed for --llm gemini). "
                "Use --llm template for the no-key path.")
        model = os.environ.get("GEMINI_TEXT_MODEL", "gemini-2.5-flash")
        data = http_json("{}/models/{}:generateContent".format(GEMINI_BASE, model),
                         {"contents": [{"parts": [{"text": LLM_INSTRUCTION + prompt}]}],
                          "generationConfig": {"responseMimeType": "application/json"}},
                         {"x-goog-api-key": key})
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    else:
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            die("OPENAI_API_KEY is not set (needed for --llm openai). "
                "Use --llm template for the no-key path.")
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        data = http_json("https://api.openai.com/v1/chat/completions",
                         {"model": model, "messages": [
                             {"role": "user", "content": LLM_INSTRUCTION + prompt}]},
                         {"Authorization": "Bearer " + key})
        text = data["choices"][0]["message"]["content"]
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        die("LLM did not return valid scene JSON: {}".format(exc))


def prompt_to_scenes(prompt, llm="auto", genre=None):
    if llm == "auto":
        llm = "gemini" if gemini_key() else (
            "openai" if os.environ.get("OPENAI_API_KEY") else "template")
    print("Scene writer: {}".format(llm))
    scenes = template_scenes(prompt, genre) if llm == "template" \
        else llm_scenes(prompt, llm)
    return checked(scenes)


# ------------------------------------------------------------ clip makers
PALETTES = {  # top, horizon, accent, silhouette
    "hook": ((8, 10, 34), (38, 30, 74), (255, 196, 86), (5, 6, 16)),
    "escalation": ((10, 16, 44), (52, 36, 84), (120, 220, 255), (6, 8, 20)),
    "twist": ((26, 8, 30), (88, 26, 60), (255, 92, 120), (10, 4, 14)),
    "climax": ((34, 6, 12), (120, 30, 34), (255, 210, 90), (12, 3, 8)),
    "cta": ((4, 6, 18), (22, 26, 52), (190, 220, 255), (3, 4, 10)),
}


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def render_local_clip(scene, out_path, seed_text):
    """Procedural anime-style scene: layered silhouettes, weather, a hero
    figure and a glowing story object, with camera drift. No API key, no
    watermark. It is stylised 2D, not AI-generated footage."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        die("local renderer needs Pillow: pip install pillow "
            "(or use --backend veo / flow)")
    seed = int(hashlib.sha256((seed_text + str(scene["scene"])).encode())
               .hexdigest()[:8], 16)
    rng = random.Random(seed)
    top, horizon, accent, sil = PALETTES[scene["beat"]]
    buildings = [(rng.randint(-40, W), rng.randint(90, 200),
                  rng.randint(420, 900)) for _ in range(14)]
    windows = [(rng.randint(0, W), rng.randint(430, 1000),
                rng.random()) for _ in range(90)]
    rain = [(rng.randint(0, W), rng.randint(0, H), rng.randint(14, 34))
             for _ in range(130)]
    sparks = [(rng.randint(0, W), rng.randint(300, H), rng.random())
              for _ in range(50)]
    dur = float(scene["duration_s"])
    frames = max(1, int(dur * FPS))
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt",
         "rgb24", "-s", "{}x{}".format(W, H), "-r", str(FPS), "-i", "-",
         "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
         "-pix_fmt", "yuv420p", str(out_path)], stdin=subprocess.PIPE)
    for f in range(frames):
        t = f / FPS
        p = f / max(1, frames - 1)              # 0..1 through the scene
        zoom = 1.0 + 0.10 * p                   # slow push-in
        pan = int(26 * math.sin(p * math.pi))   # gentle lateral drift
        grad = Image.new("RGB", (1, H))
        for y in range(H):
            grad.putpixel((0, y), _lerp(top, horizon, y / H))
        img = grad.resize((W, H))
        d = ImageDraw.Draw(img, "RGBA")
        mx, my = W - 150 + pan // 3, 190        # moon + halo
        for r, a in ((150, 26), (105, 40), (72, 255)):
            d.ellipse([mx - r, my - r, mx + r, my + r],
                      fill=(238, 240, 255, a))
        d.ellipse([mx - 78, my - 92, mx + 34, my + 44], fill=top + (255,))
        base = 1010                              # skyline layers
        for layer, shade in ((0, _lerp(horizon, sil, 0.45)), (1, sil)):
            for bx, bw, bh in buildings:
                x = (bx + pan * (layer + 1) // 2) % (W + 220) - 110
                top_y = base - bh // (2 - layer) + layer * 130
                d.rectangle([x, top_y, x + bw, base + 40], fill=shade)
        for wx, wy, tw in windows:              # lit windows, twinkling
            if (tw + t * 0.35) % 1.0 < 0.72:
                d.rectangle([wx, wy, wx + 7, wy + 10],
                            fill=accent + (170,))
        d.rectangle([0, base, W, H], fill=sil)   # ground
        d.line([0, base, W, base], fill=accent + (120,), width=3)
        # glowing story object (the clue) pulsing ahead of the hero
        ox, oy = int(W * 0.68 + pan), base - 150 + int(10 * math.sin(t * 2.4))
        pulse = 0.72 + 0.28 * math.sin(t * 5.0)
        for r, a in ((120, 30), (78, 55), (44, 90)):
            rr = int(r * pulse)
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr],
                      fill=accent + (a,))
        d.ellipse([ox - 26, oy - 26, ox + 26, oy + 26], fill=(255, 246, 220))
        d.ellipse([ox - 13, oy - 13, ox + 13, oy + 13], fill=accent)
        # hero silhouette, walking toward the light (leg/arm swing, scarf)
        hx = int(W * (0.36 + 0.08 * p) + pan)
        bob = int(6 * abs(math.sin(t * 5.2)))
        hip_y, sh_y = base - 250 - bob, base - 400 - bob
        swing = int(46 * math.sin(t * 5.2))
        ink = (38, 46, 78)
        for sgn in (1, -1):                      # legs
            d.line([hx, hip_y, hx + sgn * swing, base - 96],
                   fill=ink, width=30)
            d.line([hx + sgn * swing, base - 96,
                    hx + sgn * swing - sgn * 18, base - 4],
                   fill=ink, width=24)
        d.polygon([(hx - 58, sh_y), (hx + 58, sh_y), (hx + 82, hip_y + 66),
                   (hx - 82, hip_y + 66)], fill=ink, outline=accent + (255,), width=4)  # coat
        for sgn in (1, -1):                      # arms
            d.line([hx + sgn * 48, sh_y + 22,
                    hx + sgn * 74 - sgn * swing // 2, hip_y + 30],
                   fill=(58, 68, 108), width=26)
        head_y = sh_y - 70
        d.ellipse([hx - 44, head_y - 48, hx + 44, head_y + 48], fill=(233, 191, 159))
        for k in range(7):                       # spiky anime hair
            ang = math.pi * (0.08 + 0.14 * k)
            d.polygon([(hx - 40 + 13 * k, head_y - 30),
                       (hx - 52 + 16 * k - int(58 * math.cos(ang)),
                        head_y - 30 - int(74 * math.sin(ang))),
                       (hx - 18 + 13 * k, head_y - 42)], fill=ink)
        scarf = [(hx - 34, sh_y + 8)]            # flowing scarf
        for k in range(1, 7):
            scarf.append((hx - 34 - 34 * k,
                          sh_y + 8 + int(26 * math.sin(t * 6 - k * 0.9)) + 9 * k))
        d.line(scarf, fill=(196, 40, 52), width=22)
        d.arc([hx - 46, head_y - 50, hx + 46, head_y + 50], 300, 80,
              fill=accent + (220,), width=5)     # rim light
        d.line([hx + 58, sh_y, hx + 82, hip_y + 66],
               fill=accent + (200,), width=5)
        for rx, ry, rl in rain:                  # rain streaks
            y = (ry + int(t * 900)) % H
            d.line([rx, y, rx - 6, y + rl], fill=(180, 205, 255, 90), width=2)
        for sx, sy, ph in sparks:                # rising embers / dust
            y = H - int((sy + t * 90 * (0.5 + ph)) % H)
            d.ellipse([sx, y, sx + 4, y + 4], fill=accent + (150,))
        if scene["beat"] == "climax":            # impact flash + speed lines
            if p < 0.10:
                d.rectangle([0, 0, W, H],
                            fill=(255, 255, 255, int(200 * (1 - p / 0.10))))
            for k in range(26):
                ang = k * math.tau / 26
                d.line([ox + int(150 * math.cos(ang)),
                        oy + int(150 * math.sin(ang)),
                        ox + int(340 * math.cos(ang)),
                        oy + int(340 * math.sin(ang))],
                       fill=(255, 255, 255, 110), width=3)
        if zoom > 1.001:                         # apply push-in crop
            cw, ch = int(W / zoom), int(H / zoom)
            img = img.crop(((W - cw) // 2, (H - ch) // 2,
                            (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.BILINEAR)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        die("ffmpeg failed rendering local clip {}".format(out_path))


def veo_clip(scene, out_path):
    key = gemini_key()
    if not key:
        die("Veo needs GEMINI_API_KEY (Google AI Studio key with Veo access; "
            "a Gemini Pro / Flow subscription is separate). "
            "Use --backend local or flow without a key.")
    model = os.environ.get("VEO_MODEL", "veo-3.1-fast-generate-preview")
    dur = min((4, 6, 8), key=lambda v: abs(v - scene["duration_s"]))
    prompt = scene["motion_prompt"] + " " + scene["image_prompt"]
    op = http_json("{}/models/{}:predictLongRunning".format(GEMINI_BASE, model),
                   {"instances": [{"prompt": prompt}],
                    "parameters": {"aspectRatio": "9:16",
                                   "durationSeconds": dur,
                                   "resolution": "720p"}},
                   {"x-goog-api-key": key})
    name = op.get("name") or die("Veo returned no operation name: {}".format(op))
    deadline = time.time() + 900
    while time.time() < deadline:
        time.sleep(10)
        req = urllib.request.Request(
            "{}/{}".format(GEMINI_BASE, name),
            headers={"x-goog-api-key": key})
        with urllib.request.urlopen(req, timeout=60) as resp:
            op = json.loads(resp.read().decode())
        if op.get("done"):
            break
        print("  Veo scene {} rendering...".format(scene["scene"]))
    else:
        die("Veo scene {} timed out after 15 minutes".format(scene["scene"]))
    if op.get("error"):
        die("Veo error: {}".format(op["error"]))
    try:
        uri = op["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
    except (KeyError, IndexError, TypeError):
        die("Veo response had no video URI: {}".format(json.dumps(op)[:600]))
    req = urllib.request.Request(uri, headers={"x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=300) as resp:
        Path(out_path).write_bytes(resp.read())


def flow_pack(scenes, outdir):
    lines = ["# Google Flow / Gemini — guided clip generation", "",
             "For each scene: open Flow (or Gemini video), paste the prompt,",
             "generate 9:16, download, and save with the exact filename in",
             "this folder. Then re-run the same command; assembly continues",
             "automatically once every clip is present.", ""]
    for s in scenes:
        lines += ["## scene-{:02d}.mp4  ({}s, {})".format(
                      s["scene"], s["duration_s"], s["beat"]),
                  "", s["motion_prompt"] + " " + s["image_prompt"], ""]
    Path(outdir, "FLOW-PROMPTS.md").write_text("\n".join(lines),
                                                encoding="utf-8")


def generate_clips(scenes, backend, outdir, seed_text=""):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    if backend == "flow":
        flow_pack(scenes, outdir)
    missing = []
    for s in scenes:
        clip = outdir / "scene-{:02d}.mp4".format(s["scene"])
        if clip.exists() and clip.stat().st_size > 10000:
            print("clip exists, keeping {}".format(clip.name)); continue
        if backend == "local":
            print("rendering {} (local)".format(clip.name))
            render_local_clip(s, clip, seed_text)
        elif backend == "veo":
            print("generating {} (Veo)".format(clip.name))
            veo_clip(s, clip)
        else:
            missing.append(clip.name)
    if missing:
        die("guided Flow mode: generate these clips from {}/FLOW-PROMPTS.md, "
            "save them in {}, then re-run: {}".format(
                outdir, outdir, ", ".join(missing)), 3)
    return outdir


# ------------------------------------------------------------------- TTS
def tts_flite(text, out_path, voice="kal"):
    txt = Path(str(out_path) + ".txt")
    txt.write_text(text, encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         "flite=textfile='{}':voice={}".format(txt, voice),
         "-ar", "48000", "-ac", "2", str(out_path)])
    txt.unlink(missing_ok=True)


def tts_gemini(text, out_path, voice="Kore"):
    key = gemini_key()
    if not key:
        die("Gemini TTS needs GEMINI_API_KEY. Use --tts flite without a key.")
    model = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
    data = http_json("{}/models/{}:generateContent".format(GEMINI_BASE, model),
                     {"contents": [{"parts": [{"text":
                        "Say slowly and dramatically: " + text}]}],
                      "generationConfig": {
                          "responseModalities": ["AUDIO"],
                          "speechConfig": {"voiceConfig": {
                              "prebuiltVoiceConfig": {"voiceName": voice}}}}},
                     {"x-goog-api-key": key})
    pcm = base64.b64decode(
        data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(str(out_path), "wb") as wf:   # raw PCM 24 kHz mono s16
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(24000)
        wf.writeframes(pcm)


def tts_openai(text, out_path, voice="alloy"):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        die("OpenAI TTS needs OPENAI_API_KEY. Use --tts flite without a key.")
    req = urllib.request.Request(
        "https://api.openai.com/v1/audio/speech",
        data=json.dumps({"model": os.environ.get("OPENAI_TTS_MODEL",
                                                 "gpt-4o-mini-tts"),
                         "voice": voice, "input": text}).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            Path(out_path).write_bytes(resp.read())
    except urllib.error.HTTPError as exc:
        die("OpenAI TTS HTTP {}: {}".format(
            exc.code, exc.read().decode(errors="replace")[:400]))


def narrate(scenes, tts, outdir, voice=None):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    if tts == "auto":
        tts = "gemini" if gemini_key() else (
            "openai" if os.environ.get("OPENAI_API_KEY") else "flite")
    print("Narration TTS: {}".format(tts))
    for s in scenes:
        ext = "mp3" if tts == "openai" else "wav"
        out = outdir / "scene-{:02d}.{}".format(s["scene"], ext)
        if tts == "none" or not s["narration"].strip():
            run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 "anullsrc=channel_layout=stereo:sample_rate=48000",
                 "-t", str(s["duration_s"]), str(outdir /
                 "scene-{:02d}.wav".format(s["scene"]))])
        elif tts == "flite":
            tts_flite(s["narration"], out, voice or "kal")
        elif tts == "gemini":
            tts_gemini(s["narration"], out, voice or "Kore")
        elif tts == "openai":
            tts_openai(s["narration"], out, voice or "alloy")
        else:
            die("unknown --tts {}".format(tts))
    return outdir


# --------------------------------------------------------------- captions
def _srt_time(sec):
    ms = int(round(sec * 1000))
    return "{:02d}:{:02d}:{:02d},{:03d}".format(
        ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def write_captions(scenes, path):
    lines, start = [], 0.0
    for i, s in enumerate(scenes, 1):
        end = start + float(s["duration_s"])
        if s["narration"].strip():
            lines += [str(i), "{} --> {}".format(_srt_time(start + 0.15),
                                                  _srt_time(end - 0.1)),
                      s["narration"].strip(), ""]
        start = end
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return path


# --------------------------------------------------------------- assemble
def assemble(scenes, clips_dir, audio_dir, captions, output):
    clips_dir, audio_dir = Path(clips_dir), Path(audio_dir)
    inputs, filters, labels = [], [], []
    for i, s in enumerate(scenes):
        clip = clips_dir / "scene-{:02d}.mp4".format(s["scene"])
        if not clip.exists():
            die("missing clip {}".format(clip), 3)
        audio = next((audio_dir / "scene-{:02d}.{}".format(s["scene"], e)
                      for e in ("wav", "mp3")
                      if (audio_dir / "scene-{:02d}.{}".format(
                          s["scene"], e)).exists()), None)
        inputs += ["-i", str(clip)]
        v_idx = len(inputs) // 2 - 1
        dur = float(s["duration_s"])
        filters.append(
            "[{}:v]trim=duration={},setpts=PTS-STARTPTS,"
            "scale=720:1280:force_original_aspect_ratio=increase,"
            "crop=720:1280,fps=30,setsar=1,format=yuv420p[v{}]"
            .format(v_idx, dur, i))
        if audio:
            inputs += ["-i", str(audio)]
            a_idx = len(inputs) // 2 - 1
            filters.append(
                "[{}:a]aresample=48000,apad,atrim=duration={},"
                "asetpts=PTS-STARTPTS[a{}]".format(a_idx, dur, i))
        else:
            filters.append(
                "anullsrc=channel_layout=stereo:sample_rate=48000,"
                "atrim=duration={}[a{}]".format(dur, i))
        labels.append("[v{}][a{}]".format(i, i))
    filters.append("{}concat=n={}:v=1:a=1[vout][aout]"
                   .format("".join(labels), len(scenes)))
    tmp = str(output) + ".nocap.mp4"
    run(["ffmpeg", "-y", "-v", "error"] + inputs +
        ["-filter_complex", ";".join(filters), "-map", "[vout]",
         "-map", "[aout]", "-c:v", "libx264", "-crf", "18",
         "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", tmp])
    if captions and Path(captions).exists():
        style = ("FontName=DejaVu Sans,FontSize=12,Bold=1,"
                 "PrimaryColour=&HFFFFFF,OutlineColour=&H000000,"
                 "BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=26,MarginL=36,MarginR=36")
        sub = "subtitles='{}':force_style='{}'".format(
            str(Path(captions).resolve()).replace("'", "\\'"), style)
        run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-vf", sub,
             "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
             "-c:a", "copy", "-movflags", "+faststart", str(output)])
        Path(tmp).unlink(missing_ok=True)
    else:
        Path(tmp).replace(output)
    print("Wrote {}".format(output))
    return output


# -------------------------------------------------------------------- CLI
def cmd_create(args):
    out = Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    scenes = prompt_to_scenes(args.prompt, args.llm, args.genre)
    (out / "scenes.json").write_text(
        json.dumps(scenes, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "prompt.txt").write_text(args.prompt + "\n", encoding="utf-8")
    generate_clips(scenes, args.backend, out / "clips", args.prompt)
    narrate(scenes, args.tts, out / "audio", args.voice)
    write_captions(scenes, out / "captions.srt")
    assemble(scenes, out / "clips", out / "audio",
             None if args.no_burn else out / "captions.srt",
             out / "final.mp4")
    print("Done: {}/final.mp4 (+ scenes.json, captions.srt, clips/, audio/)"
          .format(out))


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="One prompt in, finished vertical anime reel out.")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("create", help="full prompt-to-video pipeline")
    p.add_argument("prompt")
    p.add_argument("--outdir", default="out")
    p.add_argument("--llm", default="auto",
                   choices=["auto", "gemini", "openai", "template"])
    p.add_argument("--backend", default="local",
                   choices=["local", "veo", "flow"])
    p.add_argument("--tts", default="auto",
                   choices=["auto", "gemini", "openai", "flite", "none"])
    p.add_argument("--voice")
    p.add_argument("--genre", choices=sorted(GENRES))
    p.add_argument("--no-burn", action="store_true",
                   help="keep captions as .srt only, do not burn in")
    p.set_defaults(fn=cmd_create)

    p = sub.add_parser("prompt", help="prompt -> scenes.json only")
    p.add_argument("prompt")
    p.add_argument("--out", default="scenes.json")
    p.add_argument("--llm", default="auto",
                   choices=["auto", "gemini", "openai", "template"])
    p.add_argument("--genre", choices=sorted(GENRES))
    p.set_defaults(fn=lambda a: Path(a.out).write_text(json.dumps(
        prompt_to_scenes(a.prompt, a.llm, a.genre), indent=2,
        ensure_ascii=False), encoding="utf-8") or print("Wrote " + a.out))

    p = sub.add_parser("validate", help="validate a scenes.json")
    p.add_argument("scenes")
    p.set_defaults(fn=lambda a: checked(load_scenes(a.scenes)))

    p = sub.add_parser("generate", help="scenes.json -> scene clips")
    p.add_argument("scenes")
    p.add_argument("--backend", default="local",
                   choices=["local", "veo", "flow"])
    p.add_argument("--outdir", default="clips")
    p.set_defaults(fn=lambda a: generate_clips(
        checked(load_scenes(a.scenes)), a.backend, a.outdir))

    p = sub.add_parser("narrate", help="scenes.json -> narration audio")
    p.add_argument("scenes")
    p.add_argument("--tts", default="auto",
                   choices=["auto", "gemini", "openai", "flite", "none"])
    p.add_argument("--voice")
    p.add_argument("--outdir", default="audio")
    p.set_defaults(fn=lambda a: narrate(
        checked(load_scenes(a.scenes)), a.tts, a.outdir, a.voice))

    p = sub.add_parser("captions", help="scenes.json -> captions.srt")
    p.add_argument("scenes")
    p.add_argument("--out", default="captions.srt")
    p.set_defaults(fn=lambda a: print("Wrote {}".format(write_captions(
        checked(load_scenes(a.scenes)), a.out))))

    p = sub.add_parser("assemble", help="clips + audio + captions -> mp4")
    p.add_argument("scenes")
    p.add_argument("--clips", default="clips")
    p.add_argument("--audio", default="audio")
    p.add_argument("--captions", default="captions.srt")
    p.add_argument("--output", default="final.mp4")
    p.set_defaults(fn=lambda a: assemble(
        checked(load_scenes(a.scenes)), a.clips, a.audio,
        a.captions, a.output))

    args = ap.parse_args(argv)
    args.fn(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
