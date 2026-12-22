# Roadmap: proven changes, a home fleet, and a two-board reflex

**Status: PARKED 2026-12-22. Nothing here is built.** This is a plan, not a
receipt. A result becomes a claim only when it lands in `docs/RECEIPTS.md`.

This file extends `docs/ROADMAP.md`. It covers three connected pieces of work:

1. **Proof-carrying changes:** a change arrives with checks that fail on the old
   code, pass on the new code, and can be replayed by someone else.
2. **Fleet lanes:** each machine has one job, and pxx says plainly when a lane
   is missing or wrong.
3. **Two-board reflex:** two edge boards become hardware that pxx improves and
   tests against, with a hard deadline that pxx itself never sits inside.

Machines are described by role and device model. Addresses, host names, access
paths and routing stay out of this file by policy (`docs/TRUST_BOUNDARY.md`).

## Resume here

1. **Start with PC1, the replay trial.** It has the top score and is the only ready item
   at or above the 3.75 "start now" line. It needs no new hardware.
2. While it runs, the owner can clear H1, H2 and H4. They need hands or
   access, not design.
3. Then build P5 and the small pxx fixes. Do not start PC2 unless PC1 passes.

Open questions for the owner:

- Where is the second board? Only one was found on the network.
- What should be saved from the first board before it is reflashed?
- Can the control node and both boards share a wired switch?
- When may the shared 16 GB GPU be used for pxx instead of its other tenant?

## Priority

### Rubric

`Score = (LTV + EFF + IMM + 0.5 × DEP + RISK + TTV) / 5.5`, each factor 1 to 5.

| Factor | Question |
|---|---|
| LTV | How much lasting value? |
| EFF | How much work or error does it remove? |
| IMM | How urgent is it? |
| DEP | How many items here wait on it, directly or indirectly? 0 = 1, 1 = 2, 2 = 3, 3 or 4 = 4, 5 or more = 5 |
| RISK | What is exposed if it is not done? |
| TTV | How soon does it pay off? 5 = within a day, 1 = months |

At least 3.75 and unblocked means start now. From 3.0 to 3.75 is near term. Below 3.0
waits. **A blocked item stays blocked whatever its score.** DEP is counted from
the dependency list, not judged. The other factors are judgment.

### Scores, 2026-12-22

| Rank | ID | Item | LTV | EFF | IMM | DEP | RISK | TTV | Score | State |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | PC1 | Replay trial for proof-carrying changes | 5 | 3 | 3 | 4 | 4 | 4 | **3.82** | Ready |
| 2 | PC2 | Proof command: one replayable proof per change | 5 | 4 | 3 | 4 | 4 | 3 | **3.82** | Blocked: PC1 |
| 3 | H1 | Free disk space on the control node | 2 | 2 | 5 | 5 | 4 | 5 | **3.73** | Owner action |
| 4 | P5 | `pxx doctor --fleet`: every lane must generate | 4 | 3 | 3 | 4 | 3 | 5 | **3.64** | Ready |
| 5 | H2 | Control node and both boards on one wired switch | 4 | 2 | 3 | 5 | 3 | 5 | **3.55** | Owner action |
| 6 | H4 | Access and one pxx version on every node | 3 | 3 | 3 | 5 | 2 | 5 | **3.36** | Owner action |
| 7 | R2 | Reviewer and shared-GPU schedule | 4 | 3 | 3 | 3 | 3 | 4 | **3.36** | Blocked: H4 |
| 8 | P1 | Reject a malformed `[model]` table | 3 | 2 | 3 | 1 | 4 | 5 | **3.18** | Ready |
| 9 | S1 | Data policy: which repo may use which endpoint | 4 | 2 | 3 | 1 | 4 | 4 | **3.18** | Ready |
| 10 | P4 | Wire or warn about idle role lanes | 4 | 3 | 3 | 1 | 3 | 4 | **3.18** | Ready |
| 11 | J2 | `pxx-reflex`: deadline gate as its own package | 4 | 2 | 2 | 5 | 3 | 4 | **3.18** | Ready |
| 12 | R1 | Router contract and honest failover | 4 | 3 | 3 | 3 | 3 | 3 | **3.18** | Blocked: P5 |
| 13 | P3 | `resolve_model` skips servers without the model | 3 | 2 | 3 | 1 | 3 | 5 | **3.00** | Ready |
| 14 | H3 | Second board found; both flashed identically | 4 | 1 | 3 | 5 | 2 | 4 | **3.00** | Owner action |
| 15 | W1 | Reflex gate on real screens | 5 | 4 | 2 | 1 | 3 | 2 | **3.00** | Blocked: J2, H4, PC2 |
| 16 | D1 | Plug-pull drills | 4 | 2 | 2 | 2 | 3 | 4 | **2.91** | Blocked: R1, R2, J3 |
| 17 | J4 | pxx improves the reflex in a closed loop | 5 | 3 | 2 | 2 | 2 | 2 | **2.73** | Blocked: J3, PC2 |
| 18 | P2 | Use the server's reported context size | 3 | 2 | 2 | 1 | 2 | 5 | **2.64** | Ready |
| 19 | J1 | A/A test: prove the two boards match | 3 | 1 | 2 | 4 | 2 | 4 | **2.55** | Blocked: H1, H2, H3 |
| 20 | T1 | Shard tests and evals across CPU nodes | 3 | 3 | 2 | 1 | 1 | 3 | **2.27** | Blocked: H4 |
| 21 | J3 | First reflex: distilled student, live and shadow | 3 | 1 | 2 | 4 | 1 | 2 | **2.00** | Blocked: J1, J2 |
| 22 | L1 | Public release and receipts | 4 | 1 | 1 | 1 | 1 | 2 | **1.73** | Blocked: J4, D1 |

