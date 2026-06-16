#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--language", default="zh")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--append", action="store_true")
    parser.add_argument("--progress-every", type=int, default=50)
    args = parser.parse_args()

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments_iter, _ = model.transcribe(
        str(args.audio),
        language=args.language,
        initial_prompt="以下是普通话中文播客转写，请使用简体中文输出，保留专有名词：可梦AI、OPC、模速空间。",
        vad_filter=True,
        beam_size=5,
        condition_on_previous_text=True,
        clip_timestamps=str(args.start),
    )

    mode = "a" if args.append else "w"
    count = 0
    with args.output.open(mode, encoding="utf-8") as jsonl:
        for segment in segments_iter:
            item = {
                "id": int(segment.id),
                "start": float(segment.start),
                "end": float(segment.end),
                "text": segment.text.strip(),
            }
            if not item["text"]:
                continue
            jsonl.write(json.dumps(item, ensure_ascii=False) + "\n")
            jsonl.flush()
            count += 1
            if count % args.progress_every == 0:
                print(
                    f"segments={count} end={item['end']:.1f}s text={item['text'][:30]}",
                    flush=True,
                )

    print(f"done segments={count}", flush=True)


if __name__ == "__main__":
    main()
