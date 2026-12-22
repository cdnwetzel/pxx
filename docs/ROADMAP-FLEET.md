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

0. Read **What the research changed**, just below. It altered PC1, P5 and R2.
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

## What the research changed

Added 2026-12-22 after a check of published work, vendor documents and pxx's own
history. Sources are listed at the end.

| Finding | Change to this plan |
|---|---|
| A test run over 47 past fixes found 22 clean cases, and 13 of those come from one two-day burst of work | PC1 limits that burst and has a named case list |
| The top listed systems now reproduce about 90% of reported bugs on a public benchmark; early 2025 entries managed 14% to 38% | The idea is plausible. The open question is whether the *local* checker is good enough, so PC1 tests that first |
| Large models from different companies still make many of the same mistakes | "Different family" is kept, but running the old and new code is what counts as evidence |
| Tests shipped with real fixes are sometimes too weak to reject wrong fixes | PC1 also measures check strength with small planted faults |
| Vision models tend to mark failed computer tasks as successes | A vision lane may raise a problem, never clear one |
| `pxx doctor` already makes a real tool-call request to the main and fallback models | P5 is smaller than first written; score lowered from 3.64 to 3.45 |
| The standard test-result format cannot say "incomplete" | PC2 keeps its own result type and exports to the standard one |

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
| 4 | H2 | Control node and both boards on one wired switch | 4 | 2 | 3 | 5 | 3 | 5 | **3.55** | Owner action |
| 5 | P5 | `pxx doctor --fleet`: check every role lane too | 3 | 3 | 3 | 4 | 3 | 5 | **3.45** | Ready |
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
came first among all unblocked items 48% of the time (H1 24%). Among items that
can be built without the owner, it came first 73% of the time (P5 14%).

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
   and another model family. This reduces shared mistakes; it does not remove
   them, so a check must also be seen to fail and pass.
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
with the bug, and the regression test that shipped with it.

**What published work suggests.** On SWT-Bench Verified, a benchmark of this exact
task, the best listed systems reach 87% to 92%. Entries using the smaller GPT-5-mini
range from 62% to 78%, and GPT-4o entries from early 2025 from 14% to 38%. So the
model matters a great deal, and these are well-known public projects. A 20B local
model on pxx may do far worse:

- **Primary arm:** the local reviewer model. Its result decides PC1.
- **Reference arm:** one hosted model from a different family than the writer. It
  shows whether a failure belongs to the idea or to the local model. It cannot
  turn a failed primary arm into a pass.
- If only the reference arm passes, stop and ask the owner whether PC2 may use a
  hosted checker for public repositories.

**Is there enough material? Only just.** Every commit from 2026-07-19 to `bc6f8ee`
whose title mentions a fix, and which changed both `pxx/` and `tests/`, was run
twice: its new tests on its own code, then on its parent's code.

| Result | Commits |
|---|---:|
| Clean: tests fail on the parent and pass on the fix | 22 |
| Same, but some failures involve a missing name or type error | 16 |
| No new test function | 6 |
| Tests could not be loaded on the parent | 2 |
| Timed out | 1 |
| **Total** | **47** |

This screen used one current environment and matched tests by name. It does not show
that a case holds one behaviour. Several review-round commits hold many.

**Case selection**

1. Start with the 22 clean commits in the appendix. Then recheck the 16, newest
   first: a case counts if the bug can be shown through an interface the parent
   already had.
2. A case is one behaviour, not one commit. Take at most two from any commit.
3. Put no more than 10 of the 20 locked cases from the 2026-10-17 to 18 burst.
   Those fixes share authors, files and context, so they are not independent.
4. A case qualifies if the parent installs, the shipped test fails on the parent
   and passes on the fix, and it runs offline.
5. Record every rejected candidate and why. Do not pick by expected difficulty.
6. Use 10 for tuning. Draw the other 20 with a recorded random seed, lock them by
   hash, and do not open them until the instructions are frozen. No commit may
   supply cases to both sets.
7. If 30 cannot be found, stop and say so. Do not lower the count. A second locked
   set is unlikely to come from this history, so a revision would need new fixes.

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
both models and their instructions before opening the locked cases. A win by one
or two cases passes this rule but is not evidence that separate roles are better.