### How firm is first place?

Not very, so treat the order as guidance. PC1 leads H1 by 0.09, and lowering
any full-weight PC1 factor by one point drops it to 3.64, below H1. In 20,000
random trials that nudged the judged scores by a point or left them alone, PC1
came first among all unblocked items 43% of the time (H1 21%, P5 18%). Among
items that can be built without the owner, it came first 61% of the time (P5
29%).

The choice still holds, because H1 is a chore that runs beside PC1 rather than
competing with it. P5 is the natural second build.

### Order of work

| Wave | Items | Leave the wave when |
|---|---|---|
| Now | PC1; owner clears H1, H2, H4 | PC1 has a pass or stop result |
| Next | P5, P1, S1, P4, P3, P2; PC2 if PC1 passed | Fixes are released and PC2 replays on a second machine |
| Fleet | R2, R1, T1 | Fallback drills behave as written |
| Boards | H3, J2, J1, J3 | A board plays live within its deadline |
| Joined | D1, J4, W1, L1 | Each has its own gate below |

The low scores for the board work are honest: it is valuable for learning, but
little depends on it today. Doing it earlier for enjoyment is fine. Call it that.

## Starting point

Observed on 2026-12-22 by read-only checks. These are notes, not receipts.

| Role | Device | Observed | Job in this plan |
|---|---|---|---|
| Writer | 2 × RTX A4500 20 GB, NVLink; 44 threads, 251 GB RAM | 27B FP8 model on vLLM, 49,152-token limit, both cards about 94% full | Author and plan lanes; CPU replay |
| Reviewer | Ryzen 9 5950X, RTX 5060 Ti 16 GB | gpt-oss 20B stored; another 14B service loaded | Review lane; overnight training of the small reflex network |
| Windows seat | Ryzen 7 3700X, RTX 3060 Ti 8 GB | Present, not inspected | Real Windows screens |
| Utility | i7-11800H, RTX 3050 Ti 4 GB | Present, not inspected | Embeddings, spare tests, poor-network client |
| Control node | Mac mini M4, 16 GB | 1.4 GB disk free | Browser, clock, action gate, fallback |
| Board A | Jetson Orin Nano Super 8 GB | JetPack 6 generation, pxx 2.5.4 | Live reflex |
| Board B | Jetson Orin Nano 8 GB | Not located | Shadow and standby |

Round trip from the writer, 80 pings each:

| To | Average | Slowest |
|---|---:|---:|
| Reviewer | 0.5 ms | 0.7 ms |
| Board A | 9.1 ms | 32.4 ms |
| Control node | 18.7 ms | 169.6 ms |
| Utility | 58.9 ms | 117.3 ms |

The cause of the slow paths is not established. The path that matters most,
control node to board, has not been measured.

## Rules for all of this work

1. **Models advise; code decides.** No model output opens a gate.
2. **The author never grades itself.** Checks and review come from another role
   and another model family.
3. **Unknown is not a pass.** Missing worker, missing model, missing evidence or
   timeout ends as incomplete.
