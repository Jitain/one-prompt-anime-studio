#!/usr/bin/env python3
"""Dependency-free scene validator and FFmpeg assembly-script generator."""
import argparse
import json
import shlex
import sys
from pathlib import Path

REQUIRED = ("scene", "beat", "duration_s", "characters", "setting", "action",
            "camera", "image_prompt", "motion_prompt", "narration", "sfx_cue")
BEATS = {"hook", "escalation", "twist", "climax", "cta"}


def load_scenes(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("cannot read valid JSON from {}: {}".format(path, exc))
    if not isinstance(data, list) or not data:
        raise ValueError("top-level JSON value must be a non-empty array of scenes")
    return data


def validate(scenes):
    errors = []
    total = 0.0
    climax_starts = []
    for index, scene in enumerate(scenes, 1):
        prefix = "scene {}: ".format(index)
        if not isinstance(scene, dict):
            errors.append(prefix + "must be a JSON object")
            continue
        missing = [key for key in REQUIRED if key not in scene]
        if missing:
            errors.append(prefix + "missing fields: " + ", ".join(missing))
            continue
        if scene["scene"] != index:
            errors.append(prefix + "scene must be numbered {} in sequence".format(index))
        if scene["beat"] not in BEATS:
            errors.append(prefix + "beat must be one of " + ", ".join(sorted(BEATS)))
        duration = scene["duration_s"]
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration <= 0:
            errors.append(prefix + "duration_s must be a positive number")
            duration = 0
        elif duration > 8:
            errors.append(prefix + "duration_s must not exceed 8 seconds")
        if scene["beat"] == "hook" and isinstance(duration, (int, float)) and duration > 3:
            errors.append(prefix + "hook duration must be 3 seconds or less")
        total += duration if isinstance(duration, (int, float)) and not isinstance(duration, bool) and duration > 0 else 0
        if scene["beat"] == "climax":
            climax_starts.append(total - duration)
        if not isinstance(scene["characters"], list) or not scene["characters"] or not all(isinstance(x, str) and x.strip() for x in scene["characters"]):
            errors.append(prefix + "characters must be a non-empty array of non-empty names")
        for key in ("setting", "action", "camera", "image_prompt", "motion_prompt", "narration", "sfx_cue"):
            if not isinstance(scene[key], str) or (key != "narration" and not scene[key].strip()):
                errors.append(prefix + key + " must be " + ("a string" if key == "narration" else "a non-empty string"))
    if len(climax_starts) != 1:
        errors.append("story must contain exactly one climax beat")
    elif total > 0:
        position = climax_starts[0] / total
        if not 0.70 <= position <= 0.85:
            errors.append("climax must start at 70-85% of total duration (currently {:.1%})".format(position))
    return errors, total


def assemble(scenes, script_path, output_path):
    clips = ["scene-{:02d}.mp4".format(i) for i in range(1, len(scenes) + 1)]
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "# Render each scene in Google Flow / Gemini, then place the clips beside this script.",
        "# Target: 720x1280 (9:16), 30 fps; each generated scene is at most 8 seconds.",
        "command -v ffmpeg >/dev/null 2>&1 || { echo 'FFmpeg is required.' >&2; exit 1; }",
        "command -v ffprobe >/dev/null 2>&1 || { echo 'ffprobe is required.' >&2; exit 1; }",
        "# Each clip is trimmed to its scene duration_s; clips with no audio",
        "# track (common from Gemini/Flow) get a silent track of that length.",
        "workdir=$(mktemp -d)",
        "trap 'rm -rf \"$workdir\"' EXIT",
        ": > \"$workdir/concat.txt\"",
    ]
    for i, (clip, scene) in enumerate(zip(clips, scenes), 1):
        duration = scene["duration_s"]
        norm = "norm-{:02d}.mp4".format(i)
        lines.append("[[ -f {} ]] || {{ echo {} >&2; exit 1; }}".format(
            shlex.quote(clip), shlex.quote("Missing clip: " + clip)))
        lines.append(
            "if ffprobe -v error -select_streams a -show_entries stream=index "
            "-of csv=p=0 {} | grep -q .; then audio_map='0:a:0'; else audio_map='1:a:0'; fi".format(
                shlex.quote(clip)))
        lines.append(
            "ffmpeg -y -v error -i {clip} -f lavfi -t {dur} "
            "-i anullsrc=channel_layout=stereo:sample_rate=48000 "
            "-filter_complex '[0:v]trim=duration={dur},setpts=PTS-STARTPTS,"
            "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
            "fps=30,setsar=1,format=yuv420p[v]' "
            "-map '[v]' -map \"$audio_map\" -t {dur} "
            "-af 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo' "
            "-c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k "
            "\"$workdir/{norm}\"".format(clip=shlex.quote(clip), dur=duration, norm=norm))
        lines.append("printf \"file '%s/%s'\\n\" \"$workdir\" {} >> \"$workdir/concat.txt\"".format(norm))
    lines.append(
        "ffmpeg -y -v error -f concat -safe 0 -i \"$workdir/concat.txt\" "
        "-c copy -movflags +faststart " + shlex.quote(output_path))
    Path(script_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        Path(script_path).chmod(0o755)
    except OSError:
        pass


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate anime scene JSON and emit an FFmpeg assembly script.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate", help="validate a scene JSON file")
    check.add_argument("scenes")
    build = sub.add_parser("assemble", help="validate scenes and emit an FFmpeg shell script")
    build.add_argument("scenes")
    build.add_argument("--script", default="assemble.sh")
    build.add_argument("--output", default="final.mp4")
    args = parser.parse_args(argv)
    try:
        scenes = load_scenes(args.scenes)
        errors, total = validate(scenes)
        if errors:
            for error in errors:
                print("ERROR: " + error, file=sys.stderr)
            return 1
        print("Valid: {} scenes, {:.1f}s total.".format(len(scenes), total))
        if args.command == "assemble":
            assemble(scenes, args.script, args.output)
            print("Wrote {} (expects scene-01.mp4, ... in the current directory).".format(args.script))
        return 0
    except ValueError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
