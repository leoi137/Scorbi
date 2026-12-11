#!/bin/bash
# One recorded run on ground that is not flat: train, then the house ground and the flat floor as tests.
#   run_rough.sh NAME TASK SEED ITERATIONS 'META JSON' [START_FROM.pt] [TEST_AT]
# HOUSE_TASK and FLAT_TASK name the tasks the two tests run in (default Scorbi-Velocity-Flat-Remote): set them for a policy whose
# inputs differ from that task's, such as one trained on old joint readings.
# FLAT_AT lists the checkpoints tested on the flat floor (default last), such as 1000,2000,3000 for a long run: training on the
# house ground can wear away a command the starting walk had (research 0040).
# START_FROM is another run's checkpoint to start from (train.py); TEST_AT lists the checkpoints tested on the house ground (default 0,last).
# Writes /workspace/logs/NAME.*.log, <run>/scorbi/terrain/house_<iteration>.json and, when everything is done, <run>/scorbi/eval_done.json.
set -u
# A queued run is cancelled by creating /workspace/skip/NAME before it starts.
if [ -e "/workspace/skip/$1" ]; then echo "$(date -u +%FT%TZ) skipped $1" >> /workspace/logs/skipped.log; exit 0; fi
NAME=$1; TASK=$2; SEED=$3; ITERS=$4; META=$5; START=${6:-}; TEST_AT=${7:-0,last}
CODE=${SCORBI_CODE:-/workspace/Scorbi}; T=$CODE/training/tools; L=/workspace/logs
mkdir -p $L
export PYTHONPATH=$CODE/training${PYTHONPATH:+:$PYTHONPATH}
cd /workspace/isaaclab
SCORBI_START_FROM="$START" SCORBI_RUN_META="$META" uv run python $T/train.py --task "$TASK" --seed "$SEED" --max_iterations "$ITERS" --run_name "$NAME" > $L/$NAME.train.log 2>&1
echo "EXIT $?" >> $L/$NAME.train.log
D=$(ls -d logs/rsl_rl/scorbi_flat/*_"$NAME" | tail -1)
mkdir -p "$D/scorbi/terrain"
# The house ground (terrain.house_terrain, seed 0: the same tiles for every run), every level, forward at 0.18 m/s, the nominal robot.
# One robot per tile is kept with the ground under it (terrain/walks_<iteration>/), so render.py can draw any piece and level later.
H=0
for it in ${TEST_AT//,/ }; do
  # One house test at a time on the GPU: two at once stopped with Warp CUDA error 700, twice (research 0099).
  flock $L/house.lock uv run python $T/check_terrain.py --task "${HOUSE_TASK:-Scorbi-Velocity-Flat-Remote}" --kind house --contacts newton --tile 2.1 --cols 20 --num_envs 4096 --driver policy --run "$D" --iteration "$it" --out "$D/scorbi/terrain/house_$it.json" --record_dir "$D/scorbi/terrain/walks_$it" > $L/$NAME.house_$it.log 2>&1 || H=1
done
# The flat floor of every run before December 2026, all commands: a walk trained on rough ground must not be worse here.
uv run python $T/evaluate.py --run "$D" --task "${FLAT_TASK:-Scorbi-Velocity-Flat-Remote}" --batch flat --iterations "${FLAT_AT:-last}" --detail_at last > $L/$NAME.flat.log 2>&1; F=$?
# The same floor with the contacts the walk trained on (research 0039): a walk can pass one and fail the other by under a millimetre
# of standing height. Only for a policy with the plain inputs; no detail kept.
[ -z "${FLAT_TASK:-}" ] && uv run python $T/evaluate.py --run "$D" --task Scorbi-Velocity-Flat-Remote-NewtonContacts --batch newton_flat --iterations "${FLAT_AT:-last}" --detail_at none > $L/$NAME.newton_flat.log 2>&1
echo "{\"run\": \"$(basename "$D")\", \"train_exit\": \"$(tail -n 1 $L/$NAME.train.log)\", \"house_exit\": $H, \"flat_exit\": $F, \"finished_at\": \"$(date -u +%FT%TZ)\"}" > "$D/scorbi/eval_done.json"
