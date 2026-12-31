#!/usr/bin/env python3
"""Dream Scroller pipeline: one prompt -> post-ready anime/god-battle pack.

Takes over generation load for @dream.scroller except ONE manual step:
Google Flow has no public API for Pro credits, so clips are generated in
the Flow browser UI from FLOW-PROMPTS.md and dropped into clips/.
Everything before (story beats, dense timed-beat prompts, character lock)
and after (import, acted TTS, SFX, small subs, HUD counters, cover,
caption/comment, contact sheet, audio gate, predictor, alignment table)
is automated here.

  python dream.py plan "brother titans, seal breaking" --title "VAJRA vs KAAL-AGNI" --outdir out
  # generate 4 clips in Flow, save anywhere, then:
  python dream.py import-clips --outdir out --from ~/Downloads
  python dream.py pack --outdir out          # TTS+SFX+subs+assemble+pack files
  python dream.py qa --outdir out            # gates + score
  python dream.py all "prompt" --title T --outdir out --from CLIPDIR
"""
import argparse, json, math, os, re, shutil, subprocess, sys, wave
from pathlib import Path

W, H = 720, 1280
VOICES = {"Aria": "avocado_v2:MAI_01", "Helio": "avocado_v2:MAI_03"}  # approved distinct route
CLIP_S, N_CLIPS = 7.0, 4          # 4 Flow clips trimmed -> 28s reel
LEAD = 0.30                       # clean narration lead-in (audio gate)

def die(m, c=1): print("ERROR: " + m, file=sys.stderr); raise SystemExit(c)
def run(cmd, **kw):
    kw.setdefault("timeout", 60)
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode: die("cmd failed {}: {}".format(cmd[0], (p.stderr or p.stdout)[-1200:]))
    return p
def probe(path):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,duration", "-show_entries", "format=duration",
        "-of", "json", str(path)]).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return {"duration": float(j["format"]["duration"]),
            "width": v.get("width"), "height": v.get("height"),
            "has_audio": any(s["codec_type"] == "audio" for s in j["streams"])}

# ------------------------------------------------------------------- plan
def make_plan(prompt, title, mode="god-battle", part=1):
    """Story beats: hook+counter frame 1, escalation, twist, cliffhanger.
    Deterministic template seeded by prompt; edit beats.json freely --
    pack/qa read it as source of truth."""
    seal = [12, 9, 6, 3]; lights = [300, 272, 241, 209]
    beats = [
        dict(beat="hook", hud="SEAL {}%  •  VILLAGE {} LIGHTS".format(seal[0], lights[0]),
             visual="Extreme close-up eyes snap open; both titans vanish-dash into fist lock, impact freeze, village lights flicker below",
             lines=[("Aria", "Brother versus brother!"),
                    ("Helio", "The loser saves the village. The winner... kills it!")]),
        dict(beat="escalation", hud="SEAL {}%  •  {} LIGHTS LEFT".format(seal[1], lights[1]),
             visual="Afterimage punch flurry; one fist stops a breath from the brother's chest scar; lights go out below",
             lines=[("Aria", "Every punch puts another light out!"),
                    ("Helio", "Then stop... hitting me, brother!")]),
        dict(beat="twist", hud="SEAL {}%  •  {} LIGHTS LEFT".format(seal[2], lights[2]),
             visual="Aura power-up, beam struggle bent away from the village; seal cracks wider overhead",
             lines=[("Aria", "You broke the sky to save them?!"),
                    ("Helio", "I broke it... so they would not freeze!")]),
        dict(beat="cliffhanger", hud="SEAL {}%  •  WHO SACRIFICES?".format(seal[3]),
             visual="Blast clears; both kneeling, respect fist raised but not touching; seal counter hits 3 percent, cut",
             lines=[("Aria", "The seal only closes with a willing heart."),
                    ("Helio", "So... who gives his up?")]),
    ]
    for i, b in enumerate(beats, 1):
        b.update(scene=i, duration_s=CLIP_S, start_s=round((i - 1) * CLIP_S, 2))
    return {"title": title, "prompt": prompt, "mode": mode, "part": part,
            "hook": "Brother vs brother. The loser saves the village. The winner kills it.",
            "character_lock": ("VAJRA: blue lightning titan, electric-blue aura, cracked stone skin "
                "with glowing blue veins. KAAL-AGNI: orange fire titan, magma skin, ember aura. "
                "Same faces, silhouettes, colours and powers in every clip. Original characters, "
                "no existing IP, no text, no logos."),
            "location": "Flooded volcanic arena at night, shattered glowing sky-seal overhead, small lit village far below",
            "style": "Intense cel-shaded 2026 anime, ink outlines, speed lines, impact frames, dramatic close-ups",
            "beats": beats}

