#!/bin/sh
# Check the full index so this gate also works in a clean CI checkout.
set -eu
cd "$(git rev-parse --show-toplevel)"
tracked=$(git ls-files --cached -- ':(glob)**/.env' ':(glob)**/.env.*' ':(exclude,glob)**/.env.example')
if [ -n "$tracked" ]; then
  printf 'Remove local environment files from the index before sharing:\n%s\n' "$tracked" >&2
  exit 2
fi
git diff --cached --check >&2 || exit 2
