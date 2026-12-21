#!/bin/bash
# state_page.sh STATE MEETING_ID PREFIX "TITLE" "NOTE" : the market page for a meeting priced by price_state.sh
set -euo pipefail
ST=$1; MID=$2; P=$3; TITLE=$4; NOTE=$5; G=${6:-g1}
S=${FK_SCRATCH:?set FK_SCRATCH to the scratch folder}; W=$S/states; SL=$W/data/live_bets; SR=$W/research/form_gbm
B=$SL/$P-$G; SN=$S/st/$ST/${MID}_s.npz; PG=$S/pages/states/${P//-/}-market.html
cd $S/model-$ST && python3.13 market_sheet.py $SN $B-v6.json $SL/$P-prices.txt $B-angles.json $B-first-starters.json $B-first-up-blocks.json $PG "$TITLE" "$NOTE" 2>&1 | grep -v Warning | tail -1
cd $SR && cp $SL/$P-betmatic-preopen.csv $B-orders-all.csv && python3.13 page_takeat.py $PG $B-orders-all.csv $P $G | tail -1
python3.13 betmatic_html.py $SL/$P-betmatic-preopen.csv $P $PG | tail -1
