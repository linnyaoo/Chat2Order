# OWNER: Person 1
# Accuracy test: runs extract_orders on the sample cases in
# sample_data/accuracy_cases.json, compares the AI's answers with the
# expected ones, and writes the details to sample_data/accuracy_results.csv.
#
# Usage: python accuracy_test.py
# Each real API call takes a few seconds, so 5 cases take about 30 seconds.
import csv
import json
import os

from ai_extract import _get_secret, extract_orders

CASES_FILE = "sample_data/accuracy_cases.json"
RESULTS_FILE = "sample_data/accuracy_results.csv"


def load_cases(path=CASES_FILE):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["today"], data["cases"]


def normalise_order(order):
    """Only compare the fields the cases define: item, quantity, plan,
    pickup_date, far_area, paid. 'item' is compared loosely."""
    return {
        "item": str(order.get("item", "")).lower().replace(" ", "").replace("-", ""),
        "quantity": int(order.get("quantity", 0)),
        "plan": str(order.get("plan", "single")),
        "pickup_date": str(order.get("pickup_date", "")),
        "far_area": bool(order.get("far_area")),
        "paid": bool(order.get("paid")),
    }


def order_matches(expected, got):
    exp = normalise_order(expected)
    for actual in got:
        if normalise_order(actual) == exp:
            return True
    return False


def run_accuracy_test(cases_path=CASES_FILE, results_path=RESULTS_FILE):
    today, cases = load_cases(cases_path)
    model = _get_secret("ILMU_MODEL", "ilmu-glm-5.3-flash")
    print(f"Model: {model}   Today (fixed for test): {today}")
    print(f"Running {len(cases)} cases...\n")

    rows = []
    passed = 0
    for case in cases:
        try:
            got = extract_orders(case["message"], today=today)
        except Exception as exc:
            got = []
            print(f"FAIL  {case['name']}")
            print(f"      API error: {exc}")
            rows.append({
                "case": case["name"], "passed": "FAIL",
                "expected": json.dumps(case["expected"]),
                "got": f"API error: {exc}",
            })
            continue

        ok = (len(got) == len(case["expected"])
              and all(order_matches(exp, got) for exp in case["expected"]))
        status = "PASS" if ok else "FAIL"
        passed += ok
        print(f"{status}  {case['name']}")
        print(f"      expected: {case['expected']}")
        print(f"      got:      {json.dumps(got)}\n")
        rows.append({
            "case": case["name"], "passed": status,
            "expected": json.dumps(case["expected"]),
            "got": json.dumps(got),
        })

    percent = round(100 * passed / len(cases)) if cases else 0
    print(f"Overall: {passed}/{len(cases)} cases passed ({percent}%)")

    with open(results_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["case", "passed", "expected", "got"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Details saved to {results_path}")

    return passed, len(cases)


if __name__ == "__main__":
    run_accuracy_test()
