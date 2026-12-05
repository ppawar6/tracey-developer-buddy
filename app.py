"""Tracey's classroom interface."""
import json
import os
import re

import streamlit as st

from agent import CASES, DEFAULT, MODEL, ROOT, gemini_model, investigate

st.set_page_config(page_title="Tracey | Bug Detective", layout="wide")
st.html(ROOT / "tracey.css")
st.html("""
<header class="tracey-header">
    <span class="tracey-icon" aria-hidden="true"></span>
    <div><strong>Tracey</strong><span>Python Bug Detective</span></div>
    <p>AI-powered investigation workspace</p>
</header>
""")
st.title("Investigate. Understand. Improve.")
st.write("Tracey investigates small Python programs using real testing tools. Choose a classroom case to understand the evidence and discover what to try next.")


def clear_result():
    st.session_state.pop("investigation", None)
    st.session_state.pop("mode", None)


def select_case(case_id):
    if st.session_state.get("case_id") != case_id:
        st.session_state.case_id = case_id
        clear_result()


def reset():
    clear_result()
    st.session_state.case_id = "calculator"
    st.session_state.task = DEFAULT


def setting(name, default=""):
    try:
        return os.getenv(name) or st.secrets.get(name, default)
    except FileNotFoundError:
        return os.getenv(name, default)


def show_empty_workspace():
    st.html("""
    <div class="tracey-empty">
        <p class="tracey-status">Not started</p>
        <span class="tracey-icon" aria-hidden="true"></span>
        <h3>Ready to investigate?</h3>
        <p>Select a classroom case and click Run my buddy. Your investigation results will appear here.</p>
    </div>
    <div class="tracey-steps">
        <div><strong>Inspect</strong><span>Read the code.</span></div>
        <div><strong>Test</strong><span>Run real checks.</span></div>
        <div><strong>Explain</strong><span>Understand results.</span></div>
    </div>
    """)


def show_metrics(result, checks):
    metrics = []
    if checks.get("observed_status") in ("Supplied checks passed", "Supplied checks failed"):
        # Pytest's quiet summary is the source of the counts in live runs and replays.
        output = checks.get("output", "").strip()
        summary = re.fullmatch(
            r"(?P<counts>\d+ \w+(?:, \d+ \w+)*) in \d+(?:\.\d+)?s",
            output.rsplit("\n", 1)[-1].strip().strip("=").strip(),
        )
        if summary:
            counts = {name: int(count) for count, name in re.findall(
                r"(\d+) (\w+)", summary["counts"]
            )}
            metrics.extend([
                ("Passed tests", counts.get("passed", 0), "passed"),
                ("Failed tests", counts.get("failed", 0), "failed"),
            ])

    metrics.append(("Tool executions", len(result["trace"]), ""))
    if "model_calls" in result:
        metrics.append(("Model calls", result["model_calls"], ""))

    with st.container(key="tracey_metrics"):
        for label, value, tone in metrics:
            with st.container(key=f"tracey_metric_{tone}" if tone else None):
                st.metric(label, value, border=True)


def show_checks(checks, *, key_suffix, excerpt=False):
    status = checks["observed_status"]
    tone = {
        "Supplied checks passed": "passed",
        "Supplied checks failed": "failed",
    }.get(status, "warning")
    with st.container(key=f"tracey_status_{tone}_{key_suffix}"):
        st.markdown(f"**{status}**")
    if "exit_code" in checks:
        st.caption(f"Exit status {checks['exit_code']} · {checks['command']}")
    if checks.get("error"):
        st.error(checks["error"])
    if output := checks.get("output"):
        with st.container(key=f"tracey_terminal_{key_suffix}"):
            st.code("\n".join(output.splitlines()[-9:]) if excerpt else output, language="text", wrap_lines=True)


st.session_state.case_id = st.session_state.get("case_id", "calculator")
if "task" not in st.session_state:
    st.session_state.task = DEFAULT

with st.container(key="tracey_workspace"):
    setup_column, workspace_column = st.columns([35, 65], gap="medium")

