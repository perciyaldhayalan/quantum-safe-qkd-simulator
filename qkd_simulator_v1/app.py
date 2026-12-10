"""Streamlit dashboard for the connected educational BB84 pipeline."""

import json

import pandas as pd
import streamlit as st

from qkd_pipeline import PipelineConfig, run_pipeline


st.set_page_config(page_title="BB84 QKD Simulator", page_icon="🔐", layout="wide")
st.title("BB84 Quantum Key Distribution Simulator")
st.caption("Prepare-and-measure BB84 with an educational post-processing pipeline.")
st.warning(
    "Educational simulator only. The X-to-Z phase-error value is a proxy, "
    "the key budget is illustrative, and the displayed Toeplitz output is "
    "not a certified secure key."
)

with st.sidebar:
    st.header("Simulation settings")
    n_qubits = st.slider("Transmitted qubits", 32, 5000, 500, 32)
    scenarios = st.multiselect(
        "Scenarios",
        ["Ideal", "Noise only", "Eve only", "Eve + noise"],
        default=["Ideal", "Noise only", "Eve only", "Eve + noise"],
    )
    sample_fraction = st.slider("Z-basis test fraction", 0.05, 0.50, 0.20, 0.05)
    depol = st.slider("Depolarizing probability", 0.0, 0.10, 0.02, 0.005)
    flip = st.slider("Bit-flip probability", 0.0, 0.10, 0.01, 0.005)
    seed_text = st.text_input("Reproducible simulation seed", "20261210")
    abort_threshold = st.slider("Educational abort threshold (%)", 0.0, 50.0, 11.0, 0.5)
    show_pa = st.checkbox("Run Toeplitz hashing demonstration after successful reconciliation", True)
    pa_length = st.number_input("Demonstration output bits", min_value=1, max_value=1024, value=128)
    run_button = st.button("Run selected scenarios", type="primary", use_container_width=True)

st.markdown(
    "**Noise convention:** the configured noise is one end-to-end channel "
    "application per signal. With Eve enabled, it is applied to Eve’s resend "
    "before Bob measures. Eve’s measurement itself is noiseless."
)
st.markdown(
    "The simulator stops post-processing when the observed Z sample or X "
    "error rate exceeds the configured educational threshold. The X value "
    "and key budget are not a quantum-security proof."
)

scenario_settings = {
    "Ideal": (False, 0.0, 0.0),
    "Noise only": (False, depol, flip),
    "Eve only": (True, 0.0, 0.0),
    "Eve + noise": (True, depol, flip),
}

if run_button:
    if not scenarios:
        st.error("Select at least one scenario.")
    else:
        try:
            seed = int(seed_text)
        except ValueError:
            st.error("The reproducible simulation seed must be an integer.")
            st.stop()

        results = []
        progress = st.progress(0, text="Preparing simulations…")
        try:
            for index, name in enumerate(scenarios, start=1):
                eve, dprob, fprob = scenario_settings[name]
                config = PipelineConfig(
                    n_qubits=n_qubits,
                    depol_prob=dprob,
                    flip_prob=fprob,
                    eve_enabled=eve,
                    sample_fraction=sample_fraction,
                    seed=seed,
                    qber_abort_threshold_percent=abort_threshold,
                    pa_output_length=int(pa_length) if show_pa else None,
                )
                result = run_pipeline(config)
                result["scenario"] = name
                results.append(result)
                progress.progress(index / len(scenarios), text=f"Finished {name}")
        except Exception as exc:
            st.error(f"Simulation failed: {exc}")
            st.stop()
        st.session_state["pipeline_results"] = results

if "pipeline_results" in st.session_state:
    results = st.session_state["pipeline_results"]
    rows = []
    for result in results:
        pe = result["parameter_estimation"] or {}
        ec = result["error_correction"] or {}
        pa = result["privacy_amplification_demo"] or {}
        rows.append({
            "Scenario": result["scenario"],
            "Status": result["status"],
            "Transmitted": result["counts"]["transmitted"],
            "Sifted Z": result["counts"]["sifted_z"],
            "Sifted X": result["counts"]["sifted_x"],
            "Z sample QBER (%)": pe.get("z_sample_qber_percent"),
            "X QBER (%)": result["qber"]["x_percent"],
            "Z error upper (%)": pe.get("z_error_upper_percent"),
            "Phase proxy upper (%)": pe.get("phase_error_proxy_upper_percent"),
            "Educational budget (bits)": (result["educational_key_budget"] or {}).get("estimated_budget_bits"),
            "EC keys match": ec.get("keys_match"),
            "Parity queries": ec.get("parity_queries"),
            "PA demo bits": pa.get("output_length"),
            "Final keys match": pa.get("alice_bob_match"),
        })

    frame = pd.DataFrame(rows)
    st.subheader("Scenario results")
    st.dataframe(frame, width="stretch", hide_index=True)
    chart_columns = [c for c in ("Z sample QBER (%)", "X QBER (%)") if c in frame and frame[c].notna().any()]
    if chart_columns:
        st.bar_chart(frame.set_index("Scenario")[chart_columns])

    for result in results:
        with st.expander(f"{result['scenario']} details — {result['status']}"):
            st.json({
                "configuration": result["config"],
                "counts": result["counts"],
                "qber": result["qber"],
                "parameter_estimation": result["parameter_estimation"],
                "educational_key_budget": result["educational_key_budget"],
                "error_correction": result["error_correction"],
                "privacy_amplification_demo": result["privacy_amplification_demo"],
                "abort_reason": result["abort_reason"],
            })

    csv = frame.to_csv(index=False).encode("utf-8")
    config_json = json.dumps([r["config"] for r in results], indent=2).encode("utf-8")
    st.download_button("Download results CSV", csv, "bb84_pipeline_results.csv", "text/csv")
    st.download_button("Download run configuration JSON", config_json, "bb84_run_config.json", "application/json")
else:
    st.info("Choose settings and run one or more scenarios to see the connected pipeline results.")

st.divider()
st.caption(
    "Model scope: Qiskit Aer educational BB84. Parity-query counts are not a "
    "proven leakage bound. No authenticated classical channel, composable "
    "security proof, or certified secure-key generation is implemented."
)
