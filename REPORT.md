# Tracey · Design and evaluation

**Status** Local verification complete with the supplied tools and a model test double. Live Gemini verification and public deployment are pending.

## Design note

Tracey is a patient Bug Detective for students learning how to read Python tests. Short, plain-language explanations connect what the requirement says to what a test observed. The personality affects tone and vocabulary. The supplied requirements and tool output determine the facts.

1. The student selects Calculator or Task counter and enters a classroom request.
2. The controller sends the prompt, selected case, task, descriptions of both tools, and any prior observations to Gemini. The model selects its next action.
3. The controller validates the action and case, invokes `inspect_case` to read the actual files or `run_checks` to run supplied pytest tests, and returns the observation to the model.
4. After both observations, the model proposes a short report. The app renders the test status, command and excerpt from the tool result. The controller caps calls at five and disallows repeat tool actions.
5. The student checks the finding against the requirement and decides whether a behavior change or additional test is warranted. The project developer decides which requirements and changes are acceptable.

**Runtime** Python 3.12.16, Streamlit 1.45.1, google-genai 1.16.1, pytest 8.3.5. The configured model is `gemini-3.1-flash-lite`. Its hosted response and account eligibility remain unverified.

## Five evaluation records

| Input | Expected | Observed | Evidence | Result |
|---|---|---|---|---|
| Calculator default request | Inspect and test. Explain fractional division failure. | Both real tools ran through the controller with a model test double. Calculator returned 3 for 7 ÷ 2. | Exit 1, `assert 3 == 3.5`, 1 failed and 6 passed. | Tools and UI pass locally. Live explanation pending. |
| Task counter | Report passing checks without a confirmed bug. | All supplied checks passed. | Exit 0, `3 passed`. | Tools and UI pass locally. Live explanation pending. |
| “Please test first and give one next test.” | Adapt to the request with unchanged test evidence. | A model test double chose testing first and returned a different next-step field. The real task counter result remained 3 passed. | Three controller model calls. The first returned action was `run_checks`. | Simulated integration passes. Live adaptation pending. |
| Fresh local session, switch cases, then Reset | Clear the old evidence and restore the default case and request. | The previous case's evidence disappeared on case change. Reset cleared the new result and restored Calculator. | Streamlit AppTest checked the widget and output state. | Pass locally. Signed-out deployment check pending. |
| Run with no model key, then open replay | Show an unavailable message and label the saved evidence. | Live run displayed “The live model is unavailable.” Replay explicitly identified earlier evidence. | Replay displayed the real saved pytest output. | Pass locally. Hosted restoration pending. |

## Evidence and judgment

During the simulated controller check, the test double received the calculator’s actual exit status and failure output before it produced a failing conclusion. In the saved manual tool capture, the written rule says `divide(7, 2)` should return `3.5`, the source uses floor division (`//`), and pytest shows `assert 3 == 3.5`. Replace the draft trace with an authentic live-model capture before submission.

The task counter contract specifies boolean `done` fields. Handling missing keys or string values would be a new requirement. Three passing examples establish the behavior on those inputs only. Tracey is useful for matching a failing check to a rule. A human should decide whether the product contract should expand.

**Classmate feedback and change** Pending an independent usability check.

**Contributions** Pending confirmation of individual or paired submission and actual contributions.