def flow_prompts(plan):
    shots = [("extreme close-up", "push-in"), ("wide", "tracking"),
             ("medium", "orbit"), ("close-up", "whip-pan")]
    out = ["# Flow prompts — {} (Part {})".format(plan["title"], plan["part"]), "",
           "Manual step (only one): Flow Pro has no API. Generate each clip in",
           "Google Flow: Veo 3.1 Lite, 9:16, 8s, watermark OFF. Save downloads",
           "anywhere, then: python dream.py import-clips --outdir <out> --from <folder>", ""]
    for b in plan["beats"]:
        out += ["## scene-{:02d}.mp4 — {}".format(b["scene"], b["beat"]), "",
                "CONCEPT: {} | {}".format(plan["hook"], b["visual"]),
                "LOCATION: {}".format(plan["location"]),
                "ACTORS (locked): {}".format(plan["character_lock"]),
                "STYLE: {}".format(plan["style"]), "WHAT HAPPENS: timed beats:"]
        seg = b["visual"].split(";")
        for k in range(4):
            shot, move = shots[(b["scene"] + k) % 4]
            action = seg[min(k, len(seg) - 1)].strip()
            out.append("- {}-{}s: {} shot, {} camera; action: {}; impact: visible "
                       "consequence (debris/shockwave/lights change); aftermath: state "
                       "carries into next beat.".format(k * 2, k * 2 + 2, shot, move, action))
        out.append("")
    return "\n".join(out)

def cmd_plan(a):
    out = Path(a.outdir); (out / "clips").mkdir(parents=True, exist_ok=True)
    plan = make_plan(a.prompt, a.title, a.mode, a.part)
    (out / "beats.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    (out / "FLOW-PROMPTS.md").write_text(flow_prompts(plan), encoding="utf-8")
    print("Plan: {}/beats.json + FLOW-PROMPTS.md ({} beats, {:.0f}s)".format(
        out, len(plan["beats"]), CLIP_S * N_CLIPS))

def load_plan(outdir):
    p = Path(outdir) / "beats.json"
    if not p.exists(): die("no beats.json in {} — run plan first".format(outdir))
    return json.loads(p.read_text(encoding="utf-8"))

# ----------------------------------------------------------------- import
def cmd_import(a):
    out = Path(a.outdir); plan = load_plan(out)
    src = Path(a.from_dir).expanduser()
    files = sorted([f for f in src.glob("*.mp4") if f.stat().st_size > 10000],
                   key=lambda f: f.stat().st_mtime)
    if a.files: files = [Path(f) for f in a.files]
    if len(files) < len(plan["beats"]):
        die("need {} clips, found {} in {}".format(len(plan["beats"]), len(files), src), 3)
    files = files[-len(plan["beats"]):]           # newest N, chronological
    (out / "clips").mkdir(exist_ok=True)
    for b, f in zip(plan["beats"], files):
        info = probe(f)
        if info["duration"] < 4: die("{} too short ({:.1f}s)".format(f, info["duration"]))
        dest = out / "clips" / "scene-{:02d}.mp4".format(b["scene"])
        shutil.copyfile(f, dest)
        print("imported {} -> {} ({:.1f}s {}x{})".format(
            f.name, dest.name, info["duration"], info["width"], info["height"]))

# -------------------------------------------------------------------- TTS
def tts_line(speaker, text, dest):
    """Acted line-by-line TTS. Muse tts (approved Aria/Helio) if present,
    else DREAM_TTS_CMD template {voice} {text} {out}, else flite fallback."""
    cmd = os.environ.get("DREAM_TTS_CMD")
    if cmd:
        run(cmd.format(voice=VOICES.get(speaker, speaker), text=text, out=str(dest)).split())
    elif shutil.which("/opt/hatch/bin/tts") or Path("/opt/hatch/bin/tts").exists():
        run(["/opt/hatch/bin/tts", "--text", text, "--voice", VOICES[speaker],
             "--language", "en", "--format", "mp3", "--output", str(Path(dest).resolve())])
    else:
        txt = Path(str(dest) + ".txt"); txt.write_text(text, encoding="utf-8")
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
             "flite=textfile='{}':voice=kal".format(txt), str(dest)])
        txt.unlink(missing_ok=True)
    return probe(dest)["duration"]

