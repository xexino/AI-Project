# Talking-avatar generation

ODDLIGHT can render an audio-driven talking avatar from a portrait image and narration audio. The adapter uses [OpenTalker/SadTalker](https://github.com/OpenTalker/SadTalker), whose repository currently declares Apache-2.0. Review the licence and the terms for every downloaded checkpoint and optional face-enhancement model before commercial use.

## Why this is an optional backend

The core engine uses Python 3.12, while SadTalker's published setup instructions use a separate Python 3.8 environment and older PyTorch/CUDA packages. Keep those dependencies isolated; do not install them into the main engine environment. The GitHub-hosted factory runners are CPU-only and are not a practical place to run this model. Use a local NVIDIA GPU or a free GPU notebook when available. Free notebook GPU availability and quotas are not guaranteed.

## Install the backend

Follow the official SadTalker installation instructions and download its required checkpoints from the official project:
- Repository and install guide: https://github.com/OpenTalker/SadTalker
- CLI and model usage: https://github.com/OpenTalker/SadTalker/blob/main/README.md
- Best-practice options: https://github.com/OpenTalker/SadTalker/blob/main/docs/best_practice.md

Create a separate Python 3.8 environment for SadTalker, install its pinned dependencies, and download the checkpoints into the SadTalker checkout. Confirm that `inference.py` runs there before connecting it to ODDLIGHT.

## Generate a talking avatar

Use a portrait you own or have explicit permission to animate, and narration you own or are authorized to use. The portrait should show one real-looking face clearly, preferably front-facing and well lit.

```bash
python -m engine avatar \
  --image path/to/authorized_portrait.png \
  --audio productions/002-tunguska/work/narration.wav \
  --out productions/002-tunguska/delivery/avatar.mp4 \
  --sadtalker-home /path/to/SadTalker \
  --python /path/to/sadtalker-env/bin/python
```

The command normalizes audio to mono 16 kHz WAV, invokes SadTalker's still/full-image mode, copies the generated MP4 to the requested path, and writes a neighbouring JSON disclosure sidecar. This is exposed as an ODDLIGHT CLI command and writes into the same project delivery tree; it is currently a standalone optional render, not an automatic stage in `engine produce`. Add `--enhancer gfpgan` only if that optional model is installed. Add `--cpu` to force CPU inference (expect it to be very slow).

The output is a standalone talking-head clip. It is not yet a first-class scene stage in `engine produce`; it can be assembled with the normal FFmpeg/editing workflow after generation. Do not put face images, audio, model checkpoints, or generated personal data in Git.

## Free GPU option

A free Colab/Kaggle GPU notebook can run the open-source backend without a paid subscription, but free GPU access is quota-limited and may be unavailable. The engine adapter itself runs locally and can point at a SadTalker checkout on any machine with the required runtime.

## Safety and disclosure

Only animate a person with their permission (or use an original fictional avatar image). Do not use the output to impersonate someone, mislead viewers about a real person's statements, or bypass consent. The JSON sidecar marks the result as AI-generated; retain an appropriate on-video/platform disclosure when publishing.
