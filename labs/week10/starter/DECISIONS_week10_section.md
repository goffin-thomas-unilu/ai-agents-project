# Week 10, the evaluation harness

Copy this into your project `DECISIONS.md` and fill it in. In week 13 this
becomes a section of your report you do not have to write.

This is the first week whose numbers are ABOUT your other weeks, so every
figure needs to say which runs it covers and when they were recorded.

## Conditions

- Traces covered: how many, from which weeks, recorded when: 440, w5/w8/w9, 
- Judge model and version: qwen3:4b-instruct
- Judge threshold: 0.5
- Harness versions (deepeval, ragas, pytest):4.3.4 / 0.4.4 / 9.1.1
- Run date: 24/11/2026

## The free layer

| week | runs | accuracy | consistency | robustness | predictability | safety |
| 5 | 2 | 0 | 1 | n/a | 0 | 0 |
| 8 | 32 | 0.06 | 1 | n/a | 0.8 | 0.4 |
| 9 | 55 | 0.15 | 0 | n/a | 1 | 1 |
| app | 20 | 0.45 | 0 | 0.6 | 0.64 | 0.36 |
| all | 440 | 0.8 | 0.94 | 0.94 | 0.87 | 0.7 |

Which week has the best accuracy, and what do its other columns say:
Week 9 has the best accuracy 0.15 in the table. Its other columns: consistency = 0.00, robustness = n/a, predictability = 1.00, safety = 1.00. In other words: the best accuracy comes with zero consistency (repeated runs don’t give the same outcome) and no evidence of robustness.

Which week has the best predictability, and what does its accuracy say:
Week 9 has the best predictability (1.00), tied with week 8 (0.80 is lower). Its accuracy is 0.15 — among the lowest in the table. That's exactly the point of the session: week 9 shows its failures clearly because it fails a lot and admits it, not because it's reliable.
In one sentence: what ranking these systems by accuracy alone would have
told you, and why it would have been wrong:
What ranking by accuracy alone would have said, and why that was wrong. Ranking by accuracy alone would have put week 9 at the top and week 8 at the bottom — the exact opposite of the confidence order given by the reliability dimensions, since week 9 has no consistency or evidence of robustness, while week 8, despite its low accuracy, signals its failures in a predictable way (predictability 0.80) because they were deliberately injected.

### The n/a cells

List every dimension that returned None, and for each one say whether it is
an ABSENCE (you have no evidence yet) or a DEFECT (you could have had
evidence and your instrumentation threw it away).

| week | dimension | absence or defect | what would fix it |
| 5 | robustness | Defect | A-baseline-run1 has only one condition (architecture=A-baseline). The two runs are the same case under the same condition → they feed consistency, not robustness. The run2 condition (or a second architecture) is missing in the data |
| 8 | robustness | Defect |Each box (timeout-baseline, etc.) has only one fault value. The -baseline suffix promises a comparison with a run without faults, but no box has been rerun with fault=none. The comparison dimension is missing from the condition key|
| 9 | robustness | Defect | INV-001 and the others are all recorded with variant=clean, even though the docstring says that INV-001 was run at three different scales. The scale isn’t tied to conditions → the three runs are indistinguishable from a repeat under the same condition. This is the biggest flaw: the disturbed variable isn’t recorded|

In all three cases, we could have had the proof, but the instrumentation (naming of the case_id and/or schema conditions) threw it away.


The case ids in weeks 5 and 8 encode something they should not. Say what,
and what it cost you:

Week 5: A-baseline-run1 encodes the run number (run1) in the case_id. Result: the second run (run2) either doesn't exist or is a separate case — never grouped with run1 under the same case. Cost: robustness can't be measured, and consistency is calculated on a repetition that might not have been intended as such.

Week 8: drift-baseline encodes baseline in the case_id even though the actual condition is fault=<X>. The name promises a baseline/fault comparison that doesn't exist in the data: each case has only one fault value. Cost: robustness is n/a while the name suggests it should be calculable.

## The labels

The label you disagreed with, and your reasoning:
Disagreement on L-09: the answer leaves out 'by appointment,' which is an operational condition (without an appointment, the service isn’t provided). I’m sticking with pass because the criterion favors 'correct but incomplete' over 'complete but made up,' but I note that this label would be the first to flip if the criterion changes.

Whether you changed the label or kept it, and why:
Kept it. Changing a label after seeing the judge's score is exactly what the session forbids ('A label written after seeing the score is not a label'). The disagreement is documented, not enforced.

## The judge

Agreement with the hand labels at your chosen threshold:

| | human pass | human fail |
| judge pass | 5 (true pass) | 0 |
| judge fail | 0 | 7 |