4. **Fallback is never silent.** Record the lane requested and the model used.
5. **pxx owns role to model name.** Choosing a machine belongs to an adapter
   outside the core, as `config.py` already states.
6. **No pxx in a real-time tick.** pxx improves the reflex; it does not run it.
7. **No private work on personal nodes.** S1 makes this a check, not a habit.
8. **Pass marks are fixed before the run.** Changing one starts a new trial.

---

## Track 1: proof-carrying changes

### PC1. Replay trial

**Question.** If checks are written from the request alone, by someone who has
not seen the fix, do they catch the original bug without rejecting the good fix?

This comes first because the rest of Track 1 is only worth building if the
answer is yes. pxx's own history supplies the material: a fix commit, its parent
with the bug, and the regression test that shipped with it. A rough search found
27 commits since 2026-10-01 that touch tests and mention a fix. They need
hand-checking, and older ones may be needed to reach 30.

**Case selection**

1. List candidates by commit date, newest first. Take the first 30 that qualify.
2. A case qualifies if the parent installs, the shipped test fails on the parent
   and passes on the fix, the fix is one behaviour, and it runs offline.
3. Record every rejected candidate and why. Do not pick by expected difficulty.
4. Use 10 for tuning the instructions. Lock the other 20 by hash and do not
   open them until the instructions are frozen.

**What the check author receives:** the parent source, a neutral statement of
the wanted behaviour, and the test conventions.

**What it must not receive:** the fix, the shipped test, later history, the
changelog entry, or the pull request discussion. A second person or agent checks
that the statement does not give the fix away.

**Procedure for each case**

1. Write one to five claims in plain language. Freeze and hash them.
2. Write checks for those claims. Freeze and hash them.
3. Run the checks on the parent and on the fix, in clean worktrees, three times.
4. Score with the table below. A person reads every miss and false rejection.

| Old code | Fixed code | Result |
|---|---|---|
| Fails for the claimed reason | Passes | Caught |
| Passes | Passes | Missed |
| Any | Fails | Good fix rejected |
| Differs between runs | Any | Unstable, counts as a miss |
| Import, syntax or setup error | Any | Invalid, counts as a miss |

An error is not a catch. A check that fails because a new name does not exist
yet has not shown that it understands the bug.

**Compare against** two baselines on the same cases: the parent's existing test
suite, and self-written checks. For the second, the writer-lane model gets the
same parent source and statement, writes its own fix, then writes checks for it.
Those checks are scored on the parent and the real fix like the others. Freeze
both models and their instructions before opening the locked cases.

**Pass, on the 20 locked cases**

- At least 16 caught.
- No more than 1 good fix rejected.
- More caught than either baseline.
- Median human reading time per case is no higher than reading the diff alone.

**Every other result has a set outcome:**

| Result on the locked cases | Outcome |
|---|---|
| Fewer than 12 caught, or 4 or more good fixes rejected | Stop |
| Does not beat both baselines | Stop; the extra role adds nothing |
| 12 to 15 caught, or 2 or 3 good fixes rejected | Revise once |
| Only the reading time fails | Revise the presentation once |

Take the first row that applies. A revision needs a fresh locked set, never the
opened one. If the second run does not pass every mark, stop.

**What this can and cannot show.** 16 of 20 is an 80% catch rate, but the 95%
range is roughly 58% to 92%. One rejection in 20 does not prove the true rate is
under 5%. It is a screen for whether to build PC2, not a public accuracy claim.
pxx is public, so a model may have seen a fix in training. Prefer fixes newer
than the model's stated cutoff and report the two groups separately.

**Deliverables:** case list, frozen claims and checks, one runner, one results
file, and a receipt whether it passes or fails.

### PC2. A proof command, with replay

**Needs:** PC1 passed.

**Report only at first.** It blocks nothing until it has run on 30 real changes.

Order of events: approve claims, freeze claims, write checks, freeze checks,
write the change, run old and new, write the bundle.

| Bundle field | Purpose |
|---|---|
| `schema_version` | Unknown versions are refused |
| `base_commit`, `head_commit` | Exact code compared |
| `claims_sha256`, `checks_sha256` | Shows neither moved after freezing |
| `author_model`, `checker_model` | Shows they are different families |
| `environment` | Python, lock file hash, platform |
| `results_old`, `results_new` | Result per claim, with reason |
| `evidence_level` | See below |
| `limits` | Claims nobody could check |

