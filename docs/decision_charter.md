# Decision charter: RPG game mode

## Stakeholder and decision

 - **Decision owner:** Product Director (the professor).
 - **Advisers:** development/operations, marketing, and finance leads.
 - **Analyst:** prepares the comparison and recommendation.
 - **Decision:** choose the planned Steam PC RPG's mode from three live options:
 single-player, co-op, or MMORPG (operationally classified as MMO in the data).
 - **Decision cadence:** review intermediate findings with the Product Director
 every two weeks.
 - **Deadline:** deliver the final recommendation by January 17, 2027.

## Analytical question

Among RPGs released on Steam PC from 2016 through 2026, which of the three
modes is most associated with the estimated ownership reach, and what does
that evidence suggest for the planned game's mode?

## Testable sub-questions

 1. For each mode, what proportion of games with usable owner estimates have at
 least 30,000 estimated owners in each source snapshot?
 2. Do the reach-rate rankings differ between the 2016-2020 and 2021-2026
 release periods?

## Data and operational definitions

Use the FronkonGames and Hubert Steam game snapshots documented in
[`../datasets/raw/README.md`](../datasets/raw/README.md). These are snapshots,
not a time series. Reconcile the two sources and analyze the match rate and
conflict rate. FronkonGames values are preferred in the merge and Hubert values
are filling missing fields, as documented in [exclusions](exclusions_and_preference.md)
and [data contract](data_contract.md).

Applying the project definitions in [`project_charter.txt`](project_charter.txt):

 - Eligible games are labeled RPG in the source and have a release year from
 2016 through 2026, inclusive.
 - Classify games into MMO first, then co-op, then single-player from the
 available Steam genres, categories, or tags. Exclude and count records without
 a clear mode.
 - Use the lower end of each estimated-owner range. Treat estimates of at least
 30,000 as high reach. Record and report excluded games.
 - A reach rate is the count of high-reach games divided by the count of games
 with usable owner estimates.

Record source retrieval dates and file hashes. Profile row and column counts,
types, missing values, duplicate rows and IDs, and valid release-date coverage
before analysis. Report exclusions and missing data so the analyzed population
is auditable.

## Success criteria and decision rule

The deliverable succeeds if it provides a reproducible comparison of
all three modes, reports the eligible and usable counts and reach rates by mode
and release period, answers the sub-questions, documents exclusions and
limitations, and is delivered by January 17, 2027.

Call a mode the popularity leader only if:

 1. each mode has at least 30 games with usable owner estimates in each source;
 and
 2. that mode's reach rate is at least 20% higher than each alternative's reach
 rate in both sources.

Check whether the mode ranking changes between the two release periods. If
the minimum counts are not met, or no mode meets the 20% rule in both sources,
the comparison is inconclusive.

## Non-goals

These are explicitly not the goals of this project:
 - Estimating active players, verified sales, revenue, profitability, or market
 size.
 - Inferring causal effects of game mode or predicting the planned game's
 performance.
 - Generalizing beyond Steam PC RPG releases in the specified period.
 - Choosing platform expansion, pricing, business model, budget, or marketing
 strategy.
 - Collecting target-player usability feedback.

## Analysis plan

 1. Load the documented source snapshots and profile them.
 2. Parse dates, owner ranges, and genre/category/tag fields into a compatible
 format and merge into a single dataset.
 3. Calculate eligible counts, usable-estimate counts, high-reach counts, reach
 rates, and median lower-bound owner estimates by mode and release period.
 4. Compare source rankings and period rankings, apply the decision rule, and
 report whether evidence is conclusive.
 5. Compile and report final findings by January 17th, 2027.
