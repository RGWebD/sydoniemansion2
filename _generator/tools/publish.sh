#!/usr/bin/env bash
# publish.sh: push the demo to RGWebD/<REPO> on GitHub Pages, verify live, back up to the bot store.
#
# Fast flow (Pages' first deploy is the slow part, so start it early):
#   bash tools/publish.sh --early            # right after facts.py REPO is set (step 0/1): creates RGWebD/<REPO>,
#                                            # pushes a noindex placeholder (or ./site if already built), turns on Pages.
#                                            # Returns as soon as it's pushed; Pages builds while you work.
#   bash tools/publish.sh "Demo: <Business>" # final: pushes ./site as an update, waits for the Pages build of THIS commit
#                                            # via the GitHub API, checks every page returns 200, backs up the generator.
# Other modes:
#   bash tools/publish.sh --check            # only re-run the live check for the last pushed commit (no push)
#   bash tools/publish.sh --dry-run [early|final|"msg"]   # print what would happen; creates, pushes and writes nothing
#
# Never overwrites an existing repo: if RGWebD/<REPO> exists and isn't ours (no .rgwebd-demo marker), it stops.
# A slow Pages build is never treated as a failure: after ~10 min it reports "still building" and exits 0 (rerun --check later).
set -euo pipefail
OWNER=RGWebD
REPO=$(python3 -c "import facts;print(facts.REPO)"); STORE=${STORE:-/cursor/stores/store-aad22d64-2db5-4c6d-adc6-a6762cc3c737}
URL="https://rgwebd.github.io/$REPO/"
MAX_WAIT=${MAX_WAIT:-600}      # seconds to wait for the Pages build + live check
DRY=0; MODE=final; MSG="update"
for a in "$@"; do
  case "$a" in
    --dry-run|-n) DRY=1 ;;
    --early|early) MODE=early ;;
    --check|check) MODE=check ;;
    final) MODE=final ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) MSG="$a" ;;
  esac
done
say(){ echo "[publish $(date +%H:%M:%S)] $*"; }
run(){ if [ $DRY = 1 ]; then echo "  DRY-RUN would: $*"; else "$@"; fi; }

# ---------- repo / deploy dir ----------
repo_state(){  # prints: missing | ours | foreign
  if ! gh repo view "$OWNER/$REPO" >/dev/null 2>&1; then echo missing
  elif gh api "repos/$OWNER/$REPO/contents/.rgwebd-demo" >/dev/null 2>&1; then echo ours
  elif [ -z "$(gh api "repos/$OWNER/$REPO/commits" --jq '.[0].sha' 2>/dev/null)" ]; then echo ours   # empty repo, nothing to overwrite
  else echo foreign; fi
}
prepare_repo(){
  [ -d deploy/.git ] && return 0
  local st; st=$(repo_state)
  case "$st" in
    foreign) echo "STOP: $OWNER/$REPO already exists and is not this demo. Pick another REPO name in facts.py (e.g. ${REPO}2)."; exit 1 ;;
    ours)    say "$OWNER/$REPO exists and is this demo; cloning"
             if [ $DRY = 1 ]; then echo "  DRY-RUN would: git clone https://github.com/$OWNER/$REPO.git deploy"; else git clone -q "https://github.com/$OWNER/$REPO.git" deploy; fi ;;
    missing) say "$OWNER/$REPO does not exist yet; creating it (public)"
             run gh repo create "$OWNER/$REPO" --public -d "Website design preview by RGWebD"
             if [ $DRY = 0 ]; then mkdir -p deploy; git -C deploy init -q -b main; git -C deploy remote add origin "https://github.com/$OWNER/$REPO.git"; fi ;;
  esac
}
enable_pages(){
  if gh api "repos/$OWNER/$REPO/pages" >/dev/null 2>&1; then say "GitHub Pages already on"; return 0; fi
  run gh api -X POST "repos/$OWNER/$REPO/pages" -f "source[branch]=main" -f "source[path]=/"
  [ $DRY = 1 ] || say "GitHub Pages turned on (main, /)"
}
commit_push(){  # $1 = message
  if [ $DRY = 1 ]; then echo "  DRY-RUN would: git add -A && commit \"$1\" && git push origin HEAD:main"; return 0; fi
  git -C deploy add -A
  if git -C deploy diff --cached --quiet && git -C deploy rev-parse -q --verify HEAD >/dev/null; then say "nothing changed since last push"; return 0; fi
  git -C deploy -c user.name=RGWebD -c user.email=RGWebD@users.noreply.github.com commit -qm "$1"
  git -C deploy push -q -u origin HEAD:main
  say "pushed $(git -C deploy rev-parse --short HEAD) \"$1\""
}
placeholder(){
  printf '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><title>Design preview by RGWebD</title></head><body><p>Design preview by RGWebD. Coming soon.</p></body></html>\n' > deploy/index.html
  touch deploy/.nojekyll deploy/.rgwebd-demo
}

