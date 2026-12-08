# Racing routines and pricing pipeline: prompt and harness audit (9 Dec 2026)

Run with the claude-api skill's `prompt-audit` and `harness-audit`. Nothing has been changed: this report and the proposed prompts are for the founder to approve.

## Assumptions

- **Scope (prompt audit):** the four racing scheduled tasks that fire into this session:
  - `trig_01QqB3PUoTm3f75eLFVwPvT3` Price new Victorian meetings (hourly 11:15am to 4:15pm);
  - `trig_01Ro6GgfARXGJtmQjq2sYfPh` 8:30am re-price and the 9am list;
  - `trig_01R9EapJazKDMRZY7C3NtK6g` Results at 5:30am;
  - `trig_01JcWBeT9C4d1r8vYj4yRALC` Don stream;
  - and the 30-minute `send_later` fields checks they create.
- **Not audited:**
  - the two disabled racing tasks (`trig_014AkatMUGPm1vHhPwdEgwLi`, `trig_01CW9UkTzMXCpMLpTZ5M9izk`);
  - the harness and greyhound tasks, which run in other sessions;
  - Fk-model's `prompts/` folder, which holds the other sports' tipping prompts.
- **Scope (harness audit):** the Fk-model repository at `/home/user/fk-model`. **No route in it calls Claude.** The pricing pipeline (`price_run.py`, the workflows, the model) is ordinary code, and the only Claude reference is a commit-message footer. So the code has nothing for the harness audit's model-era patterns. What remains is the harness the routines run in: Claude Code, the scheduled tasks and `send_later`, audited from the task configurations and the pipeline's workflow files.
- **Target model:** Claude Opus 5.5, the model this session runs, which executes every routine.
- **Git history:** the routine prompts live in the scheduled-task service, not in git. Their provenance is the founder's dated quotes inside them, used as such.
- **Not checked:** .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked. Env, credential and key files, coding agents' settings files and MCP server entries were not audited, and any search match in them was discarded, so check any setting or model ID kept only there.

## The highest-impact findings

1. **The 30-minute fields checks run on days a meeting's acceptances can't come out.** On 8 Dec, seven checks (11:45 to 4:45) each started a GitHub run for Friday's Cranbourne and Geelong. All found nothing. The repo's own `docs/WEEKLY_SCHEDULE.md` says Wednesday-to-Saturday country acceptances come out two days before. The rule should check only meetings whose acceptances are due that day.
2. **The riders pass is tied to the clock, not to the market.** On 8 Dec Kyneton's riders came in around 2pm and its market opened around 4:15 to 4:40pm. The last re-price ran after the open. It was late partly because a pending run was cancelled (H2 below). The rule should re-price when riders arrive, and before the market's due time whatever the riders.
3. **The settle message is defined twice and the two disagree.** The 5:14 version includes the Mercer and no-Mercer cards' result; the 8:30 version doesn't. Keep one definition, in the 5:14 routine.

Counts:

| Group | Findings |
|---|---|
| Group 1, dated prompt text | 4 |
| Group 2, brittle configuration | 4 |
| Group 3, tool descriptions | not applicable |
| Group 4, request config | not applicable (no request code) |
| Harness: Worth adding | 1 |
| Harness: Other | 1 flag |

## Findings, prompt audit (target Claude Opus 5.5)

**P1. 8:30 routine, stale fact.**
- **Evidence:** "If the Betwatch pull fails or its key has expired (the trial ends Fri 20 Nov)".
- **Pattern:** Group 2, volatile specifics.
- **Why:** the Betwatch pull ran fine this morning (9 Dec, 560 runners), so the stated end date is false.
- **Confidence:** High. **Action:** rewrite to "If the Betwatch pull fails or its key is refused, …"

**P2. 5:14 and 8:30 routines, two settle messages that disagree.**
- **Evidence:** the 5:14 message ends "…one line with the old rule's total a bookie, and the Mercer and no-Mercer cards' result that day"; the 8:30 message ends "…one line with the old rule's total a bookie".
- **Pattern:** Group 2, instructions that contradict each other.
- **Why:** nothing tells the model which is current. The 5:14 version is newer (created 25 Nov; the 8:30 was last edited 24 Nov).
- **Confidence:** High. **Action:** rewrite the 8:30 settle section as "settle it exactly as the 5:14 routine says".

