#!/bin/bash
# One recorded grab run: train. The grab's test battery does not exist yet; until it does, the run's own
# iterations.jsonl (reward terms reach, lifted, held; falls) is the measure.
#   run_grab.sh NAME TASK SEED ITERATIONS 'META JSON'
# Writes /workspace/logs/NAME.train.log and, when done, <run>/scorbi/eval_done.json.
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
echo "{\"run\": \"$(basename "$D")\", \"train_exit\": \"$(tail -n 1 $L/$NAME.train.log)\", \"tests\": \"none yet\", \"finished_at\": \"$(date -u +%FT%TZ)\"}" > "$D/scorbi/eval_done.json"
