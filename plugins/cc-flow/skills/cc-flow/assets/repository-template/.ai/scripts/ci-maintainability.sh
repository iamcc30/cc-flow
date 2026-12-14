#!/bin/sh
# Repository-local, read-only entry for GitHub Actions, Codeup Flow and Gitee Go.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=${CI_HEAD_SHA:-${GITHUB_SHA:-${CI_COMMIT_SHA:-HEAD}}}
base=${CI_BASE_SHA:-${CI_COMMIT_BEFORE_SHA:-}}
target=$(git rev-parse --verify --end-of-options "$target^{commit}")

case "$base" in
  0000000000000000000000000000000000000000)
    echo "Initial push: reporting an inventory, not attributing existing debt to this change."
    set -- --inventory
    ;;
  "")
    if parent=$(git rev-parse --verify --quiet "$target^1"); then
      echo "No event baseline supplied: comparing with first parent $parent."
      set -- --base "$parent"
    elif git cat-file -p "$target" | sed -n '1,/^$/p' | grep -q '^parent '; then
      echo "Missing parent history. Fetch the comparison base before scanning." >&2
      exit 2
    else
      echo "Root commit: reporting an inventory."
      set -- --inventory
    fi
    ;;
  *)
    base=$(git rev-parse --verify --end-of-options "$base^{commit}")
    set -- --base "$base"
    ;;
esac

uv run --no-project --script "$script_dir/ai-maintainability.py" "$@" --target "$target" --top 30
