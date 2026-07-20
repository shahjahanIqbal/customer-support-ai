"""
Processes the CFPB Consumer Complaint Database sample (Elasticsearch-style
JSON export) into a flat CSV that the Complaint Agent / analytics module can
use, and demonstrates the ingestion pipeline for the full dataset.

The real, full dataset (16M+ records, updated daily) is available at:
    https://www.consumerfinance.gov/data-research/consumer-complaints/

Usage:
    python -m backend.training.prepare_complaint_data --data datasets/sampleConsumerFinanceData.json
"""
import argparse
import json
import csv


FIELDS = [
    "complaint_id", "product", "sub_product", "issue", "sub_issue",
    "company", "state", "zip_code", "date_received", "date_sent_to_company",
    "company_response", "timely", "submitted_via", "complaint_what_happened",
]


def load_hits(path: str):
    """Loads the CFPB Elasticsearch-style export. Falls back to a regex/brace
    scan if the file is a truncated excerpt (common with hand-trimmed sample
    files) that isn't valid, fully-closed JSON."""
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    try:
        data = json.loads(raw)
        return data.get("hits", {}).get("hits", [])
    except json.JSONDecodeError:
        return _extract_hit_objects(raw)


def _extract_hit_objects(raw: str):
    """Scans for top-level '_source': {...} objects and parses each one
    independently, tolerating a truncated/unclosed outer document."""
    hits = []
    marker = '"_source":'
    idx = 0
    while True:
        pos = raw.find(marker, idx)
        if pos == -1:
            break
        brace_start = raw.find("{", pos)
        if brace_start == -1:
            break
        depth = 0
        for i in range(brace_start, len(raw)):
            if raw[i] == "{":
                depth += 1
            elif raw[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        source = json.loads(raw[brace_start:i + 1])
                        hits.append({"_source": source})
                    except json.JSONDecodeError:
                        pass
                    idx = i + 1
                    break
        else:
            break
    return hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="datasets/sampleConsumerFinanceData.json")
    parser.add_argument("--out", default="datasets/complaints_processed.csv")
    args = parser.parse_args()

    hits = load_hits(args.data)
    print(f"Loaded {len(hits)} complaint records.")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for hit in hits:
            source = hit.get("_source", {})
            row = {field: source.get(field, "") for field in FIELDS}
            writer.writerow(row)

    print(f"Processed complaints written to {args.out}")
    print("Use this file to: (1) enrich the Complaint Agent's context, "
          "(2) power the Analytics Dashboard (Module 9) with real issue/product "
          "distributions, or (3) further fine-tune intent detection categories.")


if __name__ == "__main__":
    main()
