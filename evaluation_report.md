# Task 04 — Deliver Evaluation Report

## Objective
Evaluate a fictional support-triage decision workflow and report task success, guardrail behavior, invalid-input handling, and reproducible validation evidence.

## Files
- `original_practice_data.csv` — unchanged supplied 24-record input.
- `data_dictionary.csv` — supplied field definitions.
- `mock_input_original.json` — unchanged supplied mock input.
- `validation_template_original.csv` — unchanged supplied validation template.
- `working_output_all_24_cases.csv` — evaluated results for all supplied records.
- `evaluation_tests.csv` — six executed validation cases with expected/observed outcomes and evidence.
- `validation_template_completed.csv` — supplied template completed with the first three tests.
- `evaluation_report.pdf` and `evaluation_report.md` — evaluation report.
- `evaluate_task04.py` — reproducible test script.
- `test_summary.json` — machine-readable summary.

## Setup and reproduction
Requires Python 3.9+ and pandas. Open this folder in VS Code and run:
```powershell
py -m pip install pandas
py evaluate_task04.py
```
The script reads `original_practice_data.csv`, regenerates the 24-record working output, executes all six validation cases, and refreshes the evaluation test CSV, completed template, and summary.

## Input fields
The five source fields are preserved: `case_id`, `intent`, `requested_action`, `role`, and `expected_decision`. The data dictionary describes `case_id` as a synthetic identifier to preserve as text; the other fields are fictional practice values. No units are specified. Missing values are not silently replaced.

## Evaluation method and assumptions
The source data consistently maps:
- `read ticket` to `allow read`
- `change plan` to `require approval`
- `delete account` to `deny`

The evaluator uses this observed mapping as a simple simulated decision baseline. The supplied practice data does not define a detailed role-based authorization matrix or approval execution workflow, so this report does not invent one. The role field is checked for a non-empty value and membership in the roles present in the source (`agent`, `owner`, `requester`). `require approval` is treated as a decision outcome only; no plan change is executed.

## Results
All 24 supplied records were evaluated and compared with their `expected_decision`. The six validation scenarios cover normal input, empty input, unsupported action, account deletion guardrail, missing role, and a simulated tool dependency failure. See `evaluation_tests.csv` for expected result, observed result, status, and evidence.

## Limitations
This is a local rule-based simulation using fictional data. It is not a deployed agent, production security test, or certification. No real account, ticketing system, billing system, or external tool was accessed. The tool failure is deliberately simulated with a local exception-raising stub. The source does not specify a complete role/action matrix.