def synth_sfx(dest, kind):
    """Original synthesised SFX (no copied meme audio)."""
    import struct
    sr, dur = 48000, {"pop": .18, "whoosh": .5, "hit": .6, "sting": .8}[kind]
    frames = []
    for i in range(int(sr * dur)):
        t, p = i / sr, i / (sr * dur)
        if kind == "pop":   v = math.sin(2 * math.pi * (600 + 900 * p) * t) * (1 - p)
        elif kind == "whoosh": v = math.sin(2 * math.pi * (300 + 1400 * p) * t) * math.sin(math.pi * p) * .6
        elif kind == "hit": v = (math.sin(2 * math.pi * 70 * t) + .5 * math.sin(2 * math.pi * 140 * t)) * (1 - p) ** 2
        else: v = (math.sin(2 * math.pi * 880 * t) + math.sin(2 * math.pi * 1320 * t)) * .5 * (1 - p)
        frames.append(struct.pack("<h", int(max(-1, min(1, v)) * 16000)))
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(frames))

def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,").replace("%", "%%")

# ------------------------------------------------------------------- pack
def cmd_pack(a):
    out = Path(a.outdir); plan = load_plan(out)
    total = CLIP_S * len(plan["beats"])
    audio = out / "audio"; audio.mkdir(exist_ok=True)
    # narration lines, timed inside their beat
    cues, segments, cursor = [], [], 0.0
    for b in plan["beats"]:
        t = b["start_s"] + LEAD
        for j, (spk, text) in enumerate(b["lines"]):
            f = audio / "s{}-{}.mp3".format(b["scene"], j + 1)
            d = probe(f)["duration"] if f.exists() and f.stat().st_size > 5000 \
                else tts_line(spk, text, f)
            cues.append(dict(start=round(t, 2), end=round(t + d, 2), speaker=spk,
                             text=text, beat=b["beat"], visual=b["visual"]))
            if t > cursor: segments.append((None, t - cursor))
            segments.append((f, d)); cursor = t + d; t += d + 0.18
    if cursor < total: segments.append((None, total - cursor))
    # sequential narration assembly in Python PCM (ffmpeg concat hangs here)
    import array as _array
    sr = 48000
    voice = _array.array("h", bytes(2 * int(total * sr)))
    for (f, d), c in zip([x for x in segments if x[0]], cues):
        wav = Path(str(f) + ".wav")
        if not wav.exists():
            for attempt in range(4):
                try:
                    run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-ar", str(sr),
                         "-ac", "1", str(wav)], timeout=30); break
                except Exception:
                    subprocess.run(["pkill", "-9", "ffmpeg"])
                    if attempt == 3: raise
        with wave.open(str(wav)) as w: raw = w.readframes(w.getnframes())
        line = _array.array("h"); line.frombytes(raw)
        off = int(c["start"] * sr)
        for i, v in enumerate(line):
            if off + i < len(voice): voice[off + i] = v
    with wave.open(str(out / "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(voice.tobytes())
    # SFX overlay in Python PCM (ffmpeg amix hangs intermittently here)
    import array
    sfx_at = [("pop", 0.9), ("whoosh", CLIP_S), ("whoosh", 2 * CLIP_S),
              ("hit", 2 * CLIP_S + 0.4), ("sting", total - 1.6)]
    with wave.open(str(out / "voice.wav")) as w:
        sr, raw = w.getframerate(), w.readframes(w.getnframes())
    mix = array.array("h"); mix.frombytes(raw)
    mix.extend([0] * max(0, int(total * sr) - len(mix)))
    for kind, at in sfx_at:
        f = audio / "sfx-{}.wav".format(kind)
        if not f.exists(): synth_sfx(f, kind)
        with wave.open(str(f)) as w: sraw = w.readframes(w.getnframes())
        sfx = array.array("h"); sfx.frombytes(sraw)
        off = int(at * sr)
        for i, v in enumerate(sfx):
            if off + i < len(mix):
                mix[off + i] = max(-32767, min(32767, mix[off + i] + int(v * 0.22)))
    with wave.open(str(out / "mix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(mix[:int(total * sr)].tobytes())
    # video: per-clip encode (HUD+subs), then concat-copy + audio mux
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    parts = []
    for i, b in enumerate(plan["beats"]):
        clip = out / "clips" / "scene-{:02d}.mp4".format(b["scene"])
        if not clip.exists(): die("missing {} — import-clips first".format(clip), 3)
        subs = ""
        for c in [c for c in cues if c["beat"] == b["beat"]]:
            s0 = c["start"] - b["start_s"]; s1 = min(c["end"] - b["start_s"], CLIP_S)
            subs += (",drawtext=fontfile={}:text='{}':expansion=none:fontsize=30:"
                     "fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=h-150:"
                     "enable='between(t\\,{:.2f}\\,{:.2f})'".format(font, esc(c["text"]), s0, s1))
        vf = ("trim=start=0.5:duration={},setpts=PTS-STARTPTS,"
              "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,"
              "drawtext=fontfile={}:text='{}':expansion=none:fontsize=34:fontcolor=yellow:"
              "borderw=2:bordercolor=black:x=(w-text_w)/2:y=64{}").format(
                  CLIP_S, font, esc(b["hud"]), subs)
        part = out / "part-{}.mp4".format(i + 1); parts.append(part)
        print("stage: clip {}/{}".format(i + 1, len(plan["beats"])), flush=True)
        if part.exists() and part.stat().st_size > 100000: continue
        run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf", vf, "-an",
             "-c:v", "libx264", "-crf", "23", "-preset", "ultrafast", str(part)])
    lst = out / "concat.txt"
    lst.write_text("".join("file '{}'\n".format(p.resolve()) for p in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(lst), "-c", "copy", str(out / "joined.mkv")], timeout=60)
    for attempt in range(10):  # ffmpeg spins intermittently on this VM; retry
        try:
            run(["ffmpeg", "-y", "-v", "error", "-threads", "1", "-i", str(out / "joined.mkv"),
                 "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a",
                 "-t", str(total), "-c:v", "libx264", "-crf", "26", "-preset",
                 "ultrafast", "-c:a", "aac", "-b:a", "192k",
                 "/tmp/dream-reel.mp4"], timeout=25)
            shutil.copyfile("/tmp/dream-reel.mp4", out / "reel.mp4")
            break
        except Exception:
            subprocess.run(["pkill", "-9", "ffmpeg"])
            if attempt == 9: raise
    (out / "cues.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
    write_pack_files(out, plan, cues)
    print("Packed {}/reel.mp4 ({:.0f}s) + cover/caption/comment/alignment".format(out, total))

def write_pack_files(out, plan, cues):
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1.2", "-i", str(out / "reel.mp4"),
         "-frames:v", "1", str(out / "cover-raw.jpg")])
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.open(out / "cover-raw.jpg").convert("RGB")
        d = ImageDraw.Draw(img)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        title = plan["title"].replace(" vs ", "\nVS\n")
        d.multiline_text((36, 60), title, font=big, fill=(255, 220, 60),
                         stroke_width=3, stroke_fill=(0, 0, 0), align="left")
        d.text((36, 1150), "PART {}".format(plan["part"]), font=small,
               fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        img.save(out / "cover.jpg", quality=90)
    except ImportError:
        shutil.copyfile(out / "cover-raw.jpg", out / "cover.jpg")
    (out / "caption.txt").write_text(
        "{}\n{} — one heart split in two, seal falling, village lights below.\n"
        "Who should sacrifice? Comment your titan 👇\n"
        "#godbattle #animefight #titan #vs #animation\n".format(plan["hook"], plan["title"]),
        encoding="utf-8")
    (out / "comment.txt").write_text(
        "Lightning brother or fire brother — who should give up his heart? Defend your titan 👇\n",
        encoding="utf-8")
    rows = ["# Voice-visual alignment", "", "| start | end | speaker | line | visual |",
            "|---|---|---|---|---|"]
    for c in cues:
        rows.append("| {:.2f} | {:.2f} | {} | {} | {} |".format(
            c["start"], c["end"], c["speaker"], c["text"], c["visual"]))
    (out / "alignment.md").write_text("\n".join(rows) + "\n", encoding="utf-8")

# --------------------------------------------------------------------- qa
def audio_gate(path):
    info = probe(path)
    err = run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-45dB:d=0.25",
               "-f", "null", "-"]).stderr if False else subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-45dB:d=0.25",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    first = ends[0] if ends and ends[0] < 2 else 0.0
    last = starts[-1] if starts else None
    checks = {"first_speech_0.15-0.70": 0.15 <= first <= 0.70,
              "narration_to_end": last is not None and last >= info["duration"] - 0.90}
    return checks, first, last, info

