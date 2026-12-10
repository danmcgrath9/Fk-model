# Problems the routines hit

One dated line per problem a scheduled routine found in its environment: a workflow cancelled or failed, a key refused,
the database read-only, a script missing, a data source late. Never a key, a password or file contents. The next message
to the founder carries any new line. Started 9 Dec 2026 (routine audit, docs/ROUTINE_AUDIT_2026-12-09.md, H1).

- 2026-12-07 to 2026-12-08: the database was read-only (disk full after the weekly move); pulls failed until fk.entries was rebuilt on 8 Dec.
- 2026-12-08 4:18pm: fk-allstates joined the fk-daily-pull queue and GitHub cancelled the waiting Kyneton riders re-price; the retry finished after Kyneton's market opened. price_run.py now dispatches a cancelled run once more.
- 2026-12-10 overnight: the container was replaced; the Fk-model clone and the scratch folder were lost and rebuilt (rebuild_model.sh). The fresh clone was shallow, so waitexp.sh could not see the experiments branch (fixed by adding its refspec) and the trackers dated every model file to today and picked the wrong ones; deepened to 25 Sep and re-run before settling, so no wrong figure was committed.