**P3. 11:15 routine, a dated history line inside the send hold.**
- **Evidence:** "Dunkeld (Sat 14) was sent at $25 a unit at 7:30am Sat and is the only meeting in BetMatic."
- **Pattern:** Group 2, history narratives.
- **Why:** a three-week-old event stated as a current fact.
- **Confidence:** Medium. **Action:** remove.

**P4. 8:30 routine, relative phrasing.**
- **Evidence:** "FROM THU 19 NOV 2026 THE LIST HE BETS IS THE NEW VERSION…"
- **Pattern:** Group 1d, migration-relative phrasing.
- **Why:** it describes a switch made three weeks ago as if it were happening now.
- **Confidence:** Medium. **Action:** rewrite as the current rule: "The list he bets is blend_9am_v2.py's, staked at the open book's units…"

**P5. 11:15 and 8:30 routines, boosters.**
- **Evidence:** "It has to be FAST: one command does the work." and "so it must reach him BEFORE 9am: be fast."
- **Pattern:** Group 1a. Tag: Boosters.
- **Why:** current models take emphasis literally. The real constraint is a deadline, and stating it does the job.
- **Confidence:** Medium. **Action:** rewrite to "The list message must reach him before 9:00. The morning run takes about 6 minutes: start it at once, and send the list before any settle." If runs later look rushed or shallow, raise effort rather than adding emphasis.

**P6. 11:15 routine, a repeated check.**
- **Evidence:** "Check the summary: no order without a saddlecloth number".
- **Pattern:** Group 1d. Tag: Verification rituals.
- **Why:** `verify.py --no-settle`, which the same routine runs, already checks "a saddlecloth number on every order".
- **Confidence:** Medium. **Action:** remove that clause. Keep the Cavill Avenue line, which is an output requirement.

**P7. 11:15 routine, a fixed 30-minute cadence.**
- **Evidence:** "WHENEVER A RUN SKIPS A VICTORIAN MEETING … schedule a one-off check … 30 minutes later … and keep doing so every 30 minutes until each such meeting is priced or 5pm passes".
- **Pattern:** Group 1c. Tag: Fixed process guidance.
- **Why:** the cadence ignores when acceptances are due, which `docs/WEEKLY_SCHEDULE.md` records:
  - Wednesday to Saturday country meetings: two days before;
  - Saturday metro: Wednesday;
  - Sunday: Thursday;
  - Monday and Tuesday: Friday;
  - usually between 10:15 and 11:30am.

  Evidence: the seven empty checks on 8 Dec.
- **Confidence:** Medium. **Action:** rewrite to schedule a :45 check only for a meeting whose acceptances are due that day (text below).

**P8. 11:15 routine, a riders pass fixed to 12:15 with no market guard.**
- **Evidence:** "THE 12:15 RUN, riders: for each meeting priced provisional today whose riders are now declared and whose races have not all opened…"
- **Pattern:** Group 1c. Tag: Fixed process guidance.
- **Why:** riders arrive at different times, and markets open on a schedule the repo records (`docs/MARKET_OPENS.md`). Evidence from 8 Dec: 32 runners were still without riders at 12:15 and 11 at 2:15; the market opened about 4:15 to 4:40; the final re-price landed after it.
- **Confidence:** Medium. **Action:** rewrite to re-price when more riders are in, and at the last fire before the market is due whatever the riders. A re-price that finishes after the open stays a tagged run.

**P9. 11:15 routine, a dated list inside the send hold.** Flag only.
- **Evidence:** "never send Donald (Sun 15), Wangaratta (Mon 16) or Kyneton (Tue 17)".
- **Pattern:** Group 2, approval rule.
- **Why:** those dates have passed, and the general hold already blocks every send. "Never send Kyneton" could be read against Kyneton's next meeting (Thu 10 Dec).
- **Confidence:** Medium. **Action:** flag. It is a rule the founder set himself, so the proposed prompt drops the dated list only if he says so. The hold itself stays word for word.

**P10. 5:14 routine, scripts that live only in the scratch folder.** Flag.
- **Evidence:** "the pattern in S/pull25.py", "through S/exchain.sh".
- **Pattern:** Group 2, volatile specifics.
- **Why:** both exist today, along with the card builder `S/mkcards_after.py` that the cards depend on. None of them is in the repo, and nothing rebuilds them after a container reset; the model folder has `rebuild_model.sh` for exactly this reason. On 8 Dec the commands had to be recovered from the session history twice.
- **Confidence:** Medium. **Action:** flag, with a proposed move into `research/form_gbm/pipeline/` (a code change, below).

