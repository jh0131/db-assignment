#!/bin/bash

uv run gunicorn \
    api:app \
    --workers=3 \
    --threads=1 \
    --bind=0.0.0.0:8000 \
    --proxy-allow-from='*' \
    --forwarded-allow-ips='*' \
    --keep-alive=128 \
    --backlog=8192 \
    --reuse-port \
    1>> /shared/logfiles/gunicorn.api.access.log \
    2>> /shared/logfiles/gunicorn.api.error.log
