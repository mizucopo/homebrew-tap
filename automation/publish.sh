#!/usr/bin/env bash
# Only run in the disposable GitHub Actions checkout, never a developer worktree.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${GITHUB_REPOSITORY:-}" == mizucopo/homebrew-tap ]]
[[ "${GITHUB_REF:-}" == refs/heads/main ]]

kind="${1:-casks}"
case "$kind" in
  casks)
    directory=Casks
    updater=update_casks
    baseline="$(git rev-parse HEAD)"
    ;;
  formulae)
    directory=Formula
    updater=update_formulae
    [[ "${VERIFIED_FORMULA_DIFF:-}" =~ ^[0-9a-f]{40}$ && "${VERIFIED_FORMULA_BASE:-}" =~ ^[0-9a-f]{40}$ &&
       "${VERIFIED_FORMULA_RELEASES:-}" =~ ^[0-9a-f]{64}$ ]]
    baseline="$VERIFIED_FORMULA_BASE"
    ;;
  *) echo 'Expected casks or formulae.' >&2; exit 1 ;;
esac

for attempt in 1 2 3 4 5; do
  git fetch --no-tags origin main
  remote="$(git rev-parse origin/main)"
  # A concurrent code/configuration change needs a new workflow run and review.
  if ! git diff --quiet "$baseline" "$remote" -- automation .github; then
    echo '::error::Automation changed during this run. Rerun on the new main commit.'
    exit 1
  fi
  git reset --hard "$remote"
  python3 -m unittest discover -s automation/tests -v
  if [[ "$kind" == formulae ]]; then
    python3 -m "automation.$updater" --expect-fingerprint "$VERIFIED_FORMULA_RELEASES"
  else
    python3 -m "automation.$updater"
  fi
  git diff --check
  if [[ "$kind" == formulae ]] && ! git diff --quiet; then
    actual_diff="$(git diff --binary --full-index -- Formula | git hash-object --stdin)"
    if [[ "$actual_diff" != "$VERIFIED_FORMULA_DIFF" ]]; then
      echo '::error::The Formula changes differ from the tested candidate. Rerun from the latest main.'
      exit 1
    fi
  fi
  python3 - "$directory" <<'PY'
import subprocess
import sys
from pathlib import Path

directory = sys.argv[1]
if directory == "Formula":
    from automation.update_formulae import load_formulae
    packages = load_formulae(Path.cwd())
else:
    from automation.update_casks import load_apps
    packages = load_apps(Path.cwd())
allowed = {f"{directory}/{package['token']}.rb" for package in packages}
changed = set(subprocess.check_output(["git", "diff", "--name-only"], text=True).splitlines())
if not changed <= allowed:
    raise SystemExit("Refusing to publish changes outside registered packages")
for path in sorted(changed):
    subprocess.run(["git", "add", "--", path], check=True)
PY
  if git diff --cached --quiet; then
    echo "All registered $kind are current."
    exit 0
  fi
  git -c user.name='github-actions[bot]' \
      -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
      commit -m "chore: update verified release $kind"
  if git push origin HEAD:refs/heads/main; then
    exit 0
  fi
  git fetch --no-tags origin main
  if [[ "$(git rev-parse origin/main)" == "$remote" ]]; then
    echo '::error::Push failed without a concurrent main update. Check permissions/rules; do not bypass them.'
    exit 1
  fi
  sleep "$attempt"
done
echo '::error::Main kept changing. Rerun the updater; no force push was attempted.'
exit 1
