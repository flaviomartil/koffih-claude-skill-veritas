#!/bin/sh
# Attend la fin du telechargement de l'archive LEGI, puis extrait les codes.
while [ -n "$(pgrep -f 'curl -sL -C - -o corpus/brut/legi' | grep -v "^$$\$")" ]; do sleep 30; done
exec python3 -I "$(dirname "$0")/legi.py"
