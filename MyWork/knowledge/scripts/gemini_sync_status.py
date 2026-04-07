#!/usr/bin/env python3
from __future__ import annotations

import json
import math
import sqlite3
import subprocess
from collections import Counter
from datetime import timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
RUNTIME_DIR = REPO_ROOT / "MyWork" / "knowledge" / "runtime"
INDEX_DB = RUNTIME_DIR / "indexes" / "chroma.sqlite3"
VIDEO_SEGMENTS_DIR = RUNTIME_DIR / "video_segments"
COURSE_MATERIALS_DIR = REPO_ROOT / "Information" / "course_materials"
SYNC_PATTERN = "thermo_knowledge sync --provider gemini --execute"
VIDEO_SEGMENT_SECONDS = 30


def run_command(args: list[str]) -> str:
    result = subprocess.run(
        args,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0 and result.stdout.strip() == "" and result.stderr.strip() == "":
        return ""
    if result.returncode != 0:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(args)}\n{result.stderr.strip()}")
    return result.stdout.strip()


def parse_etime(value: str) -> int:
    value = value.strip()
    if not value:
        return 0
    days = 0
    if "-" in value:
        day_str, value = value.split("-", 1)
        days = int(day_str)
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 3:
        hours, minutes, seconds = parts
    elif len(parts) == 2:
        hours = 0
        minutes, seconds = parts
    else:
        hours = 0
        minutes = 0
        seconds = parts[0]
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def find_sync_process() -> dict | None:
    output = run_command(["pgrep", "-af", SYNC_PATTERN]) if shutil_which("pgrep") else ""
    lines = [line for line in output.splitlines() if line.strip()]
    if not lines:
        return None
    pid = lines[0].split(maxsplit=1)[0]
    ps_output = run_command(["ps", "-p", pid, "-o", "pid=,etime=,time=,%cpu=,%mem=,stat=,cmd="])
    if not ps_output:
        return None
    parts = ps_output.split(None, 5)
    return {
        "pid": int(parts[0]),
        "elapsed_seconds": parse_etime(parts[1]),
        "cpu_time": parts[2],
        "cpu_percent": float(parts[3]),
        "mem_percent": float(parts[4]),
        "status": parts[5].split(None, 1)[0],
        "cmd": parts[5],
    }


def shutil_which(binary: str) -> str | None:
    result = subprocess.run(
        ["bash", "-lc", f"command -v {binary} || true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    path = result.stdout.strip()
    return path or None


def collection_counts() -> dict[str, int]:
    counts = Counter()
    if not INDEX_DB.exists():
        return {}
    conn = sqlite3.connect(str(INDEX_DB))
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT c.name, count(e.id) "
            "FROM embeddings e "
            "JOIN segments s ON e.segment_id=s.id "
            "JOIN collections c ON s.collection=c.id "
            "GROUP BY c.name "
            "ORDER BY c.name"
        )
        for name, count in cur.fetchall():
            counts[name] = count
    finally:
        conn.close()
    return dict(counts)


def video_files() -> list[Path]:
    return sorted(COURSE_MATERIALS_DIR.glob("*.mp4"))


def expected_video_segments() -> tuple[int, list[tuple[str, int]]]:
    details: list[tuple[str, int]] = []
    total = 0
    for path in video_files():
        payload = json.loads(
            run_command(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(path),
                ]
            )
        )
        duration = float(payload["format"]["duration"])
        count = math.ceil(duration / VIDEO_SEGMENT_SECONDS)
        details.append((path.name, count))
        total += count
    return total, details


def existing_segment_files() -> int:
    if not VIDEO_SEGMENTS_DIR.exists():
        return 0
    return sum(1 for path in VIDEO_SEGMENTS_DIR.rglob("*.mp4") if path.is_file())


def fmt_duration(seconds: int | float | None) -> str:
    if seconds is None:
        return "unknown"
    return str(timedelta(seconds=int(max(0, seconds))))


def build_eta(process: dict | None, expected_segments: int, current_segments: int) -> tuple[str, str]:
    if not process or process["elapsed_seconds"] <= 0 or current_segments <= 0:
        return ("unknown", "No live process or no segment progress yet.")
    elapsed = process["elapsed_seconds"]
    rate = current_segments / elapsed
    if rate <= 0:
        return ("unknown", "Unable to estimate from current progress.")
    segment_eta = (expected_segments - current_segments) / rate
    multiplier = 1.35
    total_eta = segment_eta * multiplier
    note = (
        f"Based on {current_segments}/{expected_segments} rendered video clips over "
        f"{fmt_duration(elapsed)}. Multiplier 1.35 accounts for the current code path's "
        "final video embedding/upsert tail."
    )
    return (fmt_duration(total_eta), note)


def main() -> int:
    process = find_sync_process()
    counts = collection_counts()
    expected_segments, detail_rows = expected_video_segments()
    current_segments = existing_segment_files()
    eta, eta_note = build_eta(process, expected_segments, current_segments)

    print("Gemini Sync Status")
    print("==================")
    print(f"repo: {REPO_ROOT}")
    print(f"sync_running: {'yes' if process else 'no'}")
    if process:
        print(f"pid: {process['pid']}")
        print(f"elapsed: {fmt_duration(process['elapsed_seconds'])}")
        print(f"cpu_time: {process['cpu_time']}")
        print(f"cpu_percent: {process['cpu_percent']:.1f}")
        print(f"mem_percent: {process['mem_percent']:.1f}")
        print(f"status: {process['status']}")
    print("")
    print("Persisted Index Counts")
    print("----------------------")
    print(f"gemini_text: {counts.get('gemini_text', 0)}")
    print(f"gemini_image: {counts.get('gemini_image', 0)}")
    print(f"gemini_video: {counts.get('gemini_video', 0)}")
    print(f"total_persisted: {sum(counts.values())}")
    print("")
    print("Video Progress")
    print("--------------")
    percent = (current_segments / expected_segments * 100) if expected_segments else 0.0
    print(f"rendered_video_segments: {current_segments}/{expected_segments} ({percent:.1f}%)")
    print(f"eta_remaining: {eta}")
    print(f"eta_basis: {eta_note}")
    print("")
    print("Per-Video Expected Segments")
    print("---------------------------")
    for name, count in detail_rows:
        print(f"{count:>4}  {name}")
    print("")
    if not process and counts.get("gemini_video", 0) >= expected_segments:
        print("done: yes")
    elif not process:
        print("done: no (sync process not running and video embeddings are incomplete)")
    else:
        print("done: no")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
