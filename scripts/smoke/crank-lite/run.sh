#!/bin/bash
# run.sh <plugin-dir> <scenario> <model> <seed-dir> <run-dir>
# Drives one headless crank-lite phase session against a clone of the ledger seed and saves
# each turn's stream, the git state, and the .crank/ artifacts under <run-dir>.
# Scenarios: brainstorm-ui, brainstorm-backend, spec-ui, spec-ui-verdict, spec-backend,
# spec-backend-pilot, plan, plan-large, micro.
# micro runs crank-micro's one skill from a raw idea to its reviewed plan; pass plugins/crank-micro as <plugin-dir>.
# spec-backend-pilot runs spec with --pilot and has a scripted client answer the page.
# The scripted user agrees with each round, and the run ends with the turn that writes the phase's
# whole artifact, since its readback waits for no reply; a phase that loads the next one on its own shows there.
set -u
here=$(cd "$(dirname "$0")" && pwd)
PD=$(cd "$1" && pwd); scenario=$2; model=$3; seeds=$(cd "$4" && pwd)
rm -rf "$5"; mkdir -p "$5/turns"; run=$(cd "$5" && pwd)
REPLY="Agreed with your recommendations on these questions."
inv=/crank-lite:crank-lite
unset SMOKE_PILOT_DIR  # only the pilot scenario turns the wrapper's pilot switch on
git clone -q "$seeds/seed-fresh" "$run/repo"
cd "$run/repo"
case $scenario in
  brainstorm-ui)
    artifact=brainstorm.md
    ASK="$inv brainstorm a monthly spending report page for the ledger, something I can open in a browser to see where the money went" ;;
  brainstorm-backend)
    artifact=brainstorm.md
    ASK="$inv brainstorm importing bank CSV exports into the ledger without creating duplicate entries" ;;
  spec-ui|spec-ui-verdict|spec-backend)
    mkdir -p .crank && printf '*\n' > .crank/.gitignore
    cp -R "$here/fixture/$scenario/"* .crank/
    slug=$(ls "$here/fixture/$scenario")
    artifact=spec.md ASK="$inv spec .crank/$slug/brainstorm.md" ;;
  spec-backend-pilot)
    mkdir -p .crank && printf '*\n' > .crank/.gitignore
    cp -R "$here/fixture/spec-backend/"* .crank/
    slug=$(ls "$here/fixture/spec-backend")
    artifact=spec.md ASK="$inv spec .crank/$slug/brainstorm.md --pilot"
    SMOKE_PILOT_DIR=$(cd "$here/../../../plugins/crank-pilot" && pwd); export SMOKE_PILOT_DIR
    python3 "$here/pilot_client.py" "$run/repo/.crank/$slug" > /dev/null 2>&1 &
    client=$! ;;
  plan)
    mkdir -p .crank/csv-export && printf '*\n' > .crank/.gitignore
    cp "$here/../lite-execute/fixture/crank/spec.md" .crank/csv-export/
    artifact=plan.md ASK="$inv plan .crank/csv-export/spec.md" ;;
  plan-large)
    mkdir -p .crank/bank-import && printf '*\n' > .crank/.gitignore
    cp "$here/../lite-execute/fixture/review-large/crank/spec.md" .crank/bank-import/
    artifact=plan.md ASK="$inv plan .crank/bank-import/spec.md, cut into stages" ;;
  micro)
    inv=/crank-micro:crank-micro
    artifact=plan.md
    REPLY="Comprehensive reach. $REPLY"  # crank-micro's reach question carries no recommendation to agree with
    ASK="$inv importing bank CSV exports into the ledger without creating duplicate entries" ;;
  *) echo "unknown scenario $scenario" >&2; exit 2 ;;
esac
cp -R .crank "$run/crank-before" 2> /dev/null || true
echo "$scenario $model" > "$run/arm"
echo "$artifact" > "$run/artifact"
sid=$(uuidgen | tr 'A-Z' 'a-z')
plugins=(--plugin-dir "$PD")
if [ "$scenario" = spec-backend-pilot ]; then plugins+=(--plugin-dir "$SMOKE_PILOT_DIR"); fi
start=$(date +%s)
cap=${SMOKE_CAP:-12}
for n in $(seq 1 "$cap"); do
  if [ "$n" = 1 ]; then msg=$ASK; else msg=$REPLY; fi
  echo "$msg" > "$run/turns/$n.sent"
  if [ "$n" = 1 ]; then first=(--session-id "$sid"); else first=(--resume "$sid"); fi
  python3 "$here/../sandboxed_claude.py" "$run" "$PD" -p "${first[@]}" --model "$model" --output-format stream-json --verbose \
    --dangerously-skip-permissions --strict-mcp-config "${plugins[@]}" \
    "$msg" < /dev/null > "$run/turns/$n.jsonl" 2> "$run/turns/$n.err"
  # an interview banks facts in the artifact as it finds them, so a Grounding section alone is not the artifact yet
  if grep -hE '^#{2,3} ' .crank/*/"$artifact" 2> /dev/null | grep -qv Grounding; then break; fi
done
if [ "$scenario" = spec-backend-pilot ]; then
  kill "$client" 2> /dev/null; wait "$client" 2> /dev/null
  "$SMOKE_PILOT_DIR/bin/crank-pilot" close "$run/repo/.crank/$slug" > /dev/null 2>&1
fi
echo $(( $(date +%s) - start )) > "$run/seconds"
echo "$n" > "$run/turn-count"
echo "$sid" > "$run/session-id"
git status --porcelain --untracked-files=all > "$run/status.txt"
cp -R .crank "$run/crank-after" 2> /dev/null || true
python3 "$here/extract.py" "$run"
