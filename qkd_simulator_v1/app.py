"""Streamlit interface for the educational BB84 QKD simulator."""
import pandas as pd
import streamlit as st

import main_qkd

st.set_page_config(page_title="BB84 QKD Simulator", page_icon="🔐", layout="wide")
st.title("🔐 BB84 Quantum Key Distribution Simulator")
st.caption("Educational simulation of basis sifting, intercept–resend eavesdropping, and channel noise.")
st.warning(
    "Research/learning tool only. The phase-error estimate is an educational proxy, "
    "not a composable BB84 security proof. This application does not certify or generate a secure key."
)

with st.sidebar:
    st.header("Simulation settings")
    n_qubits = st.slider("Number of transmitted qubits", 200, 5000, 1000, 100)
    sample_fraction = st.slider("Z-basis test-sample fraction", 0.05, 0.50, 0.20, 0.05)
    depol = st.slider("Depolarizing probability", 0.0, 0.10, 0.02, 0.005)
    flip = st.slider("Bit-flip probability", 0.0, 0.10, 0.01, 0.005)
    run_button = st.button("Run four scenarios", type="primary", use_container_width=True)

st.markdown("### Scenarios")
st.write("The simulator compares an ideal channel, noise only, an intercept–resend Eve, and Eve combined with noise.")

if run_button:
    main_qkd.Z_SAMPLE_FRACTION = sample_fraction
    alice_bits = main_qkd.generate_random_bits(n_qubits)
    alice_bases = main_qkd.generate_random_bits(n_qubits)
    bob_bases = main_qkd.generate_random_bits(n_qubits)
    eve_bases = main_qkd.generate_random_bits(n_qubits)

    scenarios = [
        ("Ideal", False, 0.0, 0.0),
        ("Noise only", False, depol, flip),
        ("Eve only", True, 0.0, 0.0),
        ("Eve + noise", True, depol, flip),
    ]
    results = []
    progress = st.progress(0, text="Preparing simulation...")
    try:
        for i, (name, eve, dprob, fprob) in enumerate(scenarios, start=1):
            result = main_qkd.run_experiment(
                name, eve, dprob, fprob,
                alice_bits, alice_bases, bob_bases, eve_bases
            )
            results.append(result)
            progress.progress(i / len(scenarios), text=f"Completed {name}")
    except Exception as exc:
        st.error(f"Simulation failed: {exc}")
        st.info("Check that the project's requirements are installed in the active virtual environment.")
        st.stop()

    rows = []
    for r in results:
        sample = r.get("z_sample") or {}
        phase = r.get("phase_estimation") or {}
        rows.append({
            "Scenario": r["name"],
            "Z sifted bits": r["z_length"],
            "X test bits": r["x_length"],
            "Z QBER (%)": r["z_qber"],
            "X observed error (%)": r["x_qber"],
            "Z sample size": sample.get("sample_size"),
            "Z sample errors": sample.get("sample_errors"),
            "Z sample QBER (%)": sample.get("sample_qber"),
            "Remaining Z bits": len(sample.get("alice_remaining", [])),
            "Phase-error proxy upper (%)": phase.get("phase_error_upper"),
        })
    df = pd.DataFrame(rows)
    st.session_state["qkd_results"] = df
    st.session_state["qkd_raw_results"] = results

if "qkd_results" in st.session_state:
    df = st.session_state["qkd_results"]
    st.subheader("Scenario comparison")
    st.dataframe(df, use_container_width=True, hide_index=True)
    chart_df = df.set_index("Scenario")[["Z QBER (%)", "X observed error (%)"]]
    st.bar_chart(chart_df)
    c1, c2 = st.columns(2)
    c1.metric("Qubits per scenario", n_qubits if run_button else "See run settings")
    eve_row = df[df["Scenario"] == "Eve only"]
    if not eve_row.empty and pd.notna(eve_row.iloc[0]["Z QBER (%)"]):
        c2.metric("Eve-only Z QBER", f"{eve_row.iloc[0]['Z QBER (%)']:.2f}%")
    st.download_button(
        "Download results as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="bb84_qkd_results.csv",
        mime="text/csv",
    )
    st.subheader("Interpretation")
    st.markdown(
        "- **Ideal:** should produce approximately zero QBER in the absence of channel noise.\n"
        "- **Noise only:** shows errors introduced by the configured channel model.\n"
        "- **Eve only:** intercept–resend generally introduces errors because Eve may measure in the wrong basis.\n"
        "- **Eve + noise:** combines both effects.\n\n"
        "The X-basis value labelled *phase-error proxy* is for educational comparison only. "
        "It must not be interpreted as a proven security bound or used to claim a secure final key."
    )
else:
    st.info("Choose settings in the sidebar and click **Run four scenarios** to begin.")

st.divider()
st.caption("Model scope: BB84-style prepare-and-measure simulation using Qiskit Aer. No authenticated classical channel, composable security proof, or certified key generation is implemented.")