**Also measure, without a pass mark: check strength.** For each caught case, make up
to five small faults in the fixed lines, such as a flipped comparison or a
removed guard. Count how many the checks notice. Discard faults that change no
behaviour, and have a person confirm each discard, because automatic detection of
those is unreliable. A check that catches only the original bug is brittle.

**Isolation.** Give the check author an exported source tree with no `.git`, no
network and no `CHANGELOG.md`. Search its transcript for the fix commit, the name of the
shipped test, and any attempt to fetch the project from outside. The project address
alone is not a leak, because the source tree contains it. A leaked case counts as a
miss and is reported separately, so the locked set always stays at 20. If three or
more leak, the isolation failed: the run is invalid and proves nothing either way.

**Pass, on the 20 locked cases**

- At least 16 caught.
- No more than 1 good fix rejected.
- More caught than either baseline.
- Median human reading time per case is no higher than reading the diff alone.

**Every other result has a set outcome:**

| Result on the locked cases | Outcome |
|---|---|
| Three or more cases leaked | Invalid; fix isolation and use a fresh locked set |
| Fewer than 12 caught, or 4 or more good fixes rejected | Stop |
| Does not beat both baselines | Stop; the extra role adds nothing |
| 12 to 15 caught, or 2 or 3 good fixes rejected | Revise once |
| Only the reading time fails | Revise the presentation once |

Take the first row that applies. A revision needs a fresh locked set, never the
opened one. If the second run does not pass every mark, stop.

**What this can and cannot show.** 16 of 20 is an 80% catch rate, but the 95%
range is roughly 58% to 92%. One rejection in 20 does not prove the true rate is
under 5%. The rule is also strict on luck:

| If the true catch rate is | Chance of reaching 16 of 20 |
|---:|---:|
| 60% | 5% |
| 70% | 24% |
| 80% | 63% |
| 90% | 96% |

If the true rejection rate is 5%, the "no more than 1" rule passes 74% of the time.
Related cases carry less information than independent ones, so real uncertainty is
wider than these figures. It is a screen for whether to build PC2, not a public accuracy claim.
pxx is public, so a model may have seen a fix in training. Prefer fixes newer
than the model's stated cutoff and report the two groups separately.

**First session, in order**

1. Settle the 30 cases and write one neutral statement for each.
2. Build the runner. Prove it on three tuning cases using the shipped tests: it
   must report "caught" for each, and "missed" for an empty test.
3. Freeze the scoring table and runner, then tune on the 10 cases only.
4. Freeze instructions, model names and settings. Then open the locked set once.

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

**Export format.** Do not invent a wrapper. Keep pxx's own bundle as the record, and
export it as an in-toto Statement v1 so other tools can read it. The standard
`test-result/v0.1` type describes one run and allows only `PASSED`, `WARNED` or
`FAILED`. So:

- Export two statements, one for the old commit and one for the new. The old one is
  expected to say `FAILED`.
- Never turn "not checked" into `WARNED`. That type defines a warned test as one
  that passed. If anything is incomplete, refuse the export.
- A hash shows that a file changed, not who wrote it. Signing is a later, optional
  extra so the core keeps its dependency limit.

**Check strength.** Report planted faults noticed out of planted faults tried. Show
it beside level 3; do not let it raise the level.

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
- **Cause:** `config.py:536` applies `str(...)` to whatever `model` holds. The same
  pattern is used for `provider`, `base_url`, `api_key` and `test_command`.
- **Change:** raise `ConfigError` when it is not a string, and show the correct
  form. Check the other string settings for the same fault.
- **Care:** never print the rejected value of `api_key`. A user whose file "works"
  today with a number will now see an error, so note it in the changelog.
- **Pass:** tables, lists and numbers are refused; valid files are unchanged. Tests
  go in `tests/test_config.py`.

### P2. Use the server's reported context size

- **Today:** the table gives `qwen3.8-27b` 32,768 tokens through the `qwen3`
  prefix. The server offers 49,152. `DESIGN.md` says probed data wins, but the
  code never reads the reported limit.
- **Cause:** `_extract_openai_models` keeps only the model names, and
  `ModelRegistry.register` then fills in the table's figure.
- **Change:** keep `max_model_len` when probing and prefer it over the table.
  Ignore missing, zero, negative or non-numeric values.
- **Limit:** nothing in the runtime uses this figure yet, so the benefit today is
  a true contract, not longer context.

### P3. `resolve_model` skips servers without the model

- **Today:** a server that lists several models is accepted even when the
  requested one is absent. A later server that has it is never chosen.
