#!/bin/bash
# Azure App Service startup script

echo "Starting Lyrics App..."
gunicorn --bind=0.0.0.0:8000 --timeout 600 lyrics_app:app
