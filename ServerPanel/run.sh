#!/bin/sh
uv run uvicorn main:app --reload --log-level info --port 63453 --host 0.0.0.0
