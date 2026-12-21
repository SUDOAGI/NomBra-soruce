#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if [ -x "./NomBra" ]; then exec ./NomBra "$@"; fi
exec python3 main.py "$@"
