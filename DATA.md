# Data dictionary

All CSV files use UTF-8 and a header row. Read the five-character masks as text to preserve leading zeros. Each line of [trees.jsonl](data/trees.jsonl) is an independent JSON object. Very large counts are decimal strings. Convert them to arbitrary-precision integers before computing ratios.

## State and edits

A site is a vertex. The root starts at a known value. A nonroot site may be unset or hold one of `q` labels. A read takes the nearest assigned value on the path toward the root. Writes can set any site. At most `k` operations may clear a single nonroot site, including an already unset one. Only reads at the specified observers count. A state is protected when the decoded message preserves the readings under every permitted sequence.

## Enumeration and held-out repositories

- [widths.csv](data/widths.csv) counts settings with all states distinct, a merge without bit savings, or a saving of at least one bit. These three counts sum to `partitions`. The overlapping count `at_minimum_classes` records settings attaining the minimum class count for their parameters. Table I uses `q=1`. The same 537 settings recur for each pair of parameters, with up to six optional sites.
- [editorconfig.csv](data/editorconfig.csv) gives the pinned commit, total and nested C# files, selected groups, and tests of four keys per group. For each test, a declaration was missing locally or at its ancestor, values were unequal, or equal values split under a synthetic parent edit. The last category is separated into `ordinary` and `boundary` cases. A boundary stops upward lookup. Removing the file also removes that boundary, whereas clearing just the key preserves it.

## Logger trees and messages

Join the four logger files on `id`. [sources.csv](data/sources.csv) identifies the public project, fixed revision and Git blob. Within each group one occurrence was kept per distinct XML blob. Group A came from exploratory sampling of Apache projects. Group B was specified after inspecting group A. Both groups used a November 30, 2026 UTC cutoff. Only projects contributing eligible trees occur here. This is a targeted sample.

[trees.jsonl](data/trees.jsonl) provides the following fields.

| Field | Interpretation |
| --- | --- |
| parents, state | Indexed from zero. The parent of root 0 is −1. A state of 0 means unset, 1 is the root label, and 2 through 7 distinguish the other possible labels. Child order follows the numerical vertex order. Names and literal levels are omitted. |
| sites, leaves, assigned | Nonroot vertex count, leaf count and number of explicit nonroot assignments in the recorded file. |
| classes, states, bits | Number of classes, number of initial states and experimental bit budget. With leaf reads and one clear, the budget is one below the bit length of `int(classes) - 1`. There are `8 ** sites` initial states. |
| size_count, order_counts | Exact numbers of protected states for decreasing class size and each sibling order. The four orders use original order, reverse order, or stable increasing or decreasing subtree size. |
| maximizers | All sibling orders with the highest protected count for this tree. |
| size_safe, order_safe | Whether the recorded snapshot is protected by each method. For the baseline the check requires every tied maximizer to protect it. |
| initial_leaf_errors | Number of incorrect leaf readings before any edits after decoding in size order at this budget. |

Average the per-tree ratios of protected states to total states. Pooling the numerators and denominators would put most weight on the largest trees. Count recorded successes separately. The uniform protocol allows leaves to be unset even though the sampled leaves initially have assignments.

[encodings.csv](data/encodings.csv) has nine records per tree. `leaf`, `named` and `all` observe maximal names, declared names and all prefixes, respectively. Each observation set has clear budgets 0, 1 and 2. In bits, `split` uses full storage or independent paths per root branch, `segments` uses segments, `choice` adds segment choice per branch, and `joint` codes the shared tree. Each width covers all admissible inputs. Table IV uses leaf observations with one clear.

[controls.csv](data/controls.csv) uses leaf observations and one clear. `retained` counts explicit nonroot assignments surviving pruning. `paths_bits` codes independent paths. The `leaf` and `support` pairs assume that all leaves are assigned or all assigned positions are known, respectively. Within each pair, `full` represents the initial state and `rank` represents its behavioral class. The two sparse columns use one presence bit per optional site plus a base-seven integer containing the labels before and after pruning. Sum `(bits + 7) // 8` over files to obtain per-file padded storage.

## Chain and timing controls

- [chains.csv](data/chains.csv) gives a chain of `m` optional sites with one endpoint observer. Each diagnostic word writes a different value at a nonterminal site and clears up to `k` deeper sites in increasing depth order. `safe` counts masks that pass all words. `incorrect_reads` counts wrong final reads over all mask and word pairs. Table V selects `m=12, k=1`.
- `no_presence` predicts no marks. `constant_best` predicts the deepest possible `k+1` marks. `one_less` keeps up to the deepest `k`. `shallow` chooses the shallowest `k+1`. `suffix` retains the last sites within the bit budget and fills earlier positions with zeros. `exact` ranks the deepest up to `k+1`, `explicit_ids` stores their positions directly, and `raw` uses a full bitmap.
- [interval_cost.csv](data/interval_cost.csv) gives the median time in microseconds over nine rounds for block, interval and chain-specific colex methods with 32 shared inputs per condition. [budget_cost.csv](data/budget_cost.csv) measures size ordering one bit below the minimum using 64 inputs. `balanced` denotes a binary tree filled by level. `extra_slots` counts suffix coefficients and split prefixes. The last two fields count queries across all 64 decodes. Build includes disposal. Coding times are per message. Timings are measurements on CPython 3.9.6, Darwin arm64, and depend on the implementation and machine.

## Model responses

[models.csv](data/models.csv) summarizes 256 local Llama 3 8B Instruct calls, split evenly between digits and named fields. The model used quantization Q4_0, seed 42, temperature 0 and a 2,048-token context. Ordered histories visit five sites once each. Update histories first set opposite values and then restore targets, changing order and length together. The writer was asked for all assignments or the deepest two. Exact matches compare the requested output. Equivalent responses preserve the target behavior. Token counts are totals over 32 calls per row.

[masks.csv](data/masks.csv) reuses the 128 field responses. Each record has a history, writer rule, postprocessing method and three five-bit masks in shallow-to-deep order. A one denotes an explicit assignment equal to the initial root value. The true mask is the target, the raw mask encodes the extracted state, and the output mask is what remains after postprocessing. Four methods per response give 512 rows. The 32 targets recur across conditions.

For each target, write 2 at one of six sites including the root, then clear one of five nonroot sites. Count mismatches in the six distinct post-write reads, the 30 post-clear reads and the 30 traces with an error at either step. `equivalent` is one when all reads agree. `lost_vs_two` and `fixed_vs_two` count changes relative to the deepest-two policy. [ablation.csv](data/ablation.csv) sums these values by history, rule and method. Selection after extraction cannot restore missing evidence in general.
