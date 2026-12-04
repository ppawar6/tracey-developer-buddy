"""Tracey's classroom interface."""
import json
import os

import streamlit as st

from agent import CASES, DEFAULT, MODEL, ROOT, gemini_model, investigate

st.set_page_config(page_title="Tracey | Bug Detective", page_icon="🔎")
st.caption("PYTHON BUG DETECTIVE")
st.title("Tracey")
st.write("Tracey investigates small Python programs with you. Pick a classroom case to see which tools Tracey chooses, what the tests show, and what you might try next.")


def clear_result():
    st.session_state.pop("investigation", None)
    st.session_state.pop("mode", None)


def reset():
    clear_result()
    st.session_state.case_id = "calculator"
    st.session_state.task = DEFAULT


def setting(name, default=""):
    try:
        return os.getenv(name) or st.secrets.get(name, default)
    except FileNotFoundError:
        return os.getenv(name, default)

if "task" not in st.session_state:
    st.session_state.task = DEFAULT
    
with st.container(border=True):
    case_id = st.selectbox("Classroom case", CASES, format_func=CASES.get,
                           key="case_id", on_change=clear_result)
    task = st.text_area("What should Tracey investigate?", value=None,
                        key="task", max_chars=600, on_change=clear_result,
                        help="Use classroom requests without personal or confidential information.")
    run_column, reset_column = st.columns([3, 1])
    run = run_column.button("Run my buddy", type="primary", use_container_width=True)
    reset_column.button("Reset", on_click=reset, use_container_width=True)
    replay = st.button("Replay a saved run")

if run:
    clear_result()
    key = setting("GEMINI_API_KEY")
    model = setting("GEMINI_MODEL", MODEL)
    if not task.strip():
        st.warning("Enter a short investigation request.")
    elif not key:
        st.error("The live model is unavailable. You can replay saved evidence while the app owner restores service.")
    else:
        with st.status("Investigating " + CASES[case_id] + "…", expanded=True) as progress:
            result = investigate(case_id, task.strip(), gemini_model(key, model),
                                 lambda event: st.write(event["action"] + " · " + event["reason"]))
            progress.update(label="Investigation complete" if "report" in result else "Investigation stopped",
                            state="complete" if "report" in result else "error", expanded=False)
        result["model"] = model
        st.session_state.investigation = result
        st.session_state.mode = "Live run"

if replay:
    filename = ROOT / f"replay_{case_id}.json"
    if filename.is_file():
        st.session_state.investigation = json.loads(filename.read_text(encoding="utf-8"))
        st.session_state.mode = "Saved replay"
    else:
        st.info("There is no saved run for this case yet.")

result = st.session_state.get("investigation")
if result and result["case_id"] == case_id:
    mode = st.session_state.mode
    st.divider()
    st.subheader(mode + " · " + CASES[case_id])
    if mode == "Saved replay":
        st.info("This shows earlier evidence. No tools or model were called for this replay.")
    st.caption("Request · " + result["task"])
    if result.get("model"):
        st.caption("Model · " + result["model"])
    if result.get("error"):
        st.error(result["error"])

    trace = result["trace"]
    checks = next((item["result"] for item in trace if item["action"] == "run_checks"), {})
    with st.expander("Activity trace", expanded=True):
        for index, event in enumerate(trace):
            st.markdown("**" + event["action"] + "**")
            st.text(event["reason"])
            observation = event["result"]
            if event["action"] == "inspect_case":
                st.write(observation.get("requirements", observation.get("error")))
            else:
                st.write(observation["observed_status"])
                if "output" in observation:
                    st.code(observation["output"], language="text")
            following = trace[index + 1]["action"] if index + 1 < len(trace) else (
                "Report" if "report" in result else "Investigation ended"
            )
            st.caption("Next · " + following)
    inspection = next((item["result"] for item in trace if item["action"] == "inspect_case"), {})
    if "source_code" in inspection:
        with st.expander("Source and supplied tests"):
            st.code(inspection["source_code"], language="python")
            st.code(inspection["test_code"], language="python")
    if checks:
        st.subheader("Observed evidence")
        st.write(checks["observed_status"])
        if "exit_code" in checks:
            st.caption(f"Exit status {checks['exit_code']} · {checks['command']}")
        if checks.get("output"):
            st.code("\n".join(checks["output"].splitlines()[-9:]), language="text")
    if report := result.get("report"):
        st.markdown("**Relevant requirement**")
        st.text(report["requirement"])
        st.markdown("**Most important finding**")
        st.text(report["finding"])
        st.subheader("Suggested next step")
        st.text(report["next_step"])
        st.markdown("**Limitation**")
        st.text(report["limitation"])
        if mode == "Live run":
            st.download_button("Save this live run", json.dumps(result, indent=2),
                               file_name=f"replay_{case_id}.json", mime="application/json")