## Findings, harness audit

**H1. A way for unattended runs to report a broken environment.**
- **Pattern:** Worth adding, a report path. **Tuned for:** none (a missing piece).
- **Why:** the routines run unattended and have no place to record that something broke. Recent examples:
  - the database was read-only on 7 and 8 Dec;
  - a price run was cancelled by another workflow on 8 Dec;
  - Form King's scratchings arrived about two hours late on 25 Nov.

  Each surfaced only when a step failed or the founder asked.
- **Confidence:** Medium. **Action:** add a line to each routine: append one dated line to `data/live_bets/harness-problems.md` saying what broke (never a key or file contents), and carry any new line into the next message to the founder.

**H2. A pending price run can be replaced by any other run in the queue.** Flag. Not a model-era pattern.
- **Evidence:** every pipeline workflow shares the `fk-daily-pull` concurrency group (`cancel-in-progress: false`). GitHub still cancels a run waiting in a group when a newer one joins.
- **What happened on 8 Dec:** the 4:16pm Kyneton re-price was waiting. At 4:18pm `fk-allstates` joined the group and the waiting re-price was cancelled. `price_run.py` stopped ("cancelled without pushing its pricing files") instead of trying again, and the retry finished after Kyneton's market opened.
- **Action:** flag, with two fixes to choose from:
  - `price_run.py` re-dispatches once when its run is cancelled before it started;
  - or `fk-allstates` stays out of the 11:00am-to-5:00pm window.

**Not findings (kept on purpose):**
- the send hold;
- "never report a bet as placed unless BetMatic's own status confirms it";
- Betwatch scratchings every morning;
- the pre-open sheet as the record;
- the deductions rule;
- top-ups and live lays stopped;
- `verify.py` (a deterministic check);
- the message formats the founder set;
- the model folder check;
- the Don stream task, which is already short and to the point.

This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.

How to test these changes:
- Apply one change at a time and watch a few race days.
- The changes that matter most to measure:
  - P7: how many fields checks run, the credits they use, and whether any meeting is priced later than before;
  - P8: whether every provisional meeting gets a re-price before its open.
- The rest change wording, not behaviour.

---

## Proposed: "Price new Victorian meetings" (11:15am to 4:15pm, hourly)

