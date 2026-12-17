#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rm -rf build/worker
mkdir -p build/worker

python3 -m pip install pillow==12.2.0 \
  --platform manylinux2014_x86_64 \
  --only-binary=:all: \
  --python-version 3.12 \
  --implementation cp \
  --target build/worker \
  --quiet

cp src/worker/handler.py build/worker/
echo "Worker-Paket liegt in build/worker"
