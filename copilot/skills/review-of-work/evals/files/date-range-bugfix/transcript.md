# Agent session excerpt: monthly report missing last-day events

Fixture for review-of-work evals. Condensed agent history; tool output trimmed.

## User

The November activity report is short. Support says orders placed on
November 30 are missing. Can you find out why and fix it?

## Agent

Reproduced with `start=2026-11-01`, `end=2026-11-30`. The report returns 412
rows; a direct count for the month returns 437. All 25 missing rows have
`occurred_at` on 2026-11-30 after 00:00:00 UTC.

Suspects checked:

1. **Timezone conversion.** Request logs show both bounds already in UTC and
   `occurred_at` is `timestamptz` stored in UTC. A row at 2026-11-30T00:00:00Z
   *is* returned; one at 00:00:01Z is not. Ruled out as the cause.
2. **Pagination cutoff.** Report uses a single query with no LIMIT. Ruled out.
3. **Inclusive upper bound at midnight.** `buildRangeQuery` parses `end` as
   `2026-11-30T00:00:00Z` and filters `occurred_at <= $2`, so anything after
   midnight on the end date is excluded. This matches all 25 rows.

Why it escaped: existing tests only assert that invalid dates throw. No test
uses an event with a time of day on the end date.

Options:

| Option | Notes |
| --- | --- |
| A. `<= end 23:59:59.999` | Small change, but depends on timestamp precision; Postgres stores microseconds, so 23:59:59.9995 would still be dropped. |
| B. Half-open `< start of next day` | Precision-independent; standard pattern. Changes the SQL operator. |
| C. Cast to date: `occurred_at::date <= $2` | Correct, but defeats the `occurred_at` btree index; report scans ~40M rows. |

Chose B. Decisive: correct at any precision and keeps the index usable.
Accepted trade-off: the `RangeFilter` comment still says `end` is inclusive
while the SQL is exclusive internally; documented in the function comment.
Also added a guard for `end < start`, which previously returned an empty
result silently.

Did not change the reports UI or the CSV export, which call the same
function.

## Verification

Ran `npm test -- range-query`: see `test-output.txt`.
Re-ran the November report against the staging replica: 437 rows.
Did not run the full test suite or check the CSV export path.