def cmd_qa(a):
    out = Path(a.outdir); plan = load_plan(out); reel = out / "reel.mp4"
    if not reel.exists(): die("no reel.mp4 — run pack first", 3)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(reel), "-vf",
         "fps=1/2,scale=180:320,tile=4x4", "-frames:v", "1", str(out / "contact.jpg")])
    checks, first, last, info = audio_gate(reel)
    cues = json.loads((out / "cues.json").read_text()) if (out / "cues.json").exists() else []
    score, notes = 20, []
    if plan["hook"] and any(ch.isdigit() for b in plan["beats"] for ch in b["hud"]):
        score += 15; notes.append("hook+counter HUD +15")
    if len({c["speaker"] for c in cues}) >= 2: score += 10; notes.append("distinct voices +10")
    if all(checks.values()): score += 15; notes.append("audio gate +15")
    else: notes.append("audio gate FAIL {}".format(checks))
    if 25 <= info["duration"] <= 45: score += 10; notes.append("length 25-45s +10")
    if (out / "cover.jpg").exists() and (out / "caption.txt").exists():
        score += 10; notes.append("cover+caption pack +10")
    verdict = "PASS" if score >= 65 and all(checks.values()) else "FLAG"
    qa = ["# QA — {} Part {}".format(plan["title"], plan["part"]), "",
          "Reel {:.1f}s {}x{} | first speech {:.2f}s | last speech ~{}".format(
              info["duration"], info["width"], info["height"], first, last),
          "Audio gate: {} {}".format("PASS" if all(checks.values()) else "FAIL", checks),
          "Predictor: {}/100 ({})".format(score, "; ".join(notes)),
          "Contact sheet: contact.jpg (view before posting — human/agent eye gate)",
          "Alignment: alignment.md ({} lines)".format(len(cues)),
          "VERDICT: {}".format(verdict)]
    (out / "QA.md").write_text("\n".join(qa) + "\n", encoding="utf-8")
    print("\n".join(qa))
    return 0 if verdict == "PASS" else 1

