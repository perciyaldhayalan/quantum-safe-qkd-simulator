"""Small presentation/export helpers shared by the dashboard and tests."""


def build_result_row(result: dict) -> dict:
    pe = result["parameter_estimation"] or {}
    ec = result["error_correction"] or {}
    pa = result["privacy_amplification_demo"] or {}
    return {
        "Scenario": result["scenario"],
        "Status": result["status"],
        "Z diagnostic QBER (%)": result["qber"]["z_full_diagnostic_percent"],
        "Seed": result["config"]["seed"],
        "Intercepted": result["counts"]["intercepted"],
        "Remaining Z": pe.get("z_remaining_bits"),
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
        "PA requested bits": result["config"].get("pa_output_length"),
        "PA actual bits": pa.get("actual_output_length"),
        "Demo hashes match": pa.get("alice_bob_match"),
    }


def build_export_records(results: list[dict]) -> list[dict]:
    """Include configuration and actual post-processing outcome per scenario."""
    records = []
    for result in results:
        pa = result["privacy_amplification_demo"] or {}
        records.append({
            "scenario": result["scenario"],
            "status": result["status"],
            "configuration": result["config"],
            "requested_pa_output_length": result["config"].get("pa_output_length"),
            "actual_pa_output_length": pa.get("actual_output_length"),
            "counts": result["counts"],
            "qber": result["qber"],
            "parameter_estimation": result["parameter_estimation"],
            "educational_key_budget": result["educational_key_budget"],
            "error_correction": result["error_correction"],
            "privacy_amplification_demo": result["privacy_amplification_demo"],
            "abort_reason": result["abort_reason"],
        })
    return records
