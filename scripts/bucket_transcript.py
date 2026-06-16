#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path


TIME_LINE = re.compile(
    r"^(?P<s>\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s*-\s*"
    r"(?P<e>\d{2}:\d{2}:\d{2}(?:\.\d+)?)$"
)


def parse_time(value: str) -> float:
    h, m, s = value.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def fmt_time(seconds: float) -> str:
    seconds = max(0, int(seconds))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def read_jsonl(path: Path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        data = json.loads(line)
        start = data.get("start")
        end = data.get("end")
        text = data.get("text", "").strip()
        if start is not None and end is not None and text:
            yield float(start), float(end), text


def read_markdown(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    current = None
    text_lines = []
    for line in lines + [""]:
        match = TIME_LINE.match(line.strip())
        if match:
            if current and text_lines:
                yield current[0], current[1], " ".join(text_lines).strip()
            current = (parse_time(match.group("s")), parse_time(match.group("e")))
            text_lines = []
        elif current and line.strip() and not line.startswith("#"):
            text_lines.append(line.strip())
    if current and text_lines:
        yield current[0], current[1], " ".join(text_lines).strip()


def bucket_segments(segments, minutes: int):
    bucket_size = minutes * 60
    buckets = []
    for start, end, text in segments:
        bucket_index = int(start // bucket_size)
        while len(buckets) <= bucket_index:
            i = len(buckets)
            buckets.append(
                {
                    "start": i * bucket_size,
                    "end": (i + 1) * bucket_size,
                    "texts": [],
                }
            )
        buckets[bucket_index]["end"] = max(buckets[bucket_index]["end"], end)
        buckets[bucket_index]["texts"].append(text)
    return [b for b in buckets if b["texts"]]


def main():
    parser = argparse.ArgumentParser(
        description="Aggregate timestamped transcript segments into 5/10 minute buckets."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--minutes", type=int, default=5)
    args = parser.parse_args()

    if args.minutes <= 0:
        raise SystemExit("--minutes must be positive")

    if args.input.suffix.lower() == ".jsonl":
        segments = list(read_jsonl(args.input))
    else:
        segments = list(read_markdown(args.input))

    if not segments:
        raise SystemExit(f"No timestamped segments found in {args.input}")

    buckets = bucket_segments(segments, args.minutes)
    lines = []
    for bucket in buckets:
        lines.append(f"{fmt_time(bucket['start'])} - {fmt_time(bucket['end'])}")
        lines.append(" ".join(bucket["texts"]))

    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(buckets)} buckets to {args.output}")


if __name__ == "__main__":
    main()
