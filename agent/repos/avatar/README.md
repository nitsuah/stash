---
up: "[[repos/avatar]]"
title: "avatar · README"
source: https://github.com/nitsuah/avatar/blob/main/README.md
kind: repo-doc
repo: avatar
---

# avatar

> 🧭 **avatar** · [Features](./docs/FEATURES.md) · [Roadmap](./docs/ROADMAP.md) · [Tasks](./docs/TASKS.md) · [Changelog](./docs/CHANGELOG.md) · [Metrics](./docs/METRICS.md) <!-- nav -->

[![CI](https://github.com/nitsuah/avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/nitsuah/avatar/actions)

Uses Google Colab & Jupyter notebook to create a personalized AI avatar by fine-tuning Stable Diffusion v1-5 with DreamBooth on a small set of user-provided photos. The trained model produces new images of the subject in arbitrary styles and settings.

## Development

All checks run via Docker — no local Python required.

**Run tests (25 unit tests):**
```bash
docker compose -f config/docker-compose.yml --profile test run --rm test
```

**Start the Jupyter notebook server:**
```bash
docker compose -f config/docker-compose.yml up notebook
```
Open `http://localhost:8888/`. Set `JUPYTER_TOKEN` in `.env` for auth, or leave empty to disable locally.

**Pre-commit hooks** (lint/format on commit, tests on push):
```bash
pip install pre-commit && pre-commit install && pre-commit install --hook-type pre-push
```

**Install dependencies (for local development outside Docker):**

```bash
pip install -r config/requirements.txt
```

Reproducible installs use `pip install --require-hashes -r config/requirements.lock`. To regenerate it, first run `pip install pip==25.0.1 pip-tools==7.5.0` (the versions CI uses), then `pip-compile --generate-hashes --allow-unsafe --strip-extras --output-file=config/requirements.lock config/requirements.txt`.

**Install the optional inference stack** (PyTorch, Diffusers, Transformers and checkpoint support):

```bash
pip install -r config/requirements-inference.txt
```

This optional file includes the base requirements and Gradio for the web UI (python -m avatar.gradio_ui <model_path>, which binds to 127.0.0.1 unless --host is given). For GPU-specific PyTorch builds, use the install command recommended by the [PyTorch selector](https://pytorch.org/get-started/locally/) before installing the remaining inference packages. The inference API uses the upstream Diffusers `StableDiffusionPipeline.from_single_file` API for `.ckpt` checkpoints. By default `load_pipeline` uses a `DDIMScheduler` for diffusers model folders and uses the scheduler selected by `from_single_file` for `.ckpt` checkpoints; pass `scheduler=` (any Diffusers scheduler instance) to override it for either format. The training notebook's forked Diffusers environment is separate.

> **Python version note:** Python 3.12 is used consistently across the Docker image, CI pipeline, and `pyproject.toml` lint/format targets. Use Python 3.12 for local development outside Docker.

### Notes

- The notebook container runs as a non-root user and does not use `--allow-root`.
- A healthcheck is configured to ensure the notebook endpoint is responsive.

## Prerequisites

- **GPU required** for DreamBooth training. Google Colab may provide a free GPU runtime; GPU type and quota vary — use the Colab link below.
- 4-5 GB of free space on Google Drive
- [Copy Colab file to your Google Drive](https://colab.research.google.com/github/nitsuah/avatar/blob/main/notebooks/DreamBooth_Stable_Diffusion.ipynb)
- [Register or Login at HuggingFace.co](https://huggingface.co/login)
- A HuggingFace account is only needed for uploads or gated models; `runwayml/stable-diffusion-v1-5` is public and ungated

## How It Works

This project uses **DreamBooth**, a few-shot fine-tuning technique that personalizes a pre-trained text-to-image diffusion model. You supply 3–10 photos; DreamBooth trains the model to associate a unique identifier and class name with your appearance (e.g., instance identifier `nitsuah` and class name `man`, passed as separate parameters). After training you can generate the subject in any style described by a text prompt.

Key training settings:
- Base model: `runwayml/stable-diffusion-v1-5`
- VAE: `stabilityai/sd-vae-ft-mse`
- Mixed precision: `fp16`
- Optimizer: 8-bit Adam (memory-efficient)
- Text encoder training: enabled
- Prior preservation: enabled (50 class images)
- Recommended training steps: 100 per image + 100 base (e.g., 700 steps for 6 images)

## Procedures

- Step 0: Connect to a virtual machine and Google Drive
- Step 1: Install Requirements
- Step 2: [Create HuggingFace access token](https://huggingface.co/settings/tokens)
- Step 3: Install xformers for memory-efficient attention. If the precompiled wheels fail, build from source (ETA: ~40 min): `pip install git+https://github.com/facebookresearch/xformers@4c06c79#egg=xformers`
- Step 4: Configure your model (set `MODEL_NAME` to `runwayml/stable-diffusion-v1-5`)
- Step 5: Configure the training resources
- Step 5.5: Tell Stable Diffusion what you're training for (set your unique token and class name)
- Step 6: Upload your photos (3–10 images recommended)
- Step 7.1: Change `max_train_steps` (MAX: 2000; recommended: 100 × number of images + 100)
- Step 7.2: Update `save_sample_prompt` — use a descriptive prompt such as `Photo of NITSUAH MAN, highly detailed, 8k, uhd, studio lighting, beautiful`
- Step 7.3: Set prior preservation weights (run without changes on first pass)
- Step 7.4: Generate test images to preview results
- Step 8: Convert weights to CKPT format
- Step 9: Inference — generate images from the trained model
- Step 10: Generate images with custom prompts
- Step 11: Upload your trained model to HuggingFace

## Reproduce the training command locally

The notebook's `accelerate launch train_dreambooth.py` command is produced by `avatar.utils.build_training_command`; print the equivalent command locally with:

```python
from avatar.utils import create_concepts_list, save_concepts_json, build_training_command

concepts = create_concepts_list("nitsuah", "man", base_data_dir="data")
save_concepts_json(concepts, "concepts_list.json")
print(build_training_command(
    "runwayml/stable-diffusion-v1-5",
    "out",
    "concepts_list.json",
    700,
    "photo of nitsuah man",
))
```

Optional arguments are `resolution` (512), `train_batch_size` (1), and `learning_rate` (1e-6).

## Community Standards

Shared community policies are centralized in https://github.com/nitsuah/.github:
- Contributing: https://github.com/nitsuah/.github/blob/main/CONTRIBUTING.md
- Code of Conduct: https://github.com/nitsuah/.github/blob/main/CODE_OF_CONDUCT.md
- Security: https://github.com/nitsuah/.github/blob/main/SECURITY.md

<!-- docs-index:start -->

## Docs Index

Every committed Markdown doc in this repo (other than this README, `.github/` and `templates/`), the same set mirrored into the Obsidian vault, so none of them is orphaned.

**`docs/`**

- [Changelog](./docs/CHANGELOG.md) — `docs/CHANGELOG.md`
- [Features](./docs/FEATURES.md) — `docs/FEATURES.md`
- [Metrics](./docs/METRICS.md) — `docs/METRICS.md`
- [Roadmap](./docs/ROADMAP.md) — `docs/ROADMAP.md`
- [Tasks](./docs/TASKS.md) — `docs/TASKS.md`

**`avatar/`**

- [Avatar Utils - Testing Jupyter Notebooks](./avatar/README.md) — `avatar/README.md`

<!-- docs-index:end -->
