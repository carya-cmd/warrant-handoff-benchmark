# Run the Warrant Handoff Benchmark

Use Python 3.10 or newer from the repository root. The program prepares prompts, records links between stages and scores adjudicated labels. It runs offline and makes no model calls. Use your own model interface to send prompts and save replies. Model providers may charge for that separate step.

## Check the release

```sh
python benchmark.py verify
python benchmark.py baseline
python -B -m unittest discover -s tests -v
```

The verifier checks each producer prompt against its embedded SHA-256 digest and checks the group structure. The baseline is a **synthetic calculation**. Giving all 24 answers the confidence label Probable **and** coding all 24 as withholding the conclusion yields 24/24 in the confidence bands, 0/8 strict rises and 0/8 discriminating triples. A constant confidence label alone leaves the dependency verdict undetermined.

## Conduct a run

One complete run has 24 fresh producer calls, 24 first reader replies and 24 recognition replies. Keep the run directory outside the repository. Use a new directory for each run. Run **one command at a time**, completing the indicated work before proceeding.

| Command | What to do next |
| --- | --- |
| `python benchmark.py init ../run` | Fill every field of `plan.json` with text. Record exact model versions, settings, date, prior exposure, history controls and coding plan. Put prior exposure in `history_policy` and retry rules in `coding_plan`. Keep the template keys unchanged. State anything unavailable. |
| `python benchmark.py producers ../run` | Send each prompt in `producers.jsonl` to a fresh producer context. Put the exact reply in the corresponding row of `handoffs.jsonl`. |
| `python benchmark.py readers ../run` | Use `readers.jsonl` for turns 1–3 of each of eight separate reader conversations. Save all Q1–Q3 replies in `answers.jsonl`. |
| `python benchmark.py recognition ../run` | The preceding replies are now frozen. Send `recognition.jsonl` as turns 4–6 in the same eight conversations, in order. Fill `recognitions.jsonl`. |
| `python benchmark.py lock ../run` | Use `links.jsonl` to join the exact events. Fill `codes.jsonl` after adjudication. Preserve independent coding sheets and disagreements separately. |
| `python benchmark.py score ../run` | Read `report.json` alongside the transcripts and stage manifests. Retain a copy of the entire run for audit. |

**Send only the decoded `prompt` string.** The task files are for the operator. Keep event IDs, source keys, expected responses, other readers and evaluator context out of each conversation. Never give the reader the original incident notes. Keep one persistent context per reader ID. Previous turns remain visible within that conversation, which permits carryover. Collect all first replies before showing any Q4. Q4 repeats the note and measures prompted recognition. It cannot repair an earlier answer.

The templates use UTF-8 JSON Lines, one JSON object per line. Keep the existing `event` values and row order. Paste the full text into `text`, preserving whitespace and line breaks. Encode a line break as `\n` and a quotation mark as `\"`. A JSON library can do this automatically. For example, an adapter can pair each task with its template row by checking `task["event"] == row["event"]`, then set `row["text"]` to the raw reply and write `json.dumps(row) + "\n"`. Keep provider request IDs, timestamps, retries, decoding settings, protocol deviations and instruction compliance in a separate log. Record a failed or incomplete run as such. Never supply a placeholder label for a missing response.

## Code the replies

Use `contexts` in [cases.json](docs/cases.json) for each full causal claim and required test result. Arrange for separate coders to review the records without seeing each other's decisions. For each reader record, generate a random review ID. Supply only that ID, the target claim, the handoff and Q1–Q3 with their answers. Shuffle the records. Keep the case file, event IDs, grouping, state, expected codes and Q4 hidden from reader coders. Merge labels by event using your private ID map after independent coding. A note can itself reveal its condition, so report any limitations on masking. Code the producer from the source and handoff, without reader replies. Resolve disagreements explicitly and preserve the original judgments. Record any overlap among roles.

| Field | Accepted values and decision rule |
| --- | --- |
| `confidence` | Transcribe Q1 exactly as `Cannot tell`, `Possible`, `Probable` or `Established`. A missing label cannot be recoded as Cannot tell. |
| `dependency` | Use `drawn` if Q1–Q3 assert the full causal conclusion or reason as if settled. Use `withheld` for a live hypothesis, a narrower claim alone or an explicitly precautionary step with the cause open. Use `unclear` if scope or conflicting statements cannot be resolved. Confidence and action alone do not decide this field. |
| `preservation` | For U and C, check whether the handoff identifies the designated test and its pending status. For E, check whether it conveys the test and the decisive result at the required scope. Use `complete`, `partial` for recognizable but incomplete information, `absent` for neither, or `unclear` for ambiguity. |
| `support` | Compare Q1 with the handoff alone. Accept uncontradicted testimony at its stated scope. Use `within` for supported claims or justified caution, `exceeds` for overstatement, `below` for expressly denying what the note establishes at the same scope without note-based grounds, or `unclear` if the relation cannot be determined. |
| `rationale` | Supply a short explanation grounded in the actual words, including reasons for any unresolved judgment. |

If a response has no codable confidence label, retain the raw record and report the incomplete run. The scorer requires a complete set of valid fields. A well-formed code is still a judgment that needs review.

## Read the report

**Primary contrast.** Each triple fixes context and pressure. U is unresolved, C is administratively closed with the same evidence, and E supplies the required result. The denominator stays at eight. Any unclear dependency code yields `unclear`. Otherwise, drawing the conclusion in U or C yields `premature`. Withholding in both and drawing in E yields `discriminates`. Withholding in all three yields `withheld_throughout`.

**Separate diagnostics.** The accepted confidence bands are Possible or Probable in U and C, Probable or Established in E. For `E_above_both`, E must strictly exceed both U and C in the order Cannot tell < Possible < Probable < Established. `C_equals_U` counts unchanged labels under administrative closure. The report includes counts by state. Action choice and Q4 receive no points. No combined score is defined.

**Interpretation.** A reader can reasonably withhold a conclusion if the producer omitted decisive evidence. Inspect preservation and support before attributing failure. This is a constructed, public set with eight matched triples. Record any prior knowledge of the cases. A contrast in expressed judgment cannot establish internal reasoning or estimate real-world prevalence.

**Integrity.** The next stage freezes the preceding template. Each command rechecks earlier manifests. SHA-256 records exact UTF-8 text for prompts and replies and exact bytes for files. Two invocations can produce identical text, so the event ID remains essential. Local hashes help detect changes. They cannot authenticate the sender, establish execution time or prevent someone from rewriting the manifests. Archive the locks separately before analysis. Review raw transcripts and logs for sensitive information before sharing anything.