- **Change:** prefer the first server that lists the model. Keep the current
  single-model correction only when no server has an exact match.
- **Already covered:** `pxx doctor` reports this case as a failed model check.
- **Limit:** no caller was found inside pxx. It is a documented helper, so fix it
  or remove it from the docs.
- **Also settle:** `DESIGN.md` says vLLM is tried before Ollama; this code
  follows configured order.

### P4. Wire or warn about idle role lanes

- **Today:** six lanes are accepted. The reviewer and plan lanes are read. No
  reader was found for `author`, `fast`, `verify` or `embed`.
- **Change, first step:** warn when a configured lane has no reader.
- **Change, second step:** give `verify` one use: an advisory look at a
  screenshot. It may add a finding. It may never approve. A 2026 benchmark found
  that even strong vision models lean towards calling failed runs successful.
- **Do not** connect the others until something needs them.
- **Pass:** a test server receives a request for each connected lane; each
  unconnected lane produces one warning.

### P5. `pxx doctor --fleet`

- **Today:** doctor probes the main and fallback models, checks that each is
  served, and sends a real tool-calling request to each. It also warns when the
  reviewer is the author's own model. All of these are warnings.
- **Gap:** role lanes are never contacted, so a dead reviewer looks healthy. The
  independence warning compares model names, so two sizes of one family pass it. A
  slow first load can exceed the fixed 15-second limit and look like a fault.
- **Change:** probe each configured role lane. The reviewer needs a short text reply;
  `embed` needs a non-empty vector; other text lanes need a completion. Report lane,
  requested model, served model, first response time and context limit.
- **Reuse** `_endpoint_checks` and `_tool_calling_check`. Do not write a second probe.
- **Details:** allow a longer first try for a cold model. Accept a reasoning-only
  reply if the server counts generated tokens. Run one request at a time per
  server. Never print keys, and hide addresses in shareable output.
- **Also warn** when author and reviewer share a family, using a family name set in
  config. Guessing it from a model name would be wrong too often.
- **Exit:** with the fleet option, 0 when all required lanes work and 2 when one does
  not. Plain `pxx doctor` keeps its present behaviour.
- **Pass:** catches a reviewer that lists a model but cannot generate, one that
  serves a different model, and one that hangs. Tests go in `tests/test_doctor.py`.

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

The 20B reviewer and the 14B tenant do not fit together on a 16 GB card. Try these
in order and stop at the first that passes:

1. **Fixed hours.** Nothing to build. Reviews outside the window wait.
2. **Unload after use.** Ollama can release a model at once with `keep_alive: 0` on its
   own API, or for every model with `OLLAMA_KEEP_ALIVE`. pxx uses the
   OpenAI-style API, so set it on the server or send one unload call afterwards.
3. **Put the tenant to sleep**, if it runs on vLLM. Level 1 sleep moves the weights to
   system memory. It needs enough free RAM and vLLM's development mode, whose
   control endpoints must never be reachable from other machines.
4. **A smaller reviewer.** Only if it passes the same calibration set.

Whatever the choice, one lock decides who holds the card, and the tenant wins.
Measure swap time,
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
versions.

**Which image?** Use the newest JetPack 7.2 point release on both. It is the first
JetPack 7 line to support Orin, and both boards must be flashed anyway. Before
wiping anything, confirm that the planned inference packages support it. If they
do not, put the same JetPack 6 release on both. Matching matters more than new.

Known issues in NVIDIA's Jetson Linux 39.2.0 notes that matter here:

- Installing from the ISO keeps an Orin Nano's old power profile, so it may not be
  in Super mode. Flash from a Linux host instead, then check the mode.
- Rebooting an Orin Nano 8 GB in 7 W mode can crash, mainly with a display attached.
  Return to the maximum mode before a reboot.
- Asking for more GPU memory than exists can reboot the board. Set a limit and treat
  a reboot during a run as a failed run.

Check the notes for the exact point release used; some of these may be fixed.

**Pass:** the two version lists match, including power mode after a cold start.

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
Build the TensorRT engine on each board from the same ONNX file, and compare the
ONNX hash, not the engine files. No A/B result counts before this passes.

### J3. First reflex

1. Use the existing search-based Tetris planner as the teacher.
2. Train a small network, first on the exact board state, then on pixels. This
   separates bad seeing from bad deciding.
