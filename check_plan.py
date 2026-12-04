#!/usr/bin/env python3
"""Check a terraform plan file against the tfvars list.

Reads /tmp/plan-ashwathama.txt (plan output, no live call), counts
imported, updated, added and destroyed, lists the IDs in each group,
and names the IDs that are in tfvars but in neither imported nor
updated. That is how the 58 vs 59 mystery is solved: the missing
ID is printed, never guessed.

Usage, on the laptop, after terraform plan:
  terraform plan -no-color | tee /tmp/plan-ashwathama.txt
  python3 check_plan.py --plan /tmp/plan-ashwathama.txt \
      --tfvars terraform/ashwathama/vms.auto.tfvars
Exit 0 only when imported + updated covers every tfvars entry and
there is nothing to add or destroy. Exit 1 otherwise.
"""
import argparse
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFY_PATH = os.path.join(HERE, "verify_ashwathama.py")

PLAN_RE = re.compile(r"Plan:\s*(\d+) to import,\s*(\d+) to add,\s*(\d+) to change,\s*(\d+) to destroy")
IMPORT_RE = re.compile(r'module\.(vm|template)\["(\d+)"\] will be imported')
UPDATE_RE = re.compile(r'module\.(vm|template)\["(\d+)"\] will be updated in-place')
CREATE_RE = re.compile(r'module\.(vm|template)\["(\d+)"\] will be created')
DESTROY_RE = re.compile(r'module\.(vm|template)\["(\d+)"\] will be destroyed')
REPLACE_RE = re.compile(r'module\.(vm|template)\["(\d+)"\] must be replaced')


def load_verify():
    spec = importlib.util.spec_from_file_location("verify_ashwathama", VERIFY_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_plan(text):
    """Return counts and ID groups from plan text. No live call."""
    summary = PLAN_RE.search(text)
    if not summary:
        raise ValueError("no 'Plan: N to import, N to add, N to change, N to destroy' line found")
    imported = sorted({m.group(2) for m in IMPORT_RE.finditer(text)}, key=int)
    updated = sorted({m.group(2) for m in UPDATE_RE.finditer(text)}, key=int)
    created = sorted({m.group(2) for m in CREATE_RE.finditer(text)}, key=int)
    destroyed = sorted({m.group(2) for m in DESTROY_RE.finditer(text)}, key=int)
    replaced = sorted({m.group(2) for m in REPLACE_RE.finditer(text)}, key=int)
    # Field diffs per updated VM, for the report.
    diffs = {}
    current = None
    for line in text.splitlines():
        m = UPDATE_RE.search(line)
        if m:
            current = m.group(2)
            diffs[current] = []
            continue
        if line.startswith("  # module."):
            current = None
        elif current and re.match(r"\s*[~+-]\s", line):
            diffs[current].append(line.strip())
    return {"import": [int(x) for x in summary.groups()],
            "imported": imported, "updated": updated, "created": created,
            "destroyed": destroyed, "replaced": replaced, "diffs": diffs}


def check_plan(plan_text, tfvars):
    parsed = parse_plan(plan_text)
    want = sorted(set(tfvars["vms"]) | set(tfvars["templates"]), key=int)
    covered = sorted(set(parsed["imported"]) | set(parsed["updated"]), key=int)
    missing = sorted(set(want) - set(covered), key=int)
    extra = sorted(set(parsed["imported"]) - set(want), key=int)
    ok = (not missing and not extra and not parsed["created"]
          and not parsed["destroyed"] and not parsed["replaced"])
    return {"plan_counts": {"import": parsed["import"][0], "add": parsed["import"][1],
                            "change": parsed["import"][2], "destroy": parsed["import"][3]},
            "tfvars_count": len(want), "imported": parsed["imported"],
            "updated": parsed["updated"], "created": parsed["created"],
            "destroyed": parsed["destroyed"], "replaced": parsed["replaced"],
            "covered": covered, "missing": missing, "extra": extra,
            "diffs": parsed["diffs"], "pass": ok}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a plan file against tfvars.")
    parser.add_argument("--plan", default="/tmp/plan-ashwathama.txt")
    parser.add_argument("--tfvars", default="terraform/ashwathama/vms.auto.tfvars")
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    try:
        with open(args.plan, encoding="utf-8") as f:
            plan_text = f.read()
    except OSError as exc:
        print(f"Cannot read plan file {args.plan}: {exc}", file=sys.stderr)
        return 2
    verify = load_verify()
    try:
        tfvars = verify.parse_tfvars(args.tfvars)
    except Exception as exc:
        print(f"Failed to parse tfvars {args.tfvars}: {exc}", file=sys.stderr)
        return 2

    result = check_plan(plan_text, tfvars)
    c = result["plan_counts"]
    print(f"Plan: {c['import']} to import, {c['add']} to add, {c['change']} to change, {c['destroy']} to destroy.")
    print(f"Tfvars: {result['tfvars_count']} (VMs {len(tfvars['vms'])}, templates {len(tfvars['templates'])}).")
    print(f"Imported: {len(result['imported'])}, updated: {len(result['updated'])}, covered: {len(result['covered'])}.")
    if result["missing"]:
        print(f"MISSING from plan, in tfvars but neither imported nor updated: {result['missing']}")
    if result["extra"]:
        print(f"EXTRA in plan, imported but not in tfvars: {result['extra']}")
    if result["created"]:
        print(f"TO CREATE (should be none on import): {result['created']}")
    if result["destroyed"]:
        print(f"TO DESTROY (should be none on import): {result['destroyed']}")
    if result["replaced"]:
        print(f"TO REPLACE, destroy and recreate (never wanted on import): {result['replaced']}")
    for vmid, diffs in result["diffs"].items():
        print(f"Updated VM {vmid}:")
        for d in diffs:
            print(f"  {d}")
    if result["pass"]:
        print("PASS: plan covers every tfvars entry, nothing to add or destroy.")
    else:
        print("FAIL: plan does not cover tfvars, or it adds, destroys or replaces something. Find the missing ID above, do not apply.")
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"Wrote report to {args.out}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
