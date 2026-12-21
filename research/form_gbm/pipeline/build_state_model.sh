#!/bin/bash
# build_state_model.sh STATE [SOURCE] : a pricing model folder (model-STATE) from the models branch's challenger-SOURCE/
# (SOURCE defaults to STATE; e.g. TAS-pool for the model trained with borrowed races, 21 Dec 2026)
set -euo pipefail
ST=$1; SRC=${2:-$1}; S=${FK_SCRATCH:?set FK_SCRATCH to the scratch folder}; R=/home/user/fk-model/research/form_gbm; M=$S/model-$ST
mkdir -p $M/ds; cd /home/user/fk-model
cp $R/*.py $R/*_names.txt $M/; cp $R/models/drift_* $M/ 2>/dev/null || true
cp $R/pipeline/F9_names_live.txt $M/F9_names.txt; cp $R/pipeline/late_feats.py $M/
for f in $(git ls-tree -r --name-only origin/models challenger-$SRC/); do git show origin/models:$f > $M/${f#challenger-$SRC/}; done
cd $M; if ls model_ds.npz.gz.part-* >/dev/null 2>&1; then cat model_ds.npz.gz.part-* > model_ds.npz.gz && rm model_ds.npz.gz.part-*; fi
gunzip -f all9_*.txt.gz S_hist.npy.gz model_ds.npz.gz; mv -f model_ds.npz ds/model_ds.npz
python3.13 late_feats.py 2>&1 | tail -2
python3.13 -c "
import numpy as np, lightgbm as lgb, json
h=np.load('ds/model_ds.npz',allow_pickle=True)
print('$ST model folder:', json.load(open('metrics.json'))['trained_through'], 'trees take', lgb.Booster(model_file='all9_rg0.txt').num_feature(), 'inputs; history', len(h['race_idx']), 'runners to', max(h['date'].astype(str)), set(h['state'].astype(str)))"
