#!/usr/bin/env bash
set -e

if ! docker info >/dev/null 2>&1; then
    echo "Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

echo "Building and starting LibStack containers…"
docker compose up --build -d

echo "Waiting for the app to become ready…"
attempts=0
until curl -s -o /dev/null -w '' http://localhost:8000/login 2>/dev/null; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 30 ]; then
        echo "App did not become ready in time. Check 'docker compose logs app' for details."
        exit 1
    fi
    sleep 2
done

echo "LibStack is running at http://localhost:8000"
open "http://localhost:8000" 2>/dev/null || xdg-open "http://localhost:8000" 2>/dev/null || true
