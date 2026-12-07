#!/bin/bash
# One recorded grab run: train, then the grab's test (check_grab.py) in the task's own world, with 64 tries kept for render.py.
#   run_grab.sh NAME TASK SEED ITERATIONS 'META JSON'
# Writes /workspace/logs/NAME.*.log, <run>/scorbi/grab/test_last.json, <run>/scorbi/grab/test_last/ and, when done, <run>/scorbi/eval_done.json.
set -u
# A queued run is cancelled by creating /workspace/skip/NAME before it starts.
if [ -e "/workspace/skip/$1" ]; then echo "$(date -u +%FT%TZ) skipped $1" >> /workspace/logs/skipped.log; exit 0; fi
NAME=$1; TASK=$2; SEED=$3; ITERS=$4; META=$5
CODE=${SCORBI_CODE:-/workspace/Scorbi}; T=$CODE/training/tools; L=/workspace/logs
mkdir -p $L
export PYTHONPATH=$CODE/training${PYTHONPATH:+:$PYTHONPATH}
cd /workspace/isaaclab
SCORBI_RUN_META="$META" uv run python $T/train.py --task "$TASK" --seed "$SEED" --max_iterations "$ITERS" --run_name "$NAME" > $L/$NAME.train.log 2>&1
echo "EXIT $?" >> $L/$NAME.train.log
D=$(ls -d logs/rsl_rl/scorbi_flat/*_"$NAME" | tail -1)
mkdir -p "$D/scorbi/grab"
uv run python $T/check_grab.py --task "$TASK" --run "$D" --iteration last --out "$D/scorbi/grab/test_last.json" --record_dir "$D/scorbi/grab/test_last" > $L/$NAME.test.log 2>&1; G=$?
echo "{\"run\": \"$(basename "$D")\", \"train_exit\": \"$(tail -n 1 $L/$NAME.train.log)\", \"test_exit\": $G, \"finished_at\": \"$(date -u +%FT%TZ)\"}" > "$D/scorbi/eval_done.json"
