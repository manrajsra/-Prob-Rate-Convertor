# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-page Streamlit app for cost-effectiveness analysis (CEA). Users input an event probability or hazard rate for one time period and instantly get the equivalent probability for any other cycle length (e.g. annual probability → 3-month cycle probability). Assumes a constant hazard rate throughout.

## Running locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploying to the web (free)

1. Push to a public GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect the repo.
3. Set **Main file path** to `app.py`. No other config needed.

## Core math

All conversions go through the instantaneous (annual) hazard rate `r`:

- Probability → rate: `r = -ln(1 − p) / t`
- Rate → probability: `p = 1 − exp(−r × t)`
- One-step: `p_out = 1 − (1 − p_in)^(t_out / t_in)`

`t` values are always in **years** internally. The `PERIODS` dict in `app.py` maps display labels to year fractions.

## Architecture

Everything lives in `app.py` — there is no backend, no database, and no separate module. Keep it that way unless the feature genuinely requires splitting.
