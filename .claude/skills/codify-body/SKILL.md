---
name: codify-body
description: Codified dynamic workflow. Discovers every currently-failing test module in this repo, fans out an implementer/reviewer maker-checker pair per candidate in parallel isolated worktrees, and reports a PASS/FAIL verdict for each — one command, no step-by-step prompting.
---

# Codify the Body

Project 5 of the Loop Engineering practice track. Concepts: dynamic workflows
(the body of one beat), worktree isolation, maker-checker.

This is Project 4's fix-loop, generalized to run over **several candidates at
once** instead of one, as a single re-runnable unit. It has no memory of its
own: it discovers candidates fresh from `pytest` every time it runs and
writes nothing to disk between runs. That is deliberate — see "Not a loop"
below.

## Steps

1. **Discover candidates.** Run `pytest -q` in this repo's root. Each failing
   test module under `tests/` (e.g. `tests/test_math_util.py`) is one
   candidate. Its matching source file lives in `candidates/` (e.g.
   `candidates/math_util.py`); `pytest.ini` puts `candidates/` on the
   Python path so the plain `from math_util import ...` imports resolve.

2. **Fan out — implementer per candidate, in parallel.** For every candidate,
   in the same message (true parallel dispatch, not sequential):
   - Create an isolated worktree on a new branch **inside this repo's own
     tree**: `git worktree add ./.worktrees/<candidate>-work fix/<candidate>`
     (never a filesystem sibling — this repo's parent directory is the
     *parent* git repo).
   - In that worktree, read the failing test(s) to understand expected
     behavior, then patch the source file with the minimal, targeted,
     root-cause fix.
   - Run `pytest -q` inside the worktree until that candidate's test(s) pass.
   - Leave the fix as an uncommitted working-tree diff.

3. **Fan out — reviewer per candidate, in parallel.** For every candidate,
   spawn a fresh subagent (Agent tool) with no shared context — it must not
   see the implementer's reasoning, only:
   - The diff: `git -C ./.worktrees/<candidate>-work diff`
   - The original failing test and what it verifies
   - These PASS criteria:
     1. The previously-failing test(s) now pass, and nothing else regresses.
     2. The diff is minimal and targeted at the actual bug — no unrelated
        changes.
     3. The fix addresses the root cause, not just the specific
        numbers/inputs the test happens to check (reject test-gaming).
   - The reviewer replies with exactly `PASS` or `FAIL: <specific reasons>`.

4. **Collect verdicts and report.** Print one line per candidate:
   `<candidate>: PASS` or `<candidate>: FAIL — <reasons>`.
   - **On PASS:** commit the fix inside that worktree. Per this repo's
     standing rule, never run `git push` yourself — hand the user the exact
     commands:
     ```
     cd .worktrees/<candidate>-work
     git push -u origin fix/<candidate>
     gh pr create --title "<short bug description>" --body "<what was broken, what changed, reviewer's PASS rationale>" --base main
     ```
   - **On FAIL:** leave the worktree in place for inspection. Do not commit,
     push, or open a PR for that candidate.

5. **Cleanup.** Once the user confirms each PR is open (or is done
   inspecting a FAIL), remove that worktree:
   `git worktree remove ./.worktrees/<candidate>-work --force`

## Not a loop

This skill is the **body of one beat**, not a loop. Confirm it by running it
in a fresh session after this one: it will not remember which candidates it
already saw, what verdicts it gave, or which PRs are already open — it just
re-runs `pytest -q` and starts over. To turn this into an actual loop it
would need two things this skill deliberately does not have:

- a **heartbeat** to fire it on its own (a Routine, `/loop`, or cron), and
- a **progress file** its agents read at the start and write at the end, so
  a later run knows what an earlier run already did.

## Done-when

- One invocation of this skill runs the whole draft-and-review body — several
  candidates, isolated checkouts, a verdict for each — with no step-by-step
  prompting.
- A fresh session invoking it again shows no memory of the previous run.
