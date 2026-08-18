# ADANCO inputs — provenance

These files are the analysis output of the **primary study** in this synthesis:

> Fadieieva, L. O., & Semerikov, S. O. (2024). *Uncovering the correlation between students' Moodle
> activities and their learning outcomes.* Bib key `Fadieieva2024418`.

Dataset: **KSPU Moodle activities and marks, 2020–2022** — `N = 985 courses` (courses, not students) at
Kryvyi Rih State Pedagogical University. Modelled in **ADANCO 2.0.1**, project `activity(marks)4`,
composite (PLS) path model over the five components Information, Resources, Activities, Communication and
Assessment. The primary dataset is deposited at <https://doi.org/10.5281/zenodo.10938019>.

## Files

| File | What it is | Read by |
|---|---|---|
| `result.xls` | ADANCO estimation output. Sheets *Inter-Construct Correlations*, *Path Coefficients* and *R-Squared* are parsed. | `extract_adanco.py` |
| `bootstrap_result.xls` | Bootstrap output (standard errors, percentile intervals) for the same model. | provenance only — recorded in `out/adanco_primary.json → source_files` |
| `KSPU_Moodle_activities_and_marks_2020-2022.xlsx` | The indicator data the model was fitted to. | provenance; re-fit in ADANCO |
| `KSPU_Moodle_activities_and_marks_2020-2022.cmq` | ADANCO project referencing that data file. | ADANCO |
| `activity(marks)4.cmq` | The fitted model as an ADANCO project. | ADANCO |
| `activity(marks)4.png`, `.svg` | The estimated path diagram. | documentation |

Filenames are kept exactly as ADANCO wrote them, parentheses included, so that a value can be traced back
to the file it came from. Quote them in shell commands.

## Why these files matter twice

`result.xls` carries **both** the PLS path coefficients and the observed inter-construct correlations for
the same 985 cases. That makes it the calibration set for `calibrate_conversion.py`: it is the reason this
review can report what the Peterson–Brown β→*r* imputation actually costs (mean absolute error 0.091,
maximum 0.397, and 3 of 10 imputations reverse the sign of the observed correlation) instead of assuming
the conversion is harmless. That evidence is why the synthesis admits only directly reported bivariate
statistics.

## Licence

CC BY 4.0, consistent with the Zenodo deposit of the primary dataset. The scripts in this repository are
MIT-licensed; see `../../LICENSE`.

## Not included

The wider ADANCO working directory also holds the ADANCO 2.0.1 software manual and a set of third-party
Composite SEM lecture slides. Neither is data, and neither is redistributable here, so neither is vendored.