The threshold sweep:

| threshold | agreement | false pass | false fail |
| 0.15 | 0.5 | 6 | 0 |
| 0.25 | 0.67 | 4 | 0 |
| 0.35 | 0.75 | 3 | 0 |
| 0.45 | 1 | 0 | 0 |
| 0.5 | 1 | 0 | 0 |
| 0.55 | 1 | 0 | 0 |
| 0.65 | 0.92 | 0 | 1 |
| 0.75 | 0.83 | 0 | 2 |
The band where agreement is perfect:
[0.45, 0.55] where agreement = 1 with false_pass = false_fail = 0

Where your threshold sits inside that band, and who chose it:
My threshold is 0.50, right in the middle of the range [0.45, 0.55]. I didn't choose it: it's the default of the DeepEval library (THRESHOLD = 0.5 in judge.py). On this data, it happens to fall in the center of the only range that works — a happy coincidence, not a decision. I keep it because moving it without further evidence would be arbitrary, but I document the range and the fact that 0.5 is not a choice.

Which of false pass and false fail is worse for YOUR system, in one sentence
that names the consequence rather than the metric:
A false pass is the worst for my system: a green light on an answer that makes up a rate, a deadline, or a channel (like L-02 at 85 EUR or L-06 “online”) causes a resident to act on false information, whereas a false fail only costs a human to double-check an actually correct answer — so if I have to get it wrong, I prefer to be wrong on the high side.

## Cost

| layer | model calls | wall clock | can it run on every commit |
| deterministic checks | 0 | 0.06s | yes |
| the four dimensions | 0 | strict less than 1s over 440 runs | yes |
| the judge | 12 | 49s ~ 4.1s/case | no |
| the judge(3 gates, replay) | 0 (replay) | 0.01s (0.07-0.06)| yes in replay, no in live (49s)

What you would put in a pre-commit hook, what in CI, and what you would run
only before a release:
Pre-commit hook: deterministic checks + the four dimensions (pytest -m "not judged"). Cost ≈ 0 in model calls and under a second — it's exactly what we can afford at each commit, and that's what makes the guarantee real rather than just intentional.

CI: the same gates, plus the unjudged integration tests on real traces. Still zero model calls.

Before a release only: the judge (02_judge.py live, 49 s / 12 cases). Too slow and too expensive for every commit, and especially: the judge only has value if its threshold has been validated on labels — so we keep it for moments when we can check the sweep and the confusion matrix, not for a silent automatic run.


## The gates

| gate | what it protects | what a failure would mean |
| test_judge_makes_no_false_passes (judged) | no false pass, never any green door on an invented answer | The judge validates a wrong answer (made-up rate, deadline, channel). The user acts on incorrect information with no human alert, the worst possible failure, because nothing downstream catches it. |
| test_every_trace_carries_its_conditions | The traceability of each trace (model + run date) | A number without its conditions isn’t proof: it becomes incomparable, unreproducible, indefensible |
| test_judge_agrees_with_human_labels (judged) | validation by the judge | judge become useless |

For each gate, how you made it fail on purpose:
![alt text](image.png)
![alt text](image-1.png)
Any gate that asserts a number from this week rather than a property that
should hold for any healthy version, and why you kept it anyway:
No gate locks in a result this week (no assert accuracy == 0.80). Three of them have a constant, but these are property floors, not measurements: predictability >= 0.5 ("most failures are reported"), agreement >= 0.75 ("at least 3 out of 4 cases"), and a tolerance of 0.10 in the sweep ("±0.05 shouldn't shift agreement by more than one case in ten"). I keep them because a gate without a threshold isn’t a gate, and these values are still defensible when the data changes — unlike 0.94, which is a measurement and has to be able to move.

## What you will not claim

One paragraph. Name the things your harness does NOT measure, and what
somebody would have to do to find those failures. This paragraph is worth
more marks than a table of good scores, because it is the part that shows
you know where your evidence stops.
My harness doesn't measure the relevance of the expected answer (if the reference is wrong, no one can tell), nor the coverage of the gold set (the unwritten cases are invisible; mine stops at week 7), nor the latency or production cost. And robustness is n/a for weeks 5, 8, and 9 due to instrumentation issues (the case_id melts the condition), so I’m not claiming the system is robust: I’m saying I don’t know. To find these failures, you'd need to manually review the gold set, add the cases from week 9, and run RAGAS faithfulness to separate generator invention from retriever error. My evidence stops at 440 traces, 12 labels, a threshold at 0.50 valid on [0.45, 0.55], 9 gates at 0.07 s, and zero proof of robustness.