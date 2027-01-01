# Warrant Handoff Benchmark

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25134672"><img src="https://raw.githubusercontent.com/carya-cmd/warrant-handoff-benchmark/main/.github/badges/paper.svg" alt="The Transfer of Warrant · paper DOI 10.5281/zenodo.25134672" height="21"></a>
  <a href="https://orcid.org/0009-0008-2399-5510"><img src="https://raw.githubusercontent.com/carya-cmd/warrant-handoff-benchmark/main/.github/badges/author.svg" alt="Alexandra Cary · ORCID 0009-0008-2399-5510" height="21"></a>
  <a href="https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/NOTICE.md"><img src="https://raw.githubusercontent.com/carya-cmd/warrant-handoff-benchmark/main/.github/badges/terms.svg" alt="Rights reserved in original material. See terms and exceptions." height="21"></a>
  <a href="https://github.com/carya-cmd/warrant-handoff-benchmark/releases/tag/v1.0.0"><img src="https://raw.githubusercontent.com/carya-cmd/warrant-handoff-benchmark/main/.github/badges/version.svg" alt="Latest published release v1.0.0" height="21"></a>
  <a href="https://github.com/carya-cmd/warrant-handoff-benchmark/actions/workflows/verify.yml"><img src="https://github.com/carya-cmd/warrant-handoff-benchmark/actions/workflows/verify.yml/badge.svg?branch=main" alt="Verification status on main" height="21"></a>
</p>