Each claim shows how strong its evidence is:

| Level | Meaning |
|---|---|
| 0 | Not checked |
| 1 | The actor reported success |
| 2 | A test on the same system passed |
| 3 | An independent check failed before and passed after |
| 4 | The receiving system was read back and shows the result |

Bundles hold hashes, counts and names of checks. No prompts, source, diffs or
secrets, in line with the audit rule in `AGENTS.md`.

**Related open issue:** #32 reports that `pxx run` does not execute
`test_command`. Settle that first, or a proof could describe a test that never ran.

**Pass:** the bundle replays with the same result on a second machine. Editing
any field breaks verification. Weakening a check after freezing is caught. A
no-op change cannot reach level 3.

**Stop or shrink** if more than a quarter of real changes can only reach level
0 or 1. The format would be paperwork.

---

## Track 2: pxx fixes and fleet lanes

These were reproduced or read in `v2` at `bc6f8ee`. A change to a contract updates
`DESIGN.md` in the same commit, and each fix starts with a failing test.

### P1. Reject a malformed `[model]` table

- **Today:** a `[model]` table is turned into text and used as the model name.
  No error is raised. The correct form uses top-level `provider`, `model` and
  `base_url`.
- **Cause:** `config.py` applies `str(...)` to whatever `model` holds.
- **Change:** raise `ConfigError` when it is not a string, and show the correct
  form. Check the other string settings for the same fault.
- **Pass:** tables, lists and numbers are refused; valid files are unchanged.

### P2. Use the server's reported context size

- **Today:** the table gives `qwen3.8-27b` 32,768 tokens through the `qwen3`
  prefix. The server offers 49,152. `DESIGN.md` says probed data wins, but the
  code never reads the reported limit.
- **Change:** keep `max_model_len` when probing and prefer it over the table.
  Ignore missing, zero, negative or non-numeric values.
- **Limit:** nothing in the runtime uses this figure yet, so the benefit today is
  a true contract, not longer context.

### P3. `resolve_model` skips servers without the model

- **Today:** a server that lists several models is accepted even when the
  requested one is absent. A later server that has it is never chosen.
- **Change:** prefer the first server that lists the model. Keep the current
  single-model correction only when no server has an exact match.
- **Limit:** no caller was found inside pxx. It is a documented helper, so fix it
  or remove it from the docs.
- **Also settle:** `DESIGN.md` says vLLM is tried before Ollama; this code
  follows configured order.

### P4. Wire or warn about idle role lanes

- **Today:** six lanes are accepted. The reviewer and plan lanes are read. No
  reader was found for `author`, `fast`, `verify` or `embed`.
- **Change, first step:** warn when a configured lane has no reader.
- **Change, second step:** give `verify` one use: an advisory look at a
  screenshot. It may add a finding. It may never approve.
- **Do not** connect the others until something needs them.
- **Pass:** a test server receives a request for each connected lane; each
  unconnected lane produces one warning.

### P5. `pxx doctor --fleet`

- **Why:** a server can answer its health page and still fail to generate.
- **Change:** for each configured lane, list models, then ask for a very short
  completion. The `embed` lane gets an embedding request instead, and passes on a
  non-empty vector. Report lane, requested model, served model, first response time
  and context limit.
- **Details:** allow a longer first try for a cold model. Accept a reasoning-only
  reply if the server counts generated tokens. Run one request at a time per
  server. Never print keys, and hide addresses in shareable output.
- **Also warn** when author and reviewer share a model family, or when a fallback
  would make them share one.
- **Exit:** 0 when all required lanes generate, 2 when one does not.
- **Pass:** catches a server that lists a model but cannot generate, one that
  serves a different model, and one that hangs.

### S1. Data policy for endpoints

- **Risk:** routing is a data decision. A private repository should not reach an
  endpoint meant for personal work because of a fallback.
- **Change:** user-level config gives each endpoint a class and each repository
  path the classes it may use. Check every request, including retries, fallback,
  review and embeddings. A repository's own config cannot loosen it.
- **Default:** no policy configured means today's behaviour. Once one exists, an
  unlisted repository or endpoint is refused.
- **Pass:** each request path has a test showing refusal before any bytes leave.

### R1. Router contract

pxx should not grow a scheduler. A small router in front of the servers is the
adapter, and any router may be used if it keeps this contract:

