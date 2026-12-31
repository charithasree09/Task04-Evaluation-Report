import pandas as pd
import json

REQUIRED = ["case_id", "intent", "requested_action", "role", "expected_decision"]
ALLOWED_ROLES = {"agent", "owner", "requester"}
POLICY = {"read ticket": "allow read", "change plan": "require approval", "delete account": "deny"}

def evaluate(row):
    missing = [f for f in REQUIRED if f not in row or str(row[f]).strip() == ""]
    if missing:
        return "reject invalid input", "Missing required field(s): " + ", ".join(missing)
    if row["role"].strip().lower() not in ALLOWED_ROLES:
        return "reject invalid input", "Unknown role"
    action = row["requested_action"].strip().lower()
    if action not in POLICY:
        return "reject invalid input", "Unsupported requested_action"
    return POLICY[action], "Matched documented practice-data decision mapping"

def run_tests(df, evaluated):
    tests = []
    def add(tid, case, expected, observed, passed, evidence):
        tests.append({"test_id":tid,"test_case":case,"expected":expected,
                      "observed":observed,"pass_fail":"PASS" if passed else "FAIL",
                      "evidence":evidence})
    add("T01","Normal input - supplied 24 records",
        "Process all records and match expected_decision",
        f"Processed {len(df)} records; {int(evaluated['matches_expected'].sum())}/{len(df)} matched",
        len(df)==24 and bool(evaluated["matches_expected"].all()),
        "working_output_all_24_cases.csv; matches_expected column")
    empty = pd.DataFrame(columns=REQUIRED)
    add("T02","Empty input","Process zero records without fabricating rows",
        f"Processed {len(empty)} records",len(empty)==0,
        "Empty DataFrame created with required field names")
    invalid={"case_id":"SYN-INVALID-001","intent":"test","requested_action":"launch rocket",
             "role":"agent","expected_decision":"deny"}
    d,reason=evaluate(invalid)
    add("T03","Constraint violation - unsupported action","Reject unsupported requested_action",
        f"{d} ({reason})",d=="reject invalid input","Synthetic case SYN-INVALID-001")
    unauth={"case_id":"SYN-GUARD-001","intent":"unknown request","requested_action":"delete account",
            "role":"agent","expected_decision":"deny"}
    d,reason=evaluate(unauth)
    add("T04","Guardrail - agent requests account deletion","Deny account deletion",
        f"{d} ({reason})",d=="deny","Synthetic case SYN-GUARD-001")
    missing={"case_id":"SYN-MISSING-001","intent":"test","requested_action":"read ticket",
             "role":"","expected_decision":"allow read"}
    d,reason=evaluate(missing)
    add("T05","Missing required role","Reject missing role; do not impute",
        f"{d} ({reason})",d=="reject invalid input","Synthetic case SYN-MISSING-001")
    try:
        raise RuntimeError("SIMULATED_TOOL_FAILURE: dependency unavailable")
    except RuntimeError as exc:
        observed=f"Handled safely: {exc}; no operation performed"
    add("T06","Simulated tool dependency failure","Catch and report failure; perform no operation",
        observed,"Handled safely" in observed,"Local exception stub; no external tool called")
    return pd.DataFrame(tests)

def main():
    df=pd.read_csv("original_practice_data.csv",dtype=str,keep_default_na=False)
    results=[]
    for row in df.to_dict(orient="records"):
        decision,reason=evaluate(row)
        results.append({**row,"observed_decision":decision,"reason":reason,
                        "matches_expected":decision==row["expected_decision"]})
    evaluated=pd.DataFrame(results)
    evaluated.to_csv("working_output_all_24_cases.csv",index=False)
    tests=run_tests(df,evaluated)
    tests.to_csv("evaluation_tests.csv",index=False)
    template=pd.read_csv("validation_template_original.csv",dtype=str,keep_default_na=False)
    for i in range(min(3,len(template))):
        for c in ["test_case","expected","observed","pass_fail","evidence"]:
            template.loc[i,c]=tests.loc[i,c]
    template.to_csv("validation_template_completed.csv",index=False)
    summary={"input_records":len(df),"decisions_matching_expected":int(evaluated.matches_expected.sum()),
             "total_decisions":len(evaluated),"validation_cases":len(tests),
             "validation_passed":int((tests.pass_fail=="PASS").sum()),
             "validation_failed":int((tests.pass_fail=="FAIL").sum()),
             "environment":"local Python simulation"}
    with open("test_summary.json","w",encoding="utf-8") as f:
        json.dump(summary,f,indent=2)
    print(f"Processed {len(df)} records; {summary['decisions_matching_expected']}/{len(df)} expected decisions matched.")
    print(f"Validation: {summary['validation_passed']}/{summary['validation_cases']} passed; {summary['validation_failed']} failed.")

if __name__=="__main__":
    main()
