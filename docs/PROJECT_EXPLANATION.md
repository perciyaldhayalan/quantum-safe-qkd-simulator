# Following a signal through BB84

## Two ways to encode a bit

Start with |0⟩. In `main_qkd.create_alice_circuits`, an X gate changes it to |1⟩ for bit 1. For the X basis a Hadamard then maps |0⟩ to |+⟩ and |1⟩ to |−⟩. Each of these states gives equally likely outcomes in the Z basis. Bob applies another Hadamard for an X readout before measuring in Z. Two Hadamards cancel, so a matched basis recovers the input on the ideal channel.

Alice and Bob draw independent, fair bases. They compare basis labels and keep matches. Of N transmissions, about N/4 survive in Z and N/4 in X. The raw measurement record includes mismatches. Only the sifted Z string is used as raw key material here. In each basis the simulator divides disagreements by the number of matches. A missing denominator gives an undefined rate.

## Channel checks

The existing intercept-resend teaching scenario uses a random basis. Conditional on a sifted signal, the intermediate basis differs half the time. In that case Bob gets a random answer, wrong half the time. The resulting ideal error fraction is 1/2 × 1/2 = 1/4 for full interception.

The identity instruction marks one noisy channel before Bob's basis rotation. With an intermediate measurement, only the last transmission gets noise. Qiskit's single-qubit depolarising parameter d mixes the input with the maximally mixed state with weight d. This contributes d/2 errors. Independent Pauli X flips change Z outcomes and Pauli Z flips change X outcomes. A second flip cancels a first. With relevant flip probability f the total error fraction is

    q = (d/2)(1-f) + (1-d/2)f = d/2 + (1-d)f.

For interception fraction e, half of intercepted signals lose their basis correlation. Those give random outcomes even after this channel. Averaging gives (1−e/2)q + e/4. These are ensemble means for this memoryless model. A measured QBER alone cannot identify the cause of errors.

## Sampling and the budget

In `qkd_pipeline.run_pipeline`, Alice and Bob disclose all X results and a uniform Z sample without replacement. Public bits cannot stay in the private candidate. The simulator also knows the full Z diagnostic, which the threshold decision does not use. Either test rate above 11% stops the default demonstration. This threshold is a configurable classroom rule.

For m disclosed Z bits and r remaining, N=m+r. The classical Serfling calculation adds sqrt((r+1) ln(1/δ)/(2mN)) to the sample fraction, caps the population estimate at one, subtracts the observed error count from the corresponding population count and divides by r, again capping at one. The code splits epsilon equally between two calculations (δ=5×10⁻⁷ by default). Applying the same calculation to X observations is an illustrative phase proxy. A quantum proof relating complementary measurements is missing.

The illustrative budget uses r[1−h₂(phase)] rounded down, less 1.16r h₂(bit) rounded up and a 60-bit reserve. Each entropy uses the worst case within its interval, reaching one bit for any upper limit at or above 50%. Small samples give wide intervals. Enlarging the sample also reduces r. Negative values mean the model supports no positive length. Even a positive value certifies nothing.

## Comparing the candidates

`cascade_error_correction_v2.reconcile` compares block parities. A mismatch identifies an odd error count. Splitting the block locates one error, and flipping it prompts rechecks of earlier blocks. Even errors can cancel in parity. The simulator directly compares both strings and stops on residual differences. It counts parity comparisons, including repeated checks. This count does not establish transcript leakage.

After equality, the two reconciled candidates may enter a separate demonstration. In `toeplitz_hash`, matrix entry (i,j) uses public seed bit i−j+r−1. Equal diagonals share a bit. Each output bit is the XOR of selected input bits, giving an m-by-r binary map with r+m−1 seed bits. The demo caps m at r and can run with a negative budget. Agreement only verifies the computation. There is no proven secure key.

## Exercises

1. List the gates for bit 1 in X. Predict the outcome if Bob skips his Hadamard, then run the mismatch test.
2. Set the phase-flip probability to 0.1 with other noise zero. Compare Z and X in the dashboard.
3. In the research summary, filter for sampling and compare remaining bits and budget at 10% and 50%. Explain why the largest sample need not give the largest budget.
4. Run the smoke study twice with the same seed in different output folders. Compare raw CSVs, then change the seed.

