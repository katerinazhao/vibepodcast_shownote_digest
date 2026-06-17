# VibePodcast Shownote Digest

VibePodcast Shownote Digest is a Codex skill for turning local podcast audio into concise timestamped show notes. It is designed for Chinese podcast publishing workflows where a full transcript is too long, and the desired output is a key-information digest of about 6,000 Chinese characters.

## What It Does

- Transcribes local audio/video files with local Whisper/faster-whisper.
- Keeps the raw transcript as an intermediate `segments.jsonl` file.
- Buckets transcript segments into 5-minute or 10-minute windows.
- Guides an LLM to extract high-signal points instead of producing a full verbatim transcript.
- Produces Markdown with timestamp lines and concise summaries.

## Folder Contents

```text
vibepodcast_shownote_digest/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
└── scripts/
    ├── bucket_transcript.py
    └── transcribe_segments_only.py
```

## Requirements

- Python 3.10+
- `faster-whisper` for local transcription
- A local Whisper model path or model name supported by `faster-whisper`
- Codex or another LLM agent to run the skill instructions and generate the final digest

Install the transcription dependency in your own environment:

```bash
pip install faster-whisper
```

## Basic Usage

1. Transcribe audio into JSONL segments:

```bash
python scripts/transcribe_segments_only.py episode.mp3 \
  --model /path/to/faster-whisper-model \
  --language zh \
  --output episode.segments.jsonl
```

2. Bucket transcript segments into 5-minute windows:

```bash
python scripts/bucket_transcript.py episode.segments.jsonl episode.5min.md --minutes 5
```

3. Ask Codex to use this skill to generate a final digest:

```text
Use $vibepodcast_shownote_digest to turn episode.mp3 into a 6000-character Chinese timestamped keynote digest.
```

The expected final output format is:

```text
# Episode Keynote Digest
00:00:00 - 00:05:00
Concise paragraph with key points.
00:05:00 - 00:10:00
Concise paragraph with key points.
```

## Output Rules

- Use one `#` title only.
- Do not use `##` or `###`.
- Do not include blank lines.
- Do not include decimal timestamps.
- Do not include placeholder text such as `[无实质内容，已省略]`.
- Do not commit raw audio, transcript JSONL, or generated show-note files unless they are intentionally public examples.

## Recommended Workflow

For a 60-120 minute episode:

1. Transcribe locally to `segments.jsonl`.
2. Bucket into 5-minute windows.
3. Extract the key claims, examples, methods, numbers, named entities, resources, and Q&A direction from each bucket.
4. Compress the final Markdown to about 5,500-6,500 Chinese characters.
5. Validate with:

```bash
wc -m output.md
rg -n '^$|^##|^###|\[[^]]*无实质内容[^]]*\]|[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]' output.md || true
```

---

# 小宇宙播客Shownotes Skill

VibePodcast Shownote Digest 是一个 Codex skill，用于把本地播客音频整理成带时间戳的精简 shownotes。它适合中文播客发布场景：不需要完整逐字稿，而是需要约 6000 字的关键信息摘要。

## 它能做什么

- 使用本地 Whisper/faster-whisper 转写音频或视频。
- 只把原始转写保留为中间文件 `segments.jsonl`。
- 按 5 分钟或 10 分钟聚合转写内容。
- 引导大模型抽取高信息密度内容，而不是生成完整逐字稿。
- 输出带时间戳的 Markdown 摘要。

## 目录结构

```text
vibepodcast_shownote_digest/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
└── scripts/
    ├── bucket_transcript.py
    └── transcribe_segments_only.py
```

## 环境要求

- Python 3.10+
- 用于本地转写的 `faster-whisper`
- 本地 Whisper 模型路径，或 `faster-whisper` 支持的模型名
- Codex 或其他大模型 Agent，用来执行 skill 中的摘要生成流程

安装依赖：

```bash
pip install faster-whisper
```

## 基础用法

1. 把音频转写成 JSONL 分段：

```bash
python scripts/transcribe_segments_only.py episode.mp3 \
  --model /path/to/faster-whisper-model \
  --language zh \
  --output episode.segments.jsonl
```

2. 按 5 分钟聚合转写内容：

```bash
python scripts/bucket_transcript.py episode.segments.jsonl episode.5min.md --minutes 5
```

3. 让 Codex 使用本 skill 生成最终摘要：

```text
Use $vibepodcast_shownote_digest to turn episode.mp3 into a 6000-character Chinese timestamped keynote digest.
```

最终输出格式示例：

```text
# 第 X 期关键摘要
00:00:00 - 00:05:00
这一时间段的关键信息摘要。
00:05:00 - 00:10:00
这一时间段的关键信息摘要。
```

## 输出规则

- 只使用一个 `#` 标题。
- 不使用 `##` 或 `###`。
- 不保留空行。
- 时间戳不要小数秒。
- 不出现 `[无实质内容，已省略]` 这类占位文本。
- 不要把原始音频、JSONL 转写稿或生成的 shownotes 误提交到仓库，除非它们是你明确要公开的示例。

## 推荐流程

对于 60-120 分钟的播客：

1. 本地转写成 `segments.jsonl`。
2. 按 5 分钟聚合。
3. 从每段里抽取核心观点、案例、方法、数字、人物/品牌/工具、资源和问答方向。
4. 把最终 Markdown 压缩到约 5500-6500 个中文字符。
5. 用下面命令检查：

```bash
wc -m output.md
rg -n '^$|^##|^###|\[[^]]*无实质内容[^]]*\]|[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]' output.md || true
```
