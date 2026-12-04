"""Model-selected actions over the two supplied classroom tools."""
import json
import re
from pathlib import Path

from tools import TOOL_DESCRIPTIONS, inspect_case, run_checks

ROOT = Path(__file__).resolve().parent
CASES = {"calculator": "Calculator", "task_counter": "Task counter"}
DEFAULT = "Investigate this program and explain the most important result to a beginner."
TOOLS = {"inspect_case": inspect_case, "run_checks": run_checks}
MODEL = "gemini-3.1-flash-lite"


class ModelUnavailable(Exception):
    pass


def test_status(result):
    if result.get("status") == "timeout":
        return "Test run timed out"
    output = result.get("output", "")
    code = result.get("exit_code")
    if code == 0 and re.search(r"\b[1-9]\d* passed\b", output):
        return "Supplied checks passed"
    if code == 1 and re.search(r"\b[1-9]\d* failed\b", output):
        return "Supplied checks failed"
    return "Test runner did not produce a completed test result"


def gemini_model(key, model):
    from google import genai
    from google.genai import errors, types
    import httpx

    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=20000))
    prompt = (ROOT / "system_prompt.txt").read_text(encoding="utf-8")

    def select(payload):
        try:
            response = client.models.generate_content(
                model=model, contents=json.dumps(payload),
                config=types.GenerateContentConfig(
                    system_instruction=prompt, response_mime_type="application/json",
                    temperature=0.2, max_output_tokens=1024,
                ),
            )
            return response.text
        except errors.APIError as error:
            message = "Live model is unavailable. Try again later or replay a saved run."
            if error.code == 429:
                message = "The live model reached its quota. Try again later or replay a saved run."
            raise ModelUnavailable(message) from error
        except httpx.RequestError as error:
            raise ModelUnavailable("Could not reach the live model. Try again or replay a saved run.") from error

    return select


def investigate(case_id, task, select, on_event=lambda event: None):
    result = {"case_id": case_id, "task": task, "trace": [], "model_calls": 0}
    if case_id not in CASES:
        return {**result, "error": "Choose one of the listed classroom cases."}

    observations = {}
    feedback = []
    fields = ("requirement", "finding", "next_step", "limitation")
    for call in range(5):
        result["model_calls"] = call + 1
        try:
            raw = select({
                "task": task, "case_id": case_id, "tools": TOOL_DESCRIPTIONS,
                "remaining_tool_executions": 4 - len(result["trace"]),
                "observations": result["trace"], "controller_feedback": feedback,
            })
        except ModelUnavailable as error:
            return {**result, "error": str(error)}

        try:
            action = json.loads(raw)
        except (ValueError, TypeError):
            action = {}
        if not isinstance(action, dict):
            action = {}
        kind = action.get("action")
        if kind == "final":
            report = action.get("report")
            if TOOLS.keys() <= observations.keys() and isinstance(report, dict) and all(
                isinstance(report.get(field), str) and 0 < len(report[field].strip()) <= 700
                for field in fields
            ):
                return {**result, "report": {field: report[field].strip() for field in fields}}
            feedback.append("A final report requires both tool observations and all four short report fields.")
            continue
        if not isinstance(kind, str) or kind not in TOOLS or action.get("case_id") != case_id:
            feedback.append("Return a valid JSON action for the selected case.")
            continue
        reason = action.get("reason")
        if not isinstance(reason, str) or not 0 < len(reason.strip()) <= 200:
            feedback.append("A tool action needs one short reason of at most 200 characters.")
            continue
        if kind in observations or len(result["trace"]) >= 4 or call == 4:
            feedback.append("Choose an unused tool if calls remain or return the report.")
            continue
        try:
            observation = TOOLS[kind](case_id)
        except (OSError, ValueError):
            observation = {"error": "The classroom tool could not complete."}
        if kind == "run_checks":
            observation["observed_status"] = test_status(observation)
        event = {"action": kind, "reason": reason, "result": observation}
        result["trace"].append(event)
        on_event(event)
        if kind == "inspect_case" and "error" in observation:
            return {**result, "error": "Could not read the classroom files. No investigation report was produced."}
        observations[kind] = observation
    return {**result, "error": "The live model did not complete a valid investigation within the call limit. Try again or replay a saved run."}