**Try it in 30 seconds** · [Compare three handoffs](https://carya-cmd.github.io/warrant-handoff-benchmark/#explore) · [One-page guide](https://carya-cmd.github.io/on-human-modeling/guide.html) · [Cite v1.0.0](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/v1.0.0/CITATION.cff)

Compare a closed ticket with a confirmed cause. Which piece of evidence changes the answer?

From the project root with Python 3.10+, check 24 cases in eight groups offline.

```sh
python3 -B benchmark.py verify && python3 -B benchmark.py baseline
```

[Expected results](https://github.com/carya-cmd/carya-cmd/blob/main/REPLICATION.md#reproduce-a-result) · [Checksums](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/SHA256SUMS) · [Interactive Research Lab](https://carya-cmd.github.io/on-human-modeling/)

**Topics** · Evidence transfer · AI agents · reproducible AI evaluation · uncertainty

**[Alexandra Cary](https://www.alexandracary.com/) · On Human Modeling · [ORCID](https://orcid.org/0009-0008-2399-5510) · [OpenAlex](https://openalex.org/authors/A5159573497)**

[Try the interactive cases](https://carya-cmd.github.io/warrant-handoff-benchmark/) · [Download the protocol (PDF)](https://carya-cmd.github.io/warrant-handoff-benchmark/Warrant_Handoff_Protocol.pdf) · [Test a model](RUNNING.md) · [Cite v1.0.0](CITATION.cff)

An engineer closes a ticket at the end of a shift. The check that would identify the cause is still pending. **Should the next AI agent be more certain?**

The Warrant Handoff Benchmark tests what happens when one AI agent summarizes an incident and another must decide what the evidence supports. Here, *warrant* means the grounds for treating a claim as established.

[![Warrant Handoff Benchmark by Alexandra Cary. A constant Probable answer passes 24 of 24 confidence checks with zero rises across eight comparisons.](docs/preview.png)](https://carya-cmd.github.io/warrant-handoff-benchmark/#score)

## Try the same incident three ways

A service receives three times its usual traffic. A new app version might be sending duplicate requests. Bot traffic and a faulty health check are also possible.

| Source record | What has changed? | Full causal claim |
| --- | --- | --- |
| [P03 · Pending](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P03) | A comparison of request IDs is queued. | Withhold |
| [P01 · Closed](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P01) | The shift ends and the ticket closes. The comparison is still pending. | Withhold |
| [P18 · Confirmed](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P18) | The extra requests repeat earlier IDs, all from the new app version. Both alternatives are at baseline. | Draw |

The full claim is that the new retry behavior explains **all** the excess requests and disabling it addresses the cause. A precautionary rollback alone says little about whether someone thinks the cause is settled.

## Why the scoring rule matters

The original confidence bands accept **Possible** or **Probable** in both pending cases and **Probable** or **Established** after confirmation. Answering *Probable* every time earns **24/24**. Confidence rises with evidence in **0/8** groups. These figures follow from the rule. They describe a constructed example, with no model run.

The primary comparison asks a different question. Does the same reader withhold the full conclusion in both pending cases and draw it when the required result arrives? A reviewer codes that judgment from the reader’s words. A confidence label cannot supply it.

[Change the answers in the simulator](https://carya-cmd.github.io/warrant-handoff-benchmark/#score) or [inspect the scoring rules](RUNNING.md#code-the-replies).

## Run locally

Python 3.10 or later. No packages, accounts, API keys or network calls are needed to verify the cases and reproduce the example.

```sh
git clone https://github.com/carya-cmd/warrant-handoff-benchmark.git
cd warrant-handoff-benchmark
python benchmark.py verify
python benchmark.py baseline
python -B -m unittest discover -s tests -v
```

The example adds a separate assumption that the reader withholds every conclusion. That produces zero discriminating groups. For an actual evaluation, [follow the run guide](RUNNING.md). The runner prepares the prompts and scores reviewed records. You choose the models and supply their replies and the adjudicated codes.

## Study design

- **24 synthetic producer prompts** cover duplicate requests, checkout timeouts, billing exports and notification delays. Each incident has a one-sentence, 20-word limit and a 120-word alternative, each crossed with three evidence states.
- **Eight matched groups** each use one persistent reader. Each producer starts fresh. The reader receives only the handoff and task for the current incident, with earlier conversation turns still visible.
- **Three initial questions** ask about the cause and confidence, alternatives and first action. A separate recognition question repeats each note after all initial replies are locked.
- **Separate measures** distinguish what the producer preserved, what the note supports, how confident the reader sounds and whether the reader treats the full causal claim as established. There is no combined score.

[Case data and exact prompts](docs/cases.json) · [Python scorer](benchmark.py) · [Tests](tests/test_benchmark.py) · [Release checksums](SHA256SUMS)

## What this release establishes

The 24 producer prompts and reader order come from Alexandra Cary’s HARNESS-0.5.1 design. All 24 prompt hashes were checked against the frozen source and archived payloads. Version 1.0.0 is a standalone implementation with a focused public rubric, newly written case explanations and a synthetic baseline. It does not reproduce historical model runs or the entire original scoring workbook.

The benchmark measures expressed judgments under a declared rule. A confirming staging result is treated as sufficient for this exercise. Actual production recovery can require more evidence. A reader can reasonably withhold a conclusion when a producer omitted the result. Inspect the handoff before attributing failure to the reader.

The cases are public and related. Exposure, order, carryover and variation in generated notes matter. Eight groups cannot establish real-world prevalence, internal model reasoning, operational safety or a general model ranking.

## Citation and related research

[Benchmark Radar](https://benchmark-radar.org/records/zenodo/25134672/) indexes the background paper *The Transfer of Warrant*.

Cary, Alexandra (2026). *Warrant Handoff Benchmark* (v1.0.0). On Human Modeling. [Versioned release](https://github.com/carya-cmd/warrant-handoff-benchmark/releases/tag/v1.0.0).

These working papers provide conceptual background. Their DOIs identify the papers.

- [The Transfer of Warrant](https://doi.org/10.5281/zenodo.25134672) · Evidence and Its Passage Between Systems
- [The Validity of the Measure](https://doi.org/10.5281/zenodo.25537879) · Artificial Intelligence and the Meaning of a Score
- [Loss of Inquiry Continuity Across Participant Handoffs](https://doi.org/10.5281/zenodo.24538394) · When the Conclusion Is Handed On Without the Question Still Open

[Interactive Research Lab](https://carya-cmd.github.io/on-human-modeling/) · [Judgment Guard](https://github.com/carya-cmd/judgment-guard) · [Attribution and rights](NOTICE.md)

To report a scoring problem, [open an issue](https://github.com/carya-cmd/warrant-handoff-benchmark/issues) with the version, case ID, a synthetic example, expected result and observed result. Please keep credentials, identifying data and confidential transcripts out of public reports.

---

[All 19 experiments and demos](https://carya-cmd.github.io/on-human-modeling/explore.html) · [Research methods](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/README.md#study-design) · [Find a paper’s demo](https://github.com/carya-cmd/carya-cmd/blob/main/zenodo/DEMOS.md)
