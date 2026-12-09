# Independent replay attempt: 9 December 2026

- Author's source commit:
  `554e0aca60b41334032a737a14f9c8daa82a2a4f`.
- Official Lean binary: 4.33.1, commit
  `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`, x86_64 Linux.
  The downloaded release archive matched the digest in the official
  release metadata:
  `890afd185370f85666025b83f89184b4f4b339136f8c96167b69cfb62aecaf235`.
- The author's Mathlib revision
  `0df444a360eaa60ab8c11dca51a86af692955474` was checked out by Lake.
  Its cache tool retrieved and unpacked 967 artifacts for the imports
  of this project.
- A first local parallel build did not finish. The Lean subprocesses
  for `Scalar` and `Layouts` exited with code 137. This is a process
  termination, not a reported mathematical or Lean checking error.
  A sequential attempt prioritizing `Scalar`, then `Layouts`, then
  `StarInterval` is the next replay path. No successful complete
  build, axioms receipt or fresh kernel replay is claimed here.
- Two independent inventory classifiers agreed on 2,290 star-scope
  graphs and 158 other graphs among 2,448 open unconditional IDs.
  This confirms class membership, **not an exclusion**, while the
  external replay on this machine is incomplete.

## Separation from the XILONAI register

The sequential build checked `Scalar`, then terminated in `Layouts` with
exit code 137. A local diagnostic attempt to split that module's finite
computation was stopped at the project owner's direction. Neither star nor
general replay finished. This record remains external-only even if the
external proof is subsequently confirmed; no ID is removed from the
independent register on that basis.