with setup_column, st.container(border=True, key="tracey_setup"):
    st.subheader("Investigation setup")
    case_id = st.session_state.case_id
    st.caption("Classroom case")
    with st.container(key="tracey_case_cards"):
        for option, title, icon, description in (
            ("calculator", "Calculator", "calculate", "Arithmetic operations"),
            ("task_counter", "Task Counter", "checklist", "Task completion logic"),
        ):
            selected = option == case_id
            indicator = " **Selected**" if selected else ""
            st.button(
                f"{title}{indicator}\n\n*{description}*",
                key=option,
                icon=f":material/{icon}:",
                type="primary" if selected else "secondary",
                use_container_width=True,
                on_click=select_case,
                args=(option,),
            )
    task = st.text_area("What should Tracey investigate?", value=None,
                        key="task", max_chars=600, on_change=clear_result,
                        help="Use classroom requests without personal or confidential information.")
    with st.container(key="tracey_actions"):
        run_column, reset_column = st.columns([3, 1])
        run = run_column.button("Run my buddy", type="primary", use_container_width=True)
        reset_column.button("Reset", on_click=reset, use_container_width=True)
    st.divider()
    replay = st.button("Replay a saved run")

with workspace_column, st.container(border=True, key="tracey_report"):
    st.subheader("Investigation workspace")

    if run:
        clear_result()
        key = setting("GEMINI_API_KEY")
        model = setting("GEMINI_MODEL", MODEL)
        if not task.strip():
            st.warning("Enter a short investigation request.")
        elif not key:
            st.error("The live model is unavailable. You can replay saved evidence while the app owner restores service.")
        else:
            with st.container(key="tracey_progress"), st.status("Investigating " + CASES[case_id] + "…", expanded=True) as progress:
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
        report = result.get("report")
        st.markdown("### Investigation report" if report else "### Investigation evidence")
        st.caption(mode + " · " + CASES[case_id])
        if mode == "Saved replay":
            st.info("This shows earlier evidence. No tools or model were called for this replay.")
        st.text("Request · " + result["task"])
        if result.get("model"):
            st.caption("Model · " + result["model"])
        if result.get("error"):
            st.caption("Investigation stopped")
            st.error(result["error"])
        elif report:
            st.caption("Investigation complete")
        else:
            st.caption("Recorded evidence")

        trace = result["trace"]
        checks = next((item["result"] for item in trace if item["action"] == "run_checks"), {})
        inspection = next((item["result"] for item in trace if item["action"] == "inspect_case"), {})
        if report or trace:
            show_metrics(result, checks)

            overview, activity, source = st.tabs(["Overview", "Activity Trace", "Source & Tests"])
            with overview:
                if checks:
                    st.markdown("#### Observed evidence")
                    show_checks(checks, key_suffix="overview", excerpt=True)
                if report:
                    st.markdown("#### AI analysis")
                    st.markdown("**Relevant requirement**")
                    st.text(report["requirement"])
                    st.markdown("**Most important finding**")
                    st.text(report["finding"])
                    st.markdown("**Suggested next step**")
                    st.text(report["next_step"])
                    st.markdown("**Limitation**")
                    st.text(report["limitation"])

            with activity:
                if not trace:
                    st.caption("No tool activity was recorded.")
                for index, event in enumerate(trace):
                    with st.container(border=True):
                        st.markdown(f"**{index + 1}. {event['action']}**")
                        st.caption("Selection reason")
                        st.text(event["reason"])
                        st.caption("Returned observation")
                        observation = event["result"]
                        if event["action"] == "inspect_case":
                            if "error" in observation:
                                st.error(observation["error"])
                            else:
                                st.text("\n".join("• " + rule for rule in observation["requirements"]))
                                st.caption("Returned source and test code are in Source & Tests.")
                        else:
                            show_checks(observation, key_suffix=f"trace_{index}")
                        following = trace[index + 1]["action"] if index + 1 < len(trace) else (
                            "Report" if "report" in result else "Investigation ended"
                        )
                        st.caption("Next · " + following)

            with source:
                if "source_code" in inspection:
                    with st.expander("Written requirements", expanded=True):
                        st.text("\n".join("• " + rule for rule in inspection["requirements"]))
                    with st.expander("Source code"):
                        st.code(inspection["source_code"], language="python")
                    with st.expander("Supplied tests"):
                        st.code(inspection["test_code"], language="python")
                else:
                    st.caption("No source or test code was returned.")

        if report and mode == "Live run":
            st.download_button("Save this live run", json.dumps(result, indent=2),
                               file_name=f"replay_{case_id}.json", mime="application/json")
    elif not run and not replay:
        show_empty_workspace()
