# Aer study
290 records, 2775000 simulated transmissions.
Means across runs. Errors and deviations in percentage points. See summary.csv for dispersion.

|Scenario|Basis|Mean %|Expected %|Deviation|SE|
|---|---|---:|---:|---:|---:|
|ideal|Z|0.000|0.000|+0.000|0.000|
|ideal|X|0.000|0.000|+0.000|0.000|
|noise_only|Z|2.093|1.980|+0.113|0.064|
|noise_only|X|0.960|1.000|-0.040|0.055|
|eve_only|Z|24.888|25.000|-0.112|0.260|
|eve_only|X|24.800|25.000|-0.200|0.233|
|eve_plus_noise|Z|25.954|25.990|-0.036|0.323|
|eve_plus_noise|X|25.279|25.500|-0.221|0.223|

![Channel](comparison.png)

![Bit flip probability](bit.png)

![Phase flip probability](phase.png)

![Depolarizing probability](depol.png)

![Interception probability](interception.png)

![Transmitted qubits](size.png)

![Z test fraction](sampling.png)

![Transmitted qubits](estimation.png)
