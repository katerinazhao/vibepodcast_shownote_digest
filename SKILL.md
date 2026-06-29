---
name: vibepodcast_shownote_digest
description: Convert local podcast/audio files such as MP3/MP4/M4A into a concise Chinese timestamped key-information digest for publishing. Use when Codex needs to transcribe audio locally, avoid full verbatim transcripts, extract key points every 5 or 10 minutes, clean ASR errors and proper nouns, keep each 5-minute summary around 200-300 Chinese characters, and optionally upload the final Markdown to a Feishu/Lark document.
---

# VibePodcast Shownote Digest

## Goal

Produce a publishable Markdown digest from a local audio/video file:

- Default final length: depends on episode duration; for 5-minute buckets, keep each bucket paragraph around 200-300 Chinese characters, preferably near 200.
- Default interval: 5 minutes. Use 10 minutes for very long episodes or when the user asks.
- Output format: one timestamp line followed by one concise key-information paragraph, with no blank lines.
- Do not generate a full cleaned transcript unless the user explicitly asks for one.
- If Feishu/Lark document tools or authenticated `lark-cli` are available, upload/import the final Markdown as a Feishu document unless the user asks to keep it local only.

## Workflow

1. Locate the media file and choose output names in the same folder.
   - For `第三期.mp3`, prefer `第三期.关键摘要.md`.
   - Keep temporary files in a hidden working directory such as `.podcast_digest_work/`.

2. Transcribe locally into timestamped segments.
   - Prefer an existing local transcription script if present in the folder.
   - Otherwise use local Whisper/faster-whisper if available.
   - Keep the ASR output as an intermediate artifact only, for example `segments.jsonl` or `raw_segments.md`.
   - Do not upload private audio to cloud services unless the user explicitly asks.

3. Aggregate segments into time buckets.
   - Default bucket size: 5 minutes.
   - Use `scripts/bucket_transcript.py` to convert JSONL or Markdown timestamp segments into bucketed Markdown.
   - Bucket timestamp format must be integer seconds: `HH:MM:SS - HH:MM:SS`.

4. Use an LLM to extract key information from each bucket.
   - Preserve only high-signal content: topic shifts, claims, conclusions, numeric facts, examples, named entities, methods, tools, resources, offers, Q&A.
   - Remove greetings, connection checks, filler, repeated acknowledgements, repeated reminders, and long anecdotal detail unless needed for the point.
   - Correct obvious ASR mistakes and known proper nouns, but do not invent facts.
   - For this OPC podcast context, preserve/correct: `可梦AI`, `可梦AI公众号`, `可梦AI超级个体社区`, `赵迪`, `生姜`, `赫子`, `模速空间`, `阶跃星辰`, `金牛云`.

5. Control final length.
   - For 5-minute buckets, each bucket should usually be 200-300 Chinese characters, preferably around 200.
   - Target total length is `number_of_buckets * 200-300` Chinese characters unless the user gives another limit.
   - If over budget, compress by removing secondary examples and repeated reasoning before deleting timestamp sections.

6. Final Markdown requirements.
   - Start with one `#` title only.
   - No `##` or `###` headings.
   - No blank lines.
   - No placeholder text such as `[无实质内容，已省略]`.
   - No decimal timestamps.
   - Do not include raw transcript chunks.

7. Upload to Feishu/Lark document when possible.
   - If a Feishu/Lark document import tool is available, import the final Markdown into a new Feishu document, preserving the local Markdown file.
   - Prefer a document title that matches the output file stem, for example `第六期关键摘要` or `6月29日关键摘要`.
   - If upload fails because authentication, permissions, or tools are unavailable, do not block local delivery; report the failure reason and the local Markdown path.

## Recommended LLM Prompt

Use this prompt when converting bucketed text into the final digest:

```text
请把下面这批播客转写内容整理成“时间轴关键信息摘要”，不是逐字稿。

要求：
- 保留每个时间段，格式为 HH:MM:SS - HH:MM:SS。
- 每个 5 分钟时间段输出 1 段中文，约 200-300 字，优先接近 200 字；如果信息很少可更短。
- 总体目标按时间段数量计算：每段约 200-300 字，避免写成逐字稿或长篇复述。
- 提取观点、结论、方法、案例、数字、产品/品牌/人名、问答方向。
- 删除寒暄、连线测试、口癖、重复确认、重复提醒、过细枝节。
- 修正常见 ASR 错字和专有名词，但不要编造。
- 不要空行，不要二级/三级标题，不要占位文本。
```

## Validation

Before finishing, run checks equivalent to:

```bash
wc -m output.md
rg -n '^$|^##|^###|\\[[^]]*无实质内容[^]]*\\]|[0-9]{2}:[0-9]{2}:[0-9]{2}\\.[0-9]' output.md || true
sed -n '1,30p' output.md
```

For 5-minute bucket output, also spot-check paragraph lengths and revise obvious outliers below ~150 or above ~320 Chinese characters unless the bucket has unusually little or unusually dense content.

Confirm in the final response:

- output path,
- final character count,
- bucket interval used,
- whether any requested proper nouns were fixed,
- Feishu/Lark document URL or token if upload succeeded; otherwise why upload was skipped or failed.
