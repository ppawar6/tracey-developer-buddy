https://tracey-developer-buddy-ifxpjiua5cmjuq8nanpbfg.streamlit.app/

Select **Calculator** and click **Run my buddy** to see Tracey inspect the case, run pytest, and explain the failing test.

# Tracey — Python Bug Detective

**SSW 625 · AI for Software Engineering**  
**Pratiksha Pawar and Mahima Jain**

## Design and implementation

Tracey helps beginner Python students understand program behavior by connecting written requirements to source code and actual test results. Its detective persona uses patient, plain-language explanations grounded in the evidence.

1. The student selects Calculator or Task Counter and enters a request.
2. The app sends the request, selected case, system prompt, and tool descriptions to Gemini. The model chooses the next action using JSON.
3. The controller validates the tool and case. It runs `inspect_case` to read the requirements, source, and tests, or `run_checks` to execute the supplied pytest tests and capture the command, exit status, and output.
4. The controller sends each observation back to the model. A normal report requires both observations. Each run is capped at four tool executions and five model calls.
5. The app presents the findings, activity trace, and suggested next step. The developer decides whether a finding is adequately supported and whether a proposed change is appropriate. Tracey preserves the bundled programs and tests.

**Environment** — Python 3.12, Streamlit 1.45.1, pytest 8.3.5, and Gemini 3.1 Flash-Lite (`gemini-3.1-flash-lite`). Streamlit Community Cloud stores the model credential server-side. Saved replays are labeled and use previously captured evidence.

## Evaluation

| Input or action | Expected behavior | Observed behavior | Evidence | Result |
|---|---|---|---|---|
| Calculator, default request | Explain the failing requirement using both tools. | Tracey identified floor division as the reason `divide(7, 2)` returned `3` instead of `3.5`. | Exit 1, `assert 3 == 3.5`, and `1 failed, 6 passed`. [E1 trace](evaluation/E1_Calculator.json) | Pass |
| Task Counter, default request | Report the passing supplied checks and qualify the conclusion. | The final capture reported three passing checks. Its suggested missing-`done` test went beyond the written input contract. | Exit 0 and `3 passed`. [E2 trace](evaluation/E2_Task_Counter.json) | Pass for the supplied checks |
| Task Counter, beginner explanation and one additional test | Adapt the response while preserving the test evidence. | Tracey suggested a list containing one completed task, with an expected count of `1`. The supplied checks still passed. | Exit 0 and `3 passed`. [E3 trace](evaluation/E3_Changed_Request.json) | Pass |
| Switch cases, edit the request, click Reset, and open a fresh session | Clear previous evidence and restore the default case and request. | Reset cleared the report and restored the defaults. An initial widget warning disappeared after the session-state fix. A fresh session started with an empty workspace. | [E4 Reset screenshot](evaluation/E4_Reset.png) and live verification | Pass after fix |
| Run with missing credentials, then check replay and restored service | Show a clear error, label earlier evidence, and complete a live run once configured. | The unconfigured app displayed an unavailable message. A subsequent deployed live run succeeded. The saved replay showed the captured run with a replay notice. | [E5 unavailable screenshot](evaluation/05_Service_Unavailable.png), [E1 live trace](evaluation/E1_Calculator.json), and the in-app replay | Pass |

Evaluations E1–E3 each recorded two tool executions and three model calls.

## Observed feedback trace

In the Calculator run, `inspect_case` returned the written requirement for fractional division and the source using `//`. Gemini then requested `run_checks`. Pytest returned exit status 1 and the assertion `3 == 3.5`. With that evidence, Tracey linked the failure to floor division and suggested trying `/` in a separate copy. The original classroom files were preserved. The trace is available under **Calculator → Replay a saved run**.

## Human judgment and limitations

An early response said Task Counter “works perfectly” after three tests passed. We refined the prompt to tie findings to observed evidence, suggest repairs in separate copies, and distinguish robustness suggestions from requirements. A later response still suggested a missing-`done` test without stating that it exceeded the contract. Each task is required to have a boolean `done` field. The changed-request run suggested a valid follow-up using one completed task.

Tracey connected an actual failed assertion to a written requirement. Its conclusions are limited to the bundled cases and supplied tests, and live runs depend on model availability and quotas. We would rely on developer judgment to decide whether coverage is sufficient or a proposed behavior change should be approved.

## Classmate feedback and improvement

A classmate reviewed the interface and suggested test scenarios. To address scrolling and make evidence easier to find, we introduced a two-column workspace, visible case-selection cards, and **Overview**, **Activity Trace**, and **Source & Tests** tabs. Regression checks covered case switching, Reset, and saved replays after the update.

## Individual contributions

- **Pratiksha Pawar** built the initial Streamlit app, bounded agent controller, Gemini integration, tool execution, and error handling. She configured deployment and contributed to testing, debugging, and documentation.
- **Mahima Jain** developed the enhanced Streamlit interface, case selection, session-state updates, report presentation, and test visualization. She refined the system prompt, updated saved replays, and contributed to regression testing and documentation.
- **Shared work** included requirements analysis, design decisions, evaluation, and final deliverables.

[Source repository](https://github.com/ppawar6/tracey-developer-buddy) · [Evaluation evidence](https://github.com/ppawar6/tracey-developer-buddy/tree/main/evaluation)