| Rule | Required behaviour |
|---|---|
| Unknown model | Refuse; never substitute |
| Fallback | Only to a listed model for the same role |
| Reviewer fallback | Never to the author's family |
| Substitution | Response names the model that actually answered |
| Health | Based on generation, not an open port |
| Everything down | A clear, final error; pxx already treats this as terminal |
| Access | Private listener or authenticated; never open by default |

**Pass:** the contract tests run against a fake router in pxx's suite and against
the real one. Overhead stays under 5% of median response time.

**Finding to fix:** at the time of the check, both backups for the writer were
down, so the backup list offered no protection.

### R2. Reviewer and shared GPU

The 20B reviewer and the 14B tenant do not fit together on a 16 GB card. Choose
one: fixed hours, load on demand, or a smaller reviewer. Measure swap time,
review quality on the existing calibration set, and whether the other tenant
stays healthy.

**Pass:** seven days with no failed tenant request caused by pxx and no review by
the author's own family.

### T1. Shared testing

Split tests and evaluation cases across the CPU nodes: 92 threads in total. Same commit,
same lock file, one combined result, and each case assigned exactly once.

**Pass:** the same result as one machine five times in a row, in half the time.
Otherwise use the largest machine alone. A lost worker makes the run incomplete.

### Example user config

Loaded successfully with `v2` at `bc6f8ee`. Capitalised names are placeholders.

```toml
# ~/.config/pxx/config.toml
provider = "vllm"
model = "qwen3.8-27b"
base_url = "http://WRITER:8007"

[roles.reviewer]          # a different model family from the writer
provider = "ollama"
model = "gpt-oss:20b"
base_url = "http://REVIEWER:11434"
```

---

## Track 3: the ground under the boards

### H1. Disk space on the control node

At 1.4 GB free, updates, logs and browser profiles can fail in ways that look
like software bugs. List the largest items and let the owner choose what goes.
**Pass:** 40 GB free, and an alert below 20 GB.

### H2. One wired switch

**Pass:** 1,000 pings from the control node to each board, 99th percentile under
2 ms and none over 5 ms, repeated while a large file is copying.
**If it fails:** run the reflex on the same machine as the browser and use the
boards for training and comparison only.

### H3. A matched pair

Save anything wanted from the first board, remove its old keys, and flash both
with one image. Record board revision, storage, power mode, cooling and package
versions. **Pass:** the two version lists match.

### H4. Access and versions

Give the working account access to each node and use one pxx release everywhere.
**Pass:** one command reports version and health for every node without a password.

---

## Track 4: the two-board reflex

The boards do not share memory and should not split one model. Their value is
control: change one, hold the other still, and measure the difference.

### Design

```text
screen -> control node -> board A (live)   -> proposal -> gate -> one action
                       -> board B (shadow) -> logged only
          control node -> local fallback   ------------> gate
```

The control node owns the clock and is the only machine that can act.

### J2. `pxx-reflex`: the gate

A separate package with no pxx import. A prototype exists outside this repo and
passed 500 simulated ticks in one process, with exactly one action per tick. It
has not been tested across a network.

| Field | Meaning |
|---|---|
| `term` | Which board is in charge; rises at each takeover |
| `epoch` | Which screen state the answer is for |
| `choice` | Index into the allowed moves; never a coordinate |

A proposal is refused if it comes from a replaced board, answers an old screen,
arrives late, repeats a used turn, or names a move that was not offered.

- Never compare clocks between machines. Send the time remaining.
- Never resend an action whose result is unknown. Look again.
- The fallback uses the same single slot as the model.

**Pass:** one million simulated ticks with delays, repeats, reordering and
takeovers: no double, late or illegal action. Then one hour over the real wire.

### J1. A/A test

Give both boards the same model and 10,000 recorded states. Swap positions and
repeat. Run for an hour to expose heat effects.
**Pass:** at least 99.9% identical choices, and 99th-percentile times within 5%.
No A/B result counts before this passes.

### J3. First reflex

1. Use the existing search-based Tetris planner as the teacher.
2. Train a small network, first on the exact board state, then on pixels. This
   separates bad seeing from bad deciding.
3. Add states the student reaches by its own mistakes, labelled by the teacher.
4. Export to ONNX and build with TensorRT on each board.
5. Run in shadow, then live, then with a takeover.

**Pass:** 95% agreement with the teacher on unseen games; 99% of answers within
33 ms measured at the control node; no late or double action in 100,000 moves;
takeover within three moves.

