#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# Usage:
#   dj_house_export.sh <mode: 16x9|9x16> <input_video> [output_name] [optional_audio]
# Example (video + built-in audio):
#   dj_house_export.sh 9x16 ~/raw_cut.mp4 cMBZ6jJEzgE_fullbleed
# Example (silent master + external audio track):
#   dj_house_export.sh 16x9 ~/wolf_os/intro_work/out/DREAMS_OF_CHAOS_INTRO_253_smooth_silent.mp4 DOC_INTRO_MASTER ~/mastered_out/intro_score.wav

MODE="${1:-}"
IN_VID="${2:-}"
OUT_NAME="${3:-dj_export_$(date +%Y%m%d_%H%M%S)}"
EXT_AUDIO="${4:-}"
OUT_DIR="$HOME/mastered_out"
mkdir -p "$OUT_DIR"

if [[ -z "$MODE" || -z "$IN_VID" || ! -f "$IN_VID" ]]; then
  echo "Usage: $0 <16x9|9x16> <input_video> [output_name] [optional_audio]"
  exit 1
fi

# Dimensional Joker visual house grade (high contrast, subtle warmth, crisp edge)
GRADE="eq=contrast=1.08:brightness=-0.02:saturation=1.12,unsharp=5:5:0.75:3:3:0.0"

# Framing: full-bleed 16:9 (1920x1080) or full-bleed 9:16 (1080x1920) — zero black bars
if [[ "$MODE" == "16x9" ]]; then
  VF="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,${GRADE},format=yuv420p"
  OUT_FILE="${OUT_DIR}/${OUT_NAME}_16x9.mp4"
elif [[ "$MODE" == "9x16" ]]; then
  VF="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,${GRADE},format=yuv420p"
  OUT_FILE="${OUT_DIR}/${OUT_NAME}_9x16.mp4"
else
  echo "Error: mode must be 16x9 or 9x16"
  exit 1
fi

# Dimensional Joker audio house chain (30Hz clean sub, 65Hz punch, 3.2kHz vocal presence, -14 LUFS)
AF="highpass=f=30,equalizer=f=65:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=2.0,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,loudnorm=I=-14:TP=-1.5:LRA=11"

if [[ -n "$EXT_AUDIO" ]]; then
  if [[ ! -f "$EXT_AUDIO" ]]; then
    echo "Error: external audio not found: $EXT_AUDIO"
    exit 1
  fi
  echo "[DJ-EXPORT] Mode=$MODE | Silent master + external audio -> $OUT_FILE"
  ffmpeg -y -i "$IN_VID" -i "$EXT_AUDIO" \
    -map 0:v:0 -map 1:a:0 \
    -vf "$VF" \
    -af "$AF" \
    -c:v libx264 -preset medium -crf 18 -profile:v high -level 4.1 \
    -c:a aac -b:a 256k -ar 48000 \
    -shortest -movflags +faststart \
    "$OUT_FILE"
else
  HAS_AUDIO="$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_type -of csv=p=0 "$IN_VID" || true)"
  if [[ -n "$HAS_AUDIO" ]]; then
    echo "[DJ-EXPORT] Mode=$MODE | Muxed source (video + audio) -> $OUT_FILE"
    ffmpeg -y -i "$IN_VID" \
      -vf "$VF" \
      -af "$AF" \
      -c:v libx264 -preset medium -crf 18 -profile:v high -level 4.1 \
      -c:a aac -b:a 256k -ar 48000 \
      -movflags +faststart \
      "$OUT_FILE"
  else
    echo "[DJ-EXPORT] Mode=$MODE | Video-only source (no audio stream) -> $OUT_FILE"
    ffmpeg -y -i "$IN_VID" \
      -vf "$VF" \
      -an \
      -c:v libx264 -preset medium -crf 18 -profile:v high -level 4.1 \
      -movflags +faststart \
      "$OUT_FILE"
  fi
fi

echo "[DJ-EXPORT] DONE -> $OUT_FILE"
