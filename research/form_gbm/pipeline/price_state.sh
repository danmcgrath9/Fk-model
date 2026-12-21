#!/bin/bash
# price_state.sh STATE MEETING_ID PREFIX "HEADER" : one other-state meeting on that state's own model, paper sheet only.
# Everything is written under $S/states (a copy of the scripts), never Victoria's data/live_bets.
set -euo pipefail
ST=$1; MID=$2; P=$3; HEAD=$4; G=${5:-g1}
S=${FK_SCRATCH:?set FK_SCRATCH to the scratch folder}; R=/home/user/fk-model/research/form_gbm
W=$S/states; SL=$W/data/live_bets; SR=$W/research/form_gbm; IN=${IN_ST:-$S/st/$ST/in}
mkdir -p $SL $SR $S/pages/states $S/st/$ST; cp $R/*.py $SR/
sed "s#LF=/home/user/fk-model/data/live_bets#LF=$SL#" $R/run_meeting.sh > $W/run_meeting.sh
U=$S/st/$ST/$MID.npz; cp $IN/upcoming-*.npz $U
cp $IN/$MID/entry_numbers.md $SL/$P-entry-numbers.txt
python3.13 $R/pipeline/mkprices.py $IN/$MID/scratchings.md $SL/$P-entry-numbers.txt $SL/$P-prices.txt "$HEAD"
cp $SL/$P-prices.txt $SL/$P-prices-fields.txt
cd $S/model-$ST && FK_MODEL_DIR=$S/model-$ST LOUT=$SL bash $W/run_meeting.sh $P $G $U
MX=15; [ "$ST" = NSW ] && MX=30   # the $15-$30 horses: VIC and NSW only (founder, 21 Dec 2026)
SH=0.95; case "$ST" in QLD|WA) SH=1.05;; esac   # QLD needs a bigger edge at the open (founder, 22 Dec 2026)
cd $SR && FK_SHADE=$SH FK_MAX_OURS=$MX python3.13 betmatic_orders.py $P $G $SL/$P-betmatic-preopen.csv --no-blend | tail -4
