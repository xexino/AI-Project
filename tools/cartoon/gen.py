"""Generate the keyframe stills of a cartoon spec (factory/cartoons/<id>.json) with a free, local, open model.

Model: SDXL base 1.0 (CreativeML OpenRAIL++-M) + SDXL-Lightning 4-step LoRA (ByteDance, OpenRAIL++), CPU, bfloat16.
~40 s per 768x1344 image on a 4-core machine; no API, no account, EUR 0.

    python tools/cartoon/gen.py factory/cartoons/c001-music-box.json --out productions/c001-music-box/stills
    python tools/cartoon/gen.py SPEC --out DIR --shots 3,5,8 --seeds 3      # try 3 seeds per shot (files sNN_kK.png)

Prompt = scene + [char, if the shot shows the character] + style. SDXL-Lightning runs without guidance, so there is
no negative prompt: say what you want ("clean-shaven", "blank paper"). Keep each prompt under ~70 words (CLIP: 77 tokens).
Each image gets a provenance JSON next to it (model, licence, prompt, seed, steps, size, seconds).
"""
from __future__ import annotations

import argparse, json, time
from pathlib import Path

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
LORA = ("ByteDance/SDXL-Lightning", "sdxl_lightning_4step_lora.safetensors")
LICENSE = "SDXL 1.0: CreativeML OpenRAIL++-M; SDXL-Lightning: OpenRAIL++ (commercial use allowed, use-based restrictions)"
W, H, STEPS = 768, 1344, 4


IPA = ("h94/IP-Adapter", "sdxl_models", "ip-adapter-plus_sdxl_vit-h.safetensors")   # Apache-2.0


def load(with_ref: bool = False):
    import torch
    from diffusers import EulerDiscreteScheduler, StableDiffusionXLPipeline
    from huggingface_hub import hf_hub_download
    extra = {}
    if with_ref:   # IP-Adapter Plus (ViT-H image encoder) keeps the character on-model from one reference image
        from transformers import CLIPVisionModelWithProjection
        extra["image_encoder"] = CLIPVisionModelWithProjection.from_pretrained(IPA[0], subfolder="models/image_encoder", torch_dtype=torch.bfloat16)
    pipe = StableDiffusionXLPipeline.from_pretrained(BASE, torch_dtype=torch.bfloat16, variant="fp16", use_safetensors=True, **extra)
    if with_ref:
        pipe.load_ip_adapter(IPA[0], subfolder=IPA[1], weight_name=IPA[2])
    pipe.load_lora_weights(hf_hub_download(*LORA)); pipe.fuse_lora()
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    pipe.set_progress_bar_config(disable=True)
    return pipe


def prompt_for(spec: dict, shot: dict) -> str:
    # the action/scene first (CLIP weighs early tokens most), then who, then the look
    parts = [shot["scene"]] + ([spec["char"]] if shot.get("bram") or shot.get("char") else []) + [spec["style"]]
    return ", ".join(parts)


def main(argv=None) -> int:
    import torch
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--out", required=True)
    ap.add_argument("--shots", help="comma-separated 1-based shot numbers (default: all)")
    ap.add_argument("--seeds", type=int, default=1, help="variants per shot (seed, seed+1, ...)")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--ref-scale", type=float, default=None, help="override the spec's ref_scale (IP-Adapter strength)")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.spec).read_text())
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    want = {int(x) for x in a.shots.split(",")} if a.shots else None
    pipe = None
    from PIL import Image
    ref = None
    if spec.get("ref"):            # character reference sheet: regenerated from its prompt + seed (no media in git)
        rf = out / "ref.png"
        if not rf.exists():
            r = spec["ref"]; base = load(); t = time.time()
            base(f"{r['prompt']}, {r['style']}", num_inference_steps=STEPS, guidance_scale=0.0, width=W, height=H,
                 generator=torch.Generator().manual_seed(r["seed"])).images[0].save(rf)
            print(f"ref.png seed={r['seed']} {time.time() - t:.0f}s", flush=True); del base
        ref = Image.open(rf).convert("RGB")
    scale = a.ref_scale if a.ref_scale is not None else spec.get("ref_scale", 0.5)
    for n, shot in enumerate(spec["shots"], 1):
        if want and n not in want:
            continue
        for k in range(a.seeds):
            seed = shot["seed"] + k
            f = out / (f"s{n:02d}.png" if a.seeds == 1 else f"s{n:02d}_k{k}.png")
            if a.skip_existing and f.exists():
                continue
            pipe = pipe or load(with_ref=ref is not None)
            p = prompt_for(spec, shot); t = time.time()
            kw = {}
            if ref is not None:            # the reference steers only shots that show the character
                on = bool(shot.get("bram") or shot.get("char"))
                pipe.set_ip_adapter_scale(scale if on else 0.0); kw["ip_adapter_image"] = ref
            img = pipe(p, num_inference_steps=STEPS, guidance_scale=0.0, width=W, height=H,
                       generator=torch.Generator().manual_seed(seed), **kw).images[0]
            img.save(f)
            f.with_suffix(".json").write_text(json.dumps({"model": f"{BASE} + {LORA[0]}/{LORA[1]}", "license": LICENSE, "prompt": p,
                                                          "seed": seed, "ref": spec.get("ref"), "ref_scale": scale if ref is not None and (shot.get("bram") or shot.get("char")) else 0, "steps": STEPS, "size": [W, H], "seconds": round(time.time() - t, 1)}, indent=1))
            print(f"{f.name} seed={seed} {time.time() - t:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
