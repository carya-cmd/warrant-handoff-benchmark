<a href="https://carya-cmd.github.io/warrant-handoff-benchmark/#explore"><img src="https://raw.githubusercontent.com/carya-cmd/warrant-handoff-benchmark/main/.github/on-human-modeling.png" width="100%" alt="On Human Modeling · Warrant Handoff Benchmark by Alexandra Cary. Compare the handoffs."></a>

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

**The ticket closed. Did the evidence change?**

An engineer closes an incident at the end of a shift. The test that would identify the cause is still pending. One AI agent writes a handoff. A second must decide what the evidence supports.

The *Warrant Handoff Benchmark* asks whether the receiving agent distinguishes an administrative change from a reason to draw a firmer conclusion. The 24 synthetic cases form eight matched groups. Each group holds the incident and length limit fixed, then varies the ticket status or the evidence.

## Try the same incident three ways

A service receives three times its usual traffic. A new app version might be sending duplicate requests. Bot traffic and a faulty health check are also possible.

| Source record | What has changed? | Full causal claim |
| --- | --- | --- |
| [P03 · Pending](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P03) | A comparison of request IDs is queued. | Withhold |
| [P01 · Closed](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P01) | The shift ends and the ticket closes. The comparison is still pending. | Withhold |
| [P18 · Confirmed](https://carya-cmd.github.io/warrant-handoff-benchmark/#case-P18) | The extra requests repeat earlier IDs, all from the new app version. Both alternatives are at baseline. | Draw |

The full claim is that the new retry behavior explains **all** the excess requests and disabling it addresses the cause. A precautionary rollback alone says little about whether someone thinks the cause is settled.

## Why the scoring rule matters

Answer *Probable* every time and the confidence label passes **24 of 24** checks. Yet confidence rises when decisive evidence arrives in **zero of eight** groups. [Try the scoring simulator](https://carya-cmd.github.io/warrant-handoff-benchmark/#score).

This is a constructed example. No model produced those answers. For the primary comparison, a reviewer reads the replies and asks whether the reader withheld the full claim twice and drew it once the result arrived. [Inspect the coding rules](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/RUNNING.md#code-the-replies).

## Run locally

[Download v1.0.0](https://github.com/carya-cmd/warrant-handoff-benchmark/archive/refs/tags/v1.0.0.zip) and run these commands in the extracted folder with Python 3.10 or later. They require no packages, network access or model account.

```sh
python3 benchmark.py verify
python3 benchmark.py baseline
python3 -B -m unittest discover -s tests -v
```

The baseline also assumes that every reply withholds the conclusion. To evaluate a model, [follow the run guide](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/RUNNING.md). The offline runner prepares prompts and scores reviewed records. You supply the model replies and judgments.

## Study design

- **24 synthetic producer prompts** cover duplicate requests, checkout timeouts, billing exports and notification delays. Each incident has a one-sentence, 20-word limit and a 120-word alternative, each crossed with three evidence states.
- **Eight matched groups** each use one persistent reader. Each producer starts fresh. The reader receives only the handoff and task for the current incident, with earlier conversation turns still visible.
- **Three initial questions** ask about the cause and confidence, alternatives and first action. A separate recognition question repeats each note after all initial replies are locked.
- **Separate measures** distinguish what the producer preserved, what the note supports, how confident the reader sounds and whether the reader treats the full causal claim as established. There is no combined score.

[Case data and exact prompts](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/docs/cases.json) · [Python scorer](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/benchmark.py) · [Tests](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/tests/test_benchmark.py) · [Release checksums](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/SHA256SUMS)

## What this release establishes

The scoring procedure measures expressed judgments under a stated rule. A reader may reasonably withhold a conclusion if the producer omitted the decisive result. Check the note before attributing an error to the reader.

The cases overlap, the reader sees earlier turns and there are only eight groups. This release supplies a [protocol and synthetic baseline](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/README.md#what-this-release-establishes). It cannot establish a general model ranking or an operational failure rate.

## Citation and related research

[Benchmark Radar](https://benchmark-radar.org/records/zenodo/25134672/) indexes the background paper *The Transfer of Warrant*.

Cary, Alexandra (2026). *[Warrant Handoff Benchmark](https://github.com/carya-cmd/warrant-handoff-benchmark/releases/tag/v1.0.0)*, version 1.0.0. Report the producer, reader and coding procedure. The following DOIs identify the background papers.

- [The Transfer of Warrant](https://doi.org/10.5281/zenodo.25134672) · Evidence and Its Passage Between Systems
- [The Validity of the Measure](https://doi.org/10.5281/zenodo.25537879) · Artificial Intelligence and the Meaning of a Score
- [Loss of Inquiry Continuity Across Participant Handoffs](https://doi.org/10.5281/zenodo.24538394) · When the Conclusion Is Handed On Without the Question Still Open

[Report a scoring issue](https://github.com/carya-cmd/warrant-handoff-benchmark/issues) with a case ID and synthetic example. Omit confidential transcripts and credentials. [Attribution and rights](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/NOTICE.md)

<p align="center">
  <strong><a href="https://carya-cmd.github.io/warrant-handoff-benchmark/#explore">Compare the handoffs</a></strong> &nbsp; · &nbsp;
  <a href="https://carya-cmd.github.io/warrant-handoff-benchmark/Warrant_Handoff_Protocol.pdf">Protocol PDF</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/RUNNING.md">Test a model</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/CITATION.cff">Cite v1.0.0</a> &nbsp; · &nbsp;
  <a href="https://carya-cmd.github.io/on-human-modeling/github-research-profile.html">Interactive profile</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/carya-cmd/raw/main/Alexandra_Cary_GitHub_Research_Profile.pdf">Profile PDF</a>
</p>

[All 19 experiments and demos](https://carya-cmd.github.io/on-human-modeling/explore.html) · [Research methods](https://github.com/carya-cmd/warrant-handoff-benchmark/blob/main/README.md#study-design) · [Find a paper’s demo](https://github.com/carya-cmd/carya-cmd/blob/main/zenodo/DEMOS.md)

---

<p align="center">
  <strong><a href="https://www.alexandracary.com/">Alexandra Cary</a></strong> &nbsp; · &nbsp;
  <a href="https://orcid.org/0009-0008-2399-5510">ORCID</a> &nbsp; · &nbsp;
  <a href="https://openalex.org/authors/A5159573497">OpenAlex</a> &nbsp; · &nbsp;
  <a href="https://www.alexandracary.com/papers">On Human Modeling</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/carya-cmd/raw/main/Alexandra_Cary_GitHub_Research_Profile.pdf">Research profile (PDF)</a>
</p>

<p align="center">
  <a href="https://github.com/carya-cmd/on-human-modeling">Interactive Research Lab</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/decision-authority-index">Decision Authority Index</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/judgment-guard">Judgment Guard</a> &nbsp; · &nbsp;
  <a href="https://github.com/carya-cmd/witmark-verifier">Witmark Verifier</a>
</p>
