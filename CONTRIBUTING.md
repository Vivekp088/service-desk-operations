# Contributing to Shift Desk

[Setup](README.md) · [Browser checks](web/test.cjs) · [Security](.github/SECURITY.md) · [Illustrated case study](docs/case-study/README.md)

## Departure with unresolved dependencies

Use the practice departure case. Try to offboard a staff member who holds an asset and owns open work.

**Expected result** — Resolve one dependency and retry. The remaining dependency should still block departure. Transfer the work and reconcile the asset before completing offboarding.

**Regression to try** — Check the history for the new owner and asset reference. Attempt an invalid staff reference in a separate test and inspect the rejection.

## Reproduce the checks

Run from the repository root after following the setup in the README.

```sh
node --test web/test.cjs
```

On December 28, 2026, at [079c311](https://github.com/Vivekp088/service-desk-operations/tree/079c311c9b5f9e890c42f91ecc728c92fd67a92e), Node 24.24.0 passed 6 checks with no skips in the browser model suite.

Use fictional staff and asset IDs. This exercise does not provision accounts or revoke real access.

## Submit a change

Include the smallest synthetic input that demonstrates the problem, the expected and actual outcomes, and a regression test. Record the runtime version and any skipped checks. For UI changes, include a keyboard walkthrough and check the narrow layout. Identify the tested commit separately from the public demo, which may be pinned to an earlier revision.