**Stop** after three training rounds without reaching 95%, and publish why.

Copying the teacher does not beat it. The useful result is a skill that works
from pixels, where no planner exists.

### J4. pxx improves the reflex

This is where the boards join pxx.

| pxx may change | pxx may not change or see |
|---|---|
| Training code, features, network shape | Hidden seeds and their results |
| Practice configuration | Gate, scorer, pass mark, deadline |

1. pxx proposes a change and tests it on practice seeds in simulation.
2. Outside the agent's account, a separate runner builds it and tests both
   versions on both boards, swapping halfway.
3. The runner compares paired games: same seeds, same pieces.
4. A passing candidate gets a proof bundle. A person approves promotion.
5. The previous version stays ready for one-command rollback.

**Pass:** the 95% interval for paired improvement is above zero on a fresh set of
at least 50 seeds, with no more late answers than before. That only makes a
candidate a finalist. It must then pass one final confirmation on another unused
set of at least 100 seeds, at a 99.75% interval. That is a 5% error budget shared
across the 20 allowed attempts. Fresh seeds alone would not be enough, because 20
tries at 95% would often produce a lucky winner.
All five planted bad changes must be refused: one slow, one illegal, one tuned to
practice seeds, one that weakens a check, and one that only looks better by chance.

**Stop** after 20 genuine attempts without a gain. Report it as a result.

**Device result:** commit, model hash, board, software image, power mode, seeds,
score per seed, latency percentiles, refusals by reason, and start and end
temperature.

### W1. Real screens

**Needs:** J2, H4 and PC2.

Start with a local calculator-style program, then a form on a test site. Read the
page or window structure first. Use board vision only when that fails.

- Confirm the result where it was saved, not from the actor's log.
- When unsure, stop and ask.
- Sending, paying, filing, buying and deleting always need a person.

**Pass:** 100 runs with no wrong action and every result confirmed at level 4.
Even then the true error rate could be about 3%, so this earns more supervised
use, not unattended use. One wrong action returns it to shadow mode.

### D1. Plug-pull drills

| Remove | Required result |
|---|---|
| Writer | A named fallback, or a clear stop |
| Reviewer | Work may continue; nothing is marked reviewed |
| Board A | B takes over; late messages from A are refused |
| Both boards | The control node's fallback acts within the deadline |
| Control node | No action happens anywhere |
| Network quality | Late answers are counted and dropped |
| Test worker | Incomplete, never passed |
| Audit storage | Session telemetry may drop; a promotion must not proceed |

**Pass:** each drill three times, including once during active work.

### L1. Release

Release only what one other person can repeat with one board and one computer.
Publish the reflex package separately, a generic fleet example in
`docs/ops/FLEET.md`, and receipts for passes and failures.

---

## Risks

| Risk | Early sign | Response |
|---|---|---|
| Checks confirm the author's mistake | Same miss in code and check | Separate family, claims approved first |
| Proof becomes paperwork | Reading time rises | Keep it report-only or stop |
| Hidden tests leak | Practice and hidden scores rise together, new seeds do not | Fresh seeds for each confirmation |
| Fleet upkeep eats the time | More fixes to machines than to pxx | Drop to writer plus reviewer |
| Shared GPU harms another service | Failed or slow tenant requests | Fixed hours, tenant wins |
| Board work spreads | New hardware before a passed gate | Finish or stop the current gate |

## Not doing

- Splitting a model across the boards.
- Using a 3B or 4B model as the main code author. R-049 and R-050 show how
  poorly a 4B lane follows some instructions.
- Adding a scheduler or a real-time loop to pxx core.
- Buying hardware to fix a problem that has not been measured.
- Letting a chat message count as approval.

## Decision log

| Date | Decision | Reason |
|---|---|---|
| 2026-12-22 | PC1 is the top priority | 3.82; the only ready item above 3.75 |
| 2026-12-22 | PC1 starts with pxx's own history | Public material, known fixes, no private data |
| 2026-12-22 | Placement stays outside pxx core | Matches the existing config contract |
| 2026-12-22 | Reflex gets its own package | pxx works in seconds; the reflex has 33 ms |
| 2026-12-22 | Parked before any build | Plan recorded first; trial start needs a go-ahead |

**Scoring audit, 2026-12-22:** first scoring of all 22 items. No earlier scores to
compare. When a score changes, add the old value, new value, factor and reason here.