# ---------- live check ----------
pages_list(){ if ls site/*.html >/dev/null 2>&1; then (cd site && ls *.html); else echo index.html; fi; }
check_pages_200(){  # every html page must return 200; returns 1 otherwise
  local bad=0 code p u
  for p in $(pages_list); do
    u="$URL"; [ "$p" = index.html ] || u="$URL$p"
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$u?v=$RANDOM$RANDOM" || echo 000)
    if [ "$code" != 200 ]; then bad=1; echo "  $code $u"; fi
  done
  [ $bad = 0 ] && say "all pages return 200: $(pages_list | tr '\n' ' ')"
  return $bad
}
wait_live(){  # $1 = full sha we expect Pages to serve
  local want=$1 t0=$SECONDS st="" commit="" err="" last="" info
  say "waiting for GitHub Pages to build ${want:0:7} (up to $((MAX_WAIT/60)) min; a slow build is not a failure)"
  while [ $((SECONDS - t0)) -lt "$MAX_WAIT" ]; do
    info=$(gh api "repos/$OWNER/$REPO/pages/builds/latest" --jq '[.status, .commit, (.error.message // "")] | @tsv' 2>/dev/null || printf 'none\t\t')
    IFS=$'\t' read -r st commit err <<<"$info"
    if [ "$st|$commit" != "$last" ]; then say "Pages build status: ${st:-none}${commit:+ (commit ${commit:0:7})}${err:+ error: $err}"; last="$st|$commit"; fi
    if [ "$commit" = "$want" ] && [ "$st" = errored ]; then echo "PAGES BUILD ERRORED for ${want:0:7}: ${err:-see https://github.com/$OWNER/$REPO/deployments}"; return 2; fi
    if [ "$commit" = "$want" ] && [ "$st" = built ]; then
      say "Pages reports built for ${want:0:7} after $((SECONDS - t0))s; checking the live pages"
      local t1=$SECONDS
      while :; do
        if check_pages_200; then say "LIVE $URL (${want:0:7})"; return 0; fi
        { [ $((SECONDS - t1)) -ge 120 ] || [ $((SECONDS - t0)) -ge "$MAX_WAIT" ]; } && break
        sleep 6
      done
      echo "Pages built ${want:0:7} but not every page returned 200 yet. Check $URL by hand."; return 0
    fi
    sleep 8
  done
  echo "STILL BUILDING after $((SECONDS - t0))s (last status: ${st:-none}). Not a failure: rerun 'bash tools/publish.sh --check' in a few minutes, or open $URL."
  return 0
}
backup(){
  [ $DRY = 1 ] && { echo "  DRY-RUN would: tar generator backup to $STORE/$REPO-generator-$(date +%F).tgz"; return 0; }
  mkdir -p "$STORE" && tar czf "$STORE/$REPO-generator-$(date +%F).tgz" --exclude=deploy --exclude=site --exclude=qa --exclude=raw --exclude=research --exclude=./research . && say "backup $STORE/$REPO-generator-$(date +%F).tgz"
}

# ---------- modes ----------
case "$MODE" in
  early)
    prepare_repo
    [ $DRY = 0 ] && mkdir -p deploy
    if [ -f site/index.html ]; then
      say "early: ./site exists, pushing the first build"
      if [ $DRY = 0 ]; then find deploy -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; cp -a site/. deploy/; touch deploy/.nojekyll deploy/.rgwebd-demo; fi
    else
      say "early: no ./site yet, pushing a noindex placeholder so Pages does its first deploy now"
      [ $DRY = 0 ] && placeholder
    fi
    commit_push "Early: start GitHub Pages for $REPO"
    enable_pages
    [ $DRY = 1 ] || say "early done. Pages is building in the background at $URL while you build. Final: bash tools/publish.sh \"Demo: <Business>\""
    ;;
  check)
    [ -d deploy/.git ] || { echo "no deploy/ checkout here; run the final publish first"; exit 1; }
    wait_live "$(git -C deploy rev-parse HEAD)" || true
    ;;
  final)
    [ -f site/index.html ] || { echo "no site/index.html; run python3 build.py first"; exit 1; }
    prepare_repo
    if [ $DRY = 0 ]; then
      mkdir -p deploy
      find deploy -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
      cp -a site/. deploy/; touch deploy/.nojekyll deploy/.rgwebd-demo
      mkdir -p deploy/_generator/src deploy/_generator/tools
      cp facts.py kit.py build.py deploy/_generator/; cp tools/*.py tools/*.sh deploy/_generator/tools/
      # back up generator sources only: never research files, old drafts or raw data
      (cd src && find . -maxdepth 1 -type f \( -name '*.css' -o -name '*.js' \) -exec cp -a {} ../deploy/_generator/src/ \;)
      rm -rf deploy/research deploy/src deploy/_generator/research
    fi
    commit_push "$MSG"
    enable_pages
    if [ $DRY = 0 ]; then wait_live "$(git -C deploy rev-parse HEAD)" || true; fi
    backup
    ;;
esac