> SEND HOLD. Nothing is sent to BetMatic until the founder lifts the hold in the chat (founder, 14 Nov). Price and publish as below, but skip every fk-betmatic send, late send, cancel-and-resend and riders resend. In the message, list what would have been sent and say it is held.
>
> WHAT EACH FIRE DOES
> - 11:15 is the main run: price every Victorian meeting in the next four days that has final fields and no order sheet in data/live_bets. Four days, because Tuesday meetings' markets open on Saturday about 9:30am, so they are priced on Friday (docs/MARKET_OPENS.md).
> - The fires at 12:15 to 4:15: if every Victorian meeting in the next four days has an order sheet and no meeting priced today is provisional with races not yet open, end silently with no dispatch. Otherwise price any meeting whose fields came out since the last run, and re-price provisional meetings as below.
> - Fields not out yet: when a run skips a meeting because its fields are not final, schedule a check on the next :45 with send_later only if that meeting's acceptances are due today (docs/WEEKLY_SCHEDULE.md: Wednesday to Saturday country two days before, Saturday metro on Wednesday, Sunday on Thursday, Monday and Tuesday on Friday, usually 10:15 to 11:30am), and keep checking every 30 minutes until it is priced or 5pm passes. A meeting whose acceptances are due another day waits for that day's 11:15 run.
> - Riders: re-price a provisional meeting (runners without a rider) at a later fire once more of its riders are declared, and at the last fire before its market is due to open (docs/MARKET_OPENS.md), whatever the riders. A re-price that finishes after its market opened is a tagged run only: the pre-open sheet stays the record.
>
> HOW
> - Model folder: if the scratch folder has no model/ with metrics.json saying trained_through 2026-10-14, run bash /home/user/fk-model/research/form_gbm/pipeline/rebuild_model.sh <scratch> (the live v10 model, commit 9d6fdfc, never the models branch root). It also copies price_run.py and the pipeline helpers.
> - New meetings: cd <scratch> && python3.13 price_run.py, in the background, following its log. Re-price: python3.13 price_run.py --dates <date> --force --track "<track>" --all --only <meeting id> --replace. The script pulls, prices in one model run, writes the pre-open sheet (-betmatic-preopen.csv and -all.csv) and the late list for races missed within 2 hours of their open, rebuilds the day page, commits, and prints run/<id>/summary.md. Its header: Soft for 15mm+ rain in the 3 days before, otherwise the official rating; PROVISIONAL when a runner has no rider; PAPER ONLY when the model has no race at the track since the 3 Jun holdout. A meeting it flags for a Soft export is priced with price_run.py --soft-export. The 6x ceiling and the 1 Nov rules (TIPPING_RULES.md) are in the code.
> - Show Cavill Avenue's price with and without its +6 lengths form adjustment whenever it runs.
> - Publish each new or changed meeting's sheet (scratch/pages/<prefix without dashes>-market.html) and day page to their URLs in data/live_bets/DAY-PAGES.md (a new artifact the first time; record it there and commit).
> - Verify: cd /home/user/fk-model/research/form_gbm && python3.13 verify.py --no-settle, and commit data/live_bets/verify-log.md. Fix any would-block flag that is our own mistake before the message goes.
> - If the database refuses writes, say so in one line at the first fire and stay silent at later fires until it is writable.
> - When something in the environment is broken (a workflow cancelled or failed, a key refused, the database read-only, a script missing), add one dated line to data/live_bets/harness-problems.md saying what broke (never a key or file contents), and mention new lines in the next message.
>
> THE MESSAGE, one, to the founder: the day page links first; per meeting the horses, our price, the minimum and the most units; what would have been sent (held); races missed at the open; how long the run took; the day's credit spend; then one line "verify: N would block, N to check", naming each would-block flag in plain words. A fire that priced nothing new ends silently. Never report a bet as placed unless BetMatic's own status confirms it.
>
> WHEN THE HOLD IS LIFTED, sending returns to: send at once with no balance check (fk-betmatic action send, file data/live_bets/<prefix>-betmatic-preopen.csv, dry_run no) for every meeting that is not paper only, provisional sheets included, and every <prefix>-late.csv with when=best; confirm with fk-betmatic status; if BetMatic refuses, run check and read the connect log before saying the bot is off.

What changed from the current prompt:
- P3, P5, P6, P7, P8 and H1 as above.
- P9: the dated "never send Donald, Wangaratta or Kyneton" list is left out, pending the founder's OK.
- Nothing else is removed. The hold, the four-day window, the model folder, the tagged-run rule, the message and the sending rules are all kept.

## Proposed: "8:30am race-morning re-price and the 9am list"