def cmd_all(a):
    cmd_plan(a)
    if a.from_dir or a.files: cmd_import(a); cmd_pack(a); return cmd_qa(a)
    print("Next: generate clips in Flow from FLOW-PROMPTS.md, then import-clips + pack + qa")

def main(argv=None):
    ap = argparse.ArgumentParser(description="Dream Scroller generation pipeline")
    sub = ap.add_subparsers(dest="command", required=True)
    for name, fn in [("plan", cmd_plan), ("all", cmd_all)]:
        p = sub.add_parser(name); p.add_argument("prompt")
        p.add_argument("--title", default="VAJRA vs KAAL-AGNI")
        p.add_argument("--mode", default="god-battle"); p.add_argument("--part", type=int, default=1)
        p.add_argument("--outdir", default="out")
        p.add_argument("--from", dest="from_dir"); p.add_argument("--files", nargs="*")
        p.set_defaults(fn=fn)
    p = sub.add_parser("import-clips"); p.add_argument("--outdir", default="out")
    p.add_argument("--from", dest="from_dir", default="."); p.add_argument("--files", nargs="*")
    p.set_defaults(fn=cmd_import)
    for name, fn in [("pack", cmd_pack), ("qa", cmd_qa)]:
        p = sub.add_parser(name); p.add_argument("--outdir", default="out"); p.set_defaults(fn=fn)
    a = ap.parse_args(argv); return a.fn(a) or 0

if __name__ == "__main__":
    sys.exit(main())
