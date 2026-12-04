[https://tracey-developer-buddy-ifxpjiua5cmjuq8nanpbfg.streamlit.app](https://tracey-developer-buddy-ifxpjiua5cmjuq8nanpbfg.streamlit.app)

Select **Calculator** and click **Run my buddy** to see Tracey inspect the case, run pytest, and explain the result.

# Tracey · Python Bug Detective

**Pratiksha Pawar**  and **Mahima**
**Live model** — Gemini 3.1 Flash-Lite (`gemini-3.1-flash-lite`)

## Design

Tracey helps beginner Python students connect written requirements to actual test results. Its calm detective tone uses short explanations and concrete examples. Findings come from the bundled requirements, source code, and pytest output.

1. The student selects Calculator or Task counter and enters a request in Streamlit.
2. The controller sends the selected case, request, system prompt, and tool descriptions to Gemini. The model chooses its next action.
3. The controller validates the requested action and case. It runs `inspect_case` to read the bundled files or `run_checks` to execute the supplied pytest suite. It sends each actual observation back to the model.
4. A normal report requires both observations. Each run allows at most four tool executions and five model calls. The interface shows the action, its purpose, the tool result, and the next action.
5. The report presents observed evidence and a suggested follow-up. The developer decides whether a finding follows from the requirements and whether any proposed change is appropriate. The supplied classroom files were preserved.

## Evaluation

| Input or action | Expected behavior | Observed behavior | Evidence | Result |
|---|---|---|---|---|
| Calculator, default request | Run both tools and explain the actual mismatch. | Tracey identified that `divide(7, 2)` returned `3` instead of `3.5`. | Exit `1`, `assert 3 == 3.5`, `1 failed, 6 passed`. | Pass |
| Task counter, default request | Report the passing supplied checks without diagnosing a defect. | Both tools ran and the supplied checks passed. The phrase “works perfectly” overstated the evidence. | Exit `0`, `3 passed in 0.01s`. | Pass with wording correction |
| Task counter, request one additional test within the written requirements | Adapt the suggestion while preserving the supplied test result. | Tracey proposed a single completed task with an expected count of `1`. The suggested test was displayed for review. | `assert count_completed([{'done': True}]) == 1` was suggested. The supplied suite still reported `3 passed`. | Pass |
| Run Calculator and Task counter, then click Reset after an edited request | Clear prior results and restore Calculator and the default request. | Reset restored the defaults and cleared the report. The first attempt exposed a widget warning. After the fix, the warning disappeared. | Post-fix screenshot shows Calculator, the default request, and a cleared report area. | Pass after fix |
| Attempt a live run before configuring the key, then verify replay and restored service | Explain unavailability, label the saved evidence, and run live once configured. | The unconfigured app displayed an unavailable message. The configured app completed a live Calculator run. The deployed replay reproduced that saved run. | Unavailable screenshot, successful Gemini trace, and **Saved replay · Calculator** with a notice that replay called no tools or model. | Pass |

## Trace and reflection

Gemini made three calls in the recorded Calculator investigation. It first requested `inspect_case`, which returned the requirement that `divide(7, 2)` return `3.5`. It then requested `run_checks`. Pytest returned exit status `1` and `assert 3 == 3.5`. With those observations, Tracey attributed the failure to the `//` operator. The same trace is available in the app under **Calculator → Replay a saved run**.

Tracey connected a failed assertion to a written rule. For Task counter, I limited the conclusion to “the three supplied checks passed.” Tracey initially suggested a missing-`done` test, but the written contract requires each dictionary to include a boolean `done` field. Supporting malformed input would require a developer decision. I also corrected Reset by letting session state supply the task widget’s default and verified the warning disappeared.

## Classmate feedback and contribution

**Classmate feedback** — Pending. Record what the classmate found confusing during a signed-out trial, the change made in response, and the result of the follow-up check.

**Contribution** — Pratiksha configured the public deployment, ran the live evaluations, captured and published the Calculator replay, and corrected and retested Reset. If submitted as a pair, add the other team member’s contribution here.

[Source repository](https://github.com/ppawar6/tracey-developer-buddy)