3. Add states the student reaches by its own mistakes, labelled by the teacher.
   Training only on the teacher's games fails here, because one mistake leads to
   boards the teacher never shows. This method is known as DAgger.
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
**What that can detect.** With 80% probability, 100 paired games at this interval find
a gain of about 0.4 standard deviations of the paired difference. Finding 0.27
takes 200. Measure that spread on separate pilot seeds, using a few real changes
against the current version. The A/A test cannot supply it, because two identical
models may show no difference at all. Then set the number of games once, before the
first attempt.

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

## How much a clean run proves

If nothing goes wrong in a number of independent tries, the true failure rate could
still be this high (95% limit):

| Clean tries | Failure rate could still be |
|---:|---:|
| 20 | 14% |
| 100 | 3% |
| 1,000 | 0.3% |
| 100,000 | 0.003% |

Repeated moves in one game are not fully independent, so read these as best cases.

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

| 2026-12-22 | The local checker decides PC1; a hosted one is for reference | The published results come mostly from large hosted models |
| 2026-12-22 | P5 reduced to role lanes | Doctor already tests the main and fallback models |

**Scoring audit, 2026-12-22 (second pass):** P5 3.64 to 3.45, LTV 4 to 3, because most
of its value already exists in `pxx doctor`. It moves from rank 4 to rank 5. PC1
was reviewed and left at 3.82: outside results make success more likely, while the
thin case list makes it more work.

**Scoring audit, 2026-12-22:** first scoring of all 22 items. No earlier scores to
compare. When a score changes, add the old value, new value, factor and reason here.

## Appendix: PC1 candidates

**Clean, before October 2026 (9):** `5f407020`, `b70d75b1`, `de622694`, `0b31b4dd`, `15a59ca7`, `7a0c4a1b`, `d07fcaad`, `020fa0e0`, `c7610aae`

**Clean, 2026-10-17 to 18 (13):** `24676d93`, `387f8622`, `5419ab0b`, `727e668b`, `9c25e09e`, `c2cfe1ee`, `ccb7dadc`, `e560da72`, `fb26e781`, `1781af16`, `6321f356`, `93f5a124`, `f867202f`

**Recheck by hand (16):** `ad5c3d64`, `17027791`, `6b20f400`, `8921e1ee`, `d83da841`, `456af35c`, `11296c07`, `19033453`, `468556e6`, `606122c7`, `6450560d`, `7cf128f8`, `c6c593d2`, `d419d6e8`, `83049c22`, `bc6f8ee7`

Do not write here which cases are locked.

## Sources

Read on 2026-12-22. For papers, only the abstract was read unless noted. Benchmark
entries are as listed by the site and were not reproduced.

| Used for | Source |
|---|---|
| Writing checks from a bug report | [SWT-Bench paper](https://arxiv.org/abs/2406.12952), [leaderboard](https://swtbench.com/), [TDD-Bench Verified](https://arxiv.org/abs/2412.02883) |
| Shipped tests can be too weak | [UTBoost](https://arxiv.org/abs/2506.09289) |
| Tests can copy the code's mistakes | [On the risk of coding before testing](https://arxiv.org/abs/2607.05139), [Design choices in test generators](https://arxiv.org/abs/2412.14137) |
| Different models share mistakes | [Correlated Errors in Large Language Models](https://arxiv.org/abs/2506.07962) |
| Planted faults, and spotting harmless ones | [Mutation-guided tests at Meta](https://arxiv.org/abs/2501.12862) |
| Vision judges are lenient | [OSReward](https://arxiv.org/abs/2607.28609) |
| Reusing hidden tests | [Holdout reuse](https://arxiv.org/abs/1506.02629) |
| Training on the student's own mistakes | [DAgger](https://arxiv.org/abs/1011.0686) |
| Proof export format | [in-toto test-result type](https://github.com/in-toto/attestation/blob/main/spec/predicates/test-result.md), specification read |
| Releasing GPU memory | [vLLM sleep mode](https://docs.vllm.ai/en/latest/features/sleep_mode/) (v0.27.1 text read; newer versions may change level 2), [Ollama FAQ](https://github.com/ollama/ollama/blob/main/docs/faq.mdx) |
| Board software | [Jetson Linux 39.2 release notes](https://docs.nvidia.com/jetson/archives/r39.2/ReleaseNotes/Jetson_Linux_Release_Notes_r39.2.pdf) |