> The founder bets the 9am list himself at 9am, so the list message must reach him before 9:00. The morning run takes about 6 minutes: start it at once, and send the list before any settle.
>
> The list he bets is blend_9am_v2.py's, staked at the open book's units: units = min(10, 78.125 x (best / fair - 1) / (best - 1)), $50 a unit, one bet a horse at the best price, kept off the account BetMatic uses. Nothing on it is ever sent to BetMatic. The old rule's list (blend_9am.py) is still made and shown underneath as "OLD RULE (for the record)". Top-ups and live lays are stopped (founder, 4 and 13 Nov): no lay is ever placed. The research behind the list is research/form_gbm/night/RESEARCH_2026-11-18.md: about one horse in 14 races; expect break-even to +20%.
>
> 1. Model folder: as the 11:15 routine says.
> 2. If no meeting today has a sheet of record (data/live_bets/<today>-*-betmatic-preopen.csv), push "No 9am bets today, no meetings" and go to the settle.
> 3. Betwatch first, and wait for it (about a minute): python3.13 /home/user/fk-model/research/form_gbm/night/r9/natrun.py <today> <today> <scratch>/bw-<today>.md. It carries every major bookmaker's latest price, TAB's first price and the scratchings, and Form King's scratchings can run hours late (Geelong, 25 Nov).
> 4. cd <scratch> && python3.13 price_run.py --morning --scratchings-from <scratch>/bw-<today>.md. If the Betwatch pull fails or its key is refused, run --morning without it and say in the push and the message that the scratchings are Form King's only. The run never touches the pre-open sheet of record; it writes <prefix>-9am.csv (the old rule) and each meeting's open-bets box.
> 5. The 9am bets, per meeting: cd /home/user/fk-model/research/form_gbm && python3.13 blend_9am_v2.py <prefix> <tag> <scratch>/run/<run id>/<meeting folder>/fluc.md --majors <scratch>/bw-<today>.md, which writes <prefix>-9am-v2.csv. It leaves off and names any race whose majors' prices add to under 1.20 of a book (prices from before a scratching). Without Betwatch, run it without --majors and put "priced on Form King's average, not the tested prices" before the list in the push and the message. For a meeting Form King still holds stale weights-stage copies of (two races with one number), pass --drop with their race ids.
> 6. Push (PushNotification; load it with ToolSearch "select:PushNotification" if needed), one line under 200 characters, before the chat message, every race morning: "9am bets: Sandown R4 #3 Navy Heart $3.75+ 1.75u ($88) TAB; ..." (track, race, number, horse, take-at-or-above, units and dollars at the best price, best bookie) or "No 9am bets today"; the old rule's horses after "old:" only when it has any.
> 7. Republish each meeting's sheet and today's day page (data/live_bets/DAY-PAGES.md; a paper-only meeting named "<Track> (paper)"), run verify.py --no-settle and commit data/live_bets/verify-log.md, and commit.
> 8. The message: the day page link; THE 9AM BETS per meeting (race, number, horse, our price, the fair price, the best price now and its bookie, take at or above, units and dollars at the best price, units at the take price; "none" when empty; name any race left off for a short book; say when another bookie is longer); OLD RULE (for the record) per meeting (race, number, horse, our price, the blend's price, the price now, take at or above, stake a bookie and to win; "none" when empty); one line per meeting with the open bets still running and any scratched; then "verify: N would block, N to check", naming each would-block flag.
>
> Then, if the previous race day is not settled yet (the 5:14 routine normally has done it), settle it exactly as the 5:14 routine says, after the list message (a send_later one minute out is fine).
>
> Report environment problems as the 11:15 routine says. Never report a bet as placed unless BetMatic's own status confirms it (the open book is paper). A Mercer card is made from a fresh price pull and carries "prices_as_at"; a card is marked "posted": true once the founder tweets it; a deductions file is filed under the meeting the founder names.

What changed from the current prompt:
- P1, P2, P4, P5 and H1 as above.
- The settle section now points at the 5:14 routine instead of carrying a second, different copy.
- The phone-push wording, the list format, the stake formula, the Betwatch-first order and the verify step are unchanged.

## Proposed: "Results at 5:30am"

The prompt stays as it is, with two edits:

1. **P10, once the scripts are in the repo:** "the pattern in S/pull25.py" becomes "research/form_gbm/pipeline/pull_day.py <date> <tracks>", and "through S/exchain.sh" becomes "through research/form_gbm/pipeline/exchain.sh".
2. **H1:** add "Report environment problems as the 11:15 routine says." before THE MESSAGE.

It stays the one definition of the settle and the settle message.

## Proposed code changes (separate from the prompts)

- **P10:** move `exchain.sh` and the card builder `mkcards_after.py` from the scratch folder into `research/form_gbm/pipeline/`. Replace `pull25.py`, which is edited by hand for each day, with `pull_day.py <date> <track> [<track>...]`. Make `rebuild_model.sh` copy them like the other helpers.
- **H2:** in `price_run.py`, when the GitHub run is cancelled before it started, dispatch it once more. Alternatively, keep `fk-allstates` out of 11:00am to 5:00pm.
- **H1:** create `data/live_bets/harness-problems.md` with a one-line header.

## Applied, 9 Dec 2026 (founder: "For 2 - As long as we have the most up to date order in betmatic sitting. The rest make your call as long as we have the most effective bets on")

- The three routine prompts were replaced with the proposed versions above, with one change to the riders rule at the founder's word:
  - a provisional meeting is re-priced at every later fire until its riders are all in or its market opens;
  - each re-price before the open replaces the pre-open sheet;
  - once the hold is lifted, the meeting's BetMatic orders are cancelled and the new sheet sent, so BetMatic always holds the newest order.
- The dated "never send Donald, Wangaratta, Kyneton" list was dropped (P9). The send hold itself is unchanged, word for word.
- The 5:14 routine now holds the whole settle itself; the 8:30 routine points to it. Before, each pointed at the other.
- Code (commit 78093881):
  - `price_run.py` re-dispatches a run GitHub cancelled in the queue (H2);
  - `pull_day.py`, `exchain.sh` and `mkcards_after.py` are in `research/form_gbm/pipeline/` (P10);
  - `data/live_bets/harness-problems.md` is the problems log (H1).
