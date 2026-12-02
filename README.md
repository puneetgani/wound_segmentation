# Wound segmentation agent

[![Python](https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)

A wound-image segmenter (Deepskin-style) plus a Google ADK agent that can assess a wound image interactively.

## Overview

`wound_segmenter/` implements a `WoundSegmenter` API over a Deepskin-inspired pipeline. `app.py` starts a wound-assessment ADK agent (`agents/wound_assessment_agent.py`) with tools for segmentation, classification, healing assessment, and patient-data lookup. Checkpoints, example images, notebooks, and any local database dumps are excluded from this repository.

Segmentation code is adapted from the Deepskin project; credit that original work if you reuse or cite this repo.

## Features

- `WoundSegmenter` for wound / skin segmentation on a still image
- Interactive ADK agent in `app.py`, with tools under `agents/tools/`
- Optional Postgres settings via `WOUND_DB_*` environment variables (defaults assume a local Postgres database named `wound_assessment`, user `postgres`)
- `example.py` shows a scripted call to `WoundSegmenter` (edit the image path before running)

## Tech stack

Python, Google ADK / Gemini (`google-generativeai`), `python-dotenv`, and the Deepskin-style stack in `wound_segmenter/`. Optional Postgres for a wound database.

## Project structure

```
.
├── app.py                   # ADK agent entry point
├── example.py               # Scripted WoundSegmenter example
├── config.py                # Env-driven API key and DB settings
├── requirements.txt
├── agents/                  # Wound assessment agent and tools
└── wound_segmenter/         # WoundSegmenter library
```

Checkpoints, example images, database files, and notebooks are not committed.

## Setup

**Prerequisites:** Python 3 and a Google AI / Gemini API key. If you use the optional database, have Postgres available.

```bash
git clone https://github.com/puneetgani/wound_segmentation.git
cd wound_segmentation
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` (do not commit it):

```bash
GOOGLE_API_KEY=your_google_api_key_here

# Optional database (defaults assume local Postgres, database wound_assessment, user postgres):
# WOUND_DB_HOST=localhost
# WOUND_DB_PORT=5432
# WOUND_DB_NAME=wound_assessment
# WOUND_DB_USER=postgres
# WOUND_DB_PASSWORD=
```

You will also need the model checkpoints expected by `WoundSegmenter`; they are not in this repo. Point `example.py` at an image on your machine — do not commit local absolute paths.

## Usage

```bash
python app.py
# or, after editing the image path:
python example.py
```

## Data & models

Checkpoints, example images, notebooks, and database contents are **not** included. Supply your own weights and images.

## Disclaimer

This project is for education and research only. It is **not** a medical device and is **not for clinical use**. Do not use it to diagnose or treat wounds or any other condition.


Created by [Puneet Gani](https://github.com/puneetgani).
