#!/bin/bash
# One recorded carry run (carrynet.py): train from the kept walk made wider, on the states where a grab's test ended holding.
#   run_carry.sh NAME TASK SEED ITERATIONS 'META JSON'      needs SCORBI_START_FROM (a walk's checkpoint) and SCORBI_BANK (check_grab.py --save_state)
# Writes /workspace/logs/NAME.train.log and, when done, <run>/scorbi/eval_done.json. The carry's test is check_carrynet.py, run apart.
set -u
if [ -e "/workspace/skip/$1" ]; then echo "$(date -u +%FT%TZ) skipped $1" >> /workspace/logs/skipped.log; exit 0; fi
NAME=$1; TASK=$2; SEED=$3; ITERS=$4; META=$5
CODE=${SCORBI_CODE:-/workspace/Scorbi}; T=$CODE/training/tools; L=/workspace/logs
mkdir -p $L
export PYTHONPATH=$CODE/training${PYTHONPATH:+:$PYTHONPATH}
cd /workspace/isaaclab
SCORBI_START_APPEND=1 SCORBI_RUN_META="$META" uv run python $T/train.py --task "$TASK" --seed "$SEED" --max_iterations "$ITERS" --run_name "$NAME" ${NUM_ENVS:+--num_envs $NUM_ENVS} > $L/$NAME.train.log 2>&1
echo "EXIT $?" >> $L/$NAME.train.log
D=$(ls -d logs/rsl_rl/scorbi_flat/*_"$NAME" | tail -1)
echo "{\"run\": \"$(basename "$D")\", \"train_exit\": \"$(tail -n 1 $L/$NAME.train.log)\", \"finished_at\": \"$(date -u +%FT%TZ)\"}" > "$D/scorbi/eval_done.json"
