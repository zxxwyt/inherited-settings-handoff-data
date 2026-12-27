# Inherited settings at agent handoff

Research data for *How Many Bits Do Coding Agents Need to Hand Off Inherited Settings?* by Xianxian Zou.

A coding agent reports that a file uses two spaces for indentation. If the project default changes, will this file follow? An inherited value and a local assignment can look identical today and behave differently after an edit. These data measure the bits needed to preserve future reads and the effects of extracting or dropping assignments.

## Check the main results

Download the [v1.0.0 archive](https://github.com/zxxwyt/inherited-settings-handoff-data/archive/refs/tags/v1.0.0.zip), extract it, and run the following command from the directory containing this README. The checker uses Python 3.9 or later and only the standard library. It reads local files without network access.

```sh
python3 -B verify.py
```

| Comparison | Result | Unit of analysis |
| --- | --- | --- |
| Size order vs. the best of four sibling orders | 93.65% vs. 92.25% | Mean fraction of initial states protected, weighting each tree equally |
| Same comparison on the recorded assignments | 53 vs. 70 | Protected snapshots out of 70 |
| Branch choice vs. shared tree | 375 vs. 364 bytes | Sum after rounding each of 70 complete codes up to a byte |
| Sparse format before and after pruning | 333 vs. 332 bytes | Recorded assignments with a variable-length representation |
| Raw output, deepest two marks, deepest one, empty | 92, 92, 15, 4 | Matches among the same 128 structured model outputs |

The first two rows use one bit below each tree's minimum error-free width. The third row uses the complete codes. The best sibling order is chosen by uniform coverage before checking the recorded assignments. The ordering that gives higher uniform coverage misses 17 recorded configurations. The model study uses synthetic edits and measures read accuracy. End-to-end coding performance remains untested.

## Find the data

| Manuscript | Data | What each row represents |
| --- | --- | --- |
| Table I | [Width enumeration](data/widths.csv) | A label count and clear budget on 537 small tree and observer settings |
| Table II | [EditorConfig](data/editorconfig.csv) | One of eight held-out .NET repositories at a fixed revision |
| Tables III–IV | [Sources](data/sources.csv), [trees](data/trees.jsonl), [encodings](data/encodings.csv), [controls](data/controls.csv) | One of 70 logger snapshots, with separate rows for each observation set and budget in the encoding comparison |
| Table V | [Chain ablations](data/chains.csv) | A chain length, clear budget and strategy |
| Tables VI–VII | [Interval costs](data/interval_cost.csv), [budget costs](data/budget_cost.csv) | Timings and counts per experimental condition |
| Table VIII | [Model outcomes](data/models.csv) | One response format, edit history and requested rule, with 32 target states |
| Section VIII | [Five-site masks](data/masks.csv), [aggregates](data/ablation.csv) | Four postprocessing choices per structured response, with grouped error counts |

See the [data dictionary](DATA.md) for units, protocols, aggregation rules and scope. [SHA256SUMS](SHA256SUMS) records the 12 data file digests. The checker replays the five-site reads and recalculates summaries from the released records. It does not run the model, rebuild upstream projects, regenerate the coding algorithms or repeat timing measurements.

## Cite this dataset

Xianxian Zou. *Inherited settings at agent handoff*. Research data, version 1.0.0. [GitHub release](https://github.com/zxxwyt/inherited-settings-handoff-data/releases/tag/v1.0.0).

This release contains selected derived observations and measurements. The upstream configuration files, raw prompts and transcripts, model weights, and full experimental code are outside this release.
