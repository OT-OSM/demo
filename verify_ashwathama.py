#!/usr/bin/env python3
"""Verify live Ashwathama against terraform/ashwathama/vms.auto.tfvars.

Read-only. GET only, token from env var only, no secrets in output.
Compares the live Proxmox list with the tfvars list, ID by ID and
field by field, and prints PASS or FAIL. Exit 0 only when live and
tfvars match exactly, including templates. Exit 1 otherwise.

Usage, on the laptop:
  export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<secret>'
  python3 verify_ashwathama.py --tfvars terraform/ashwathama/vms.auto.tfvars
Live source: GET /nodes/op-srv-01/qemu, then /config and
/status/current per VM. op-pvx2 is down on purpose and is ignored.
Field parsers are reused from fetch.py, never re-written here.
"""
import argparse
import importlib.util
import json
import os
import re
import sys

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HERE = os.path.dirname(os.path.abspath(__file__))
FETCH_PATH = os.path.join(HERE, "fetch.py")
SITE = {"host": "ashwathama.opstree.net", "node": "op-srv-01",
        "token_env": "PVE_TOKEN_ASHWATHAMA"}

# Fields compared per VM. memory_mb is skipped for VM 100, its memory
# block is omitted on purpose, see MEMORY_IGNORE_VM_IDS in fetch.py.
COMPARE_FIELDS = ["name", "cpu", "memory_mb", "bios", "agent_enabled",
                  "on_boot", "started", "cdrom_file_id", "cdrom_interface",
                  "cpu_type", "scsi_hardware", "cpu_numa", "cpu_hotplugged",
                  "nic_queues", "machine", "ostype", "bridge", "firewall"]


def load_fetch():
    spec = importlib.util.spec_from_file_location("fetch", FETCH_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- tfvars parser: small HCL reader for the generated file only ---
class HCLParseError(ValueError):
    pass


def _tokenize(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in " \t\r\n":
            i += 1
        elif c == "#":
            while i < n and text[i] != "\n":
                i += 1
        elif c in "{}[]=,":
            yield c
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while j < n:
                if text[j] == "\\" and j + 1 < n:
                    buf.append(text[j:j + 2])
                    j += 2
                elif text[j] == '"':
                    break
                else:
                    buf.append(text[j])
                    j += 1
            else:
                raise HCLParseError("unterminated string")
            yield json.loads('"' + "".join(buf) + '"')
            i = j + 1
        elif c.isalnum() or c in "_.-":
            j = i
            while j < n and (text[j].isalnum() or text[j] in "_.-"):
                j += 1
            yield text[i:j]
            i = j
        else:
            raise HCLParseError(f"unexpected character {c!r} at {i}")


def _parse_value(tokens, pos):
    tok = tokens[pos]
    if tok == "{":
        return _parse_object(tokens, pos + 1)
    if tok == "[":
        items, pos = [], pos + 1
        while tokens[pos] != "]":
            value, pos = _parse_value(tokens, pos)
            items.append(value)
            if tokens[pos] == ",":
                pos += 1
        return items, pos + 1
    if tok == "true":
        return True, pos + 1
    if tok == "false":
        return False, pos + 1
    if tok == "null":
        return None, pos + 1
    try:
        return int(tok), pos + 1
    except (TypeError, ValueError):
        pass
    try:
        return float(tok), pos + 1
    except (TypeError, ValueError):
        pass
    if isinstance(tok, str):
        return tok, pos + 1
    raise HCLParseError(f"bad value token {tok!r}")


def _parse_object(tokens, pos):
    obj = {}
    while tokens[pos] != "}":
        key = tokens[pos]
        if not isinstance(key, str) or tokens[pos + 1] != "=":
            raise HCLParseError(f"expected key = value at token {pos}")
        value, pos = _parse_value(tokens, pos + 2)
        obj[key] = value
        if tokens[pos] == ",":
            pos += 1
    return obj, pos + 1


def parse_tfvars(path):
    """Return {'vms': {id: entry}, 'templates': {id: entry}}."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    tokens = list(_tokenize(text)) + ["}"]
    top, _ = _parse_object(tokens, 0)
    vms = top.get("vms", {})
    templates = top.get("templates", {})
    if not isinstance(vms, dict) or not isinstance(templates, dict):
        raise HCLParseError("tfvars must have vms = {...} and templates = {...}")
    return {"vms": {str(k): v for k, v in vms.items()},
            "templates": {str(k): v for k, v in templates.items()}}


def _norm_disks(entry):
    out = {}
    for d in entry.get("disks") or []:
        if not isinstance(d, dict):
            continue
        out[str(d.get("interface"))] = {
            "datastore_id": d.get("datastore_id"),
            "size_gb": d.get("size_gb"),
            "file_format": d.get("file_format"),
            "iothread": d.get("iothread"),
            "backup": d.get("backup"),
            "replicate": d.get("replicate"),
        }
    return out


def _num(value):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def compare_entry(live, wanted, is_template):
    """Compare one live VM with one tfvars entry. Return field diffs."""
    diffs = []
    for field in COMPARE_FIELDS:
        if field == "memory_mb" and wanted.get("memory_ignore"):
            continue
        lv, wv = live.get(field), wanted.get(field)
        if field in ("cpu_hotplugged", "nic_queues", "memory_mb", "cpu"):
            lv, wv = _num(lv), _num(wv)
        if field == "tags":
            continue
        if lv is None or wv is None:
            if lv is None and wv is None:
                continue
            # One side missing: only a diff when the other side is a
            # real value, not an empty string.
            if lv in (None, "") and wv in (None, ""):
                continue
            diffs.append(f"{field}: live={lv!r} tfvars={wv!r}")
        elif lv != wv:
            diffs.append(f"{field}: live={lv!r} tfvars={wv!r}")
    live_tags = sorted((str(t) for t in live.get("tags") or []))
    want_tags = sorted((str(t) for t in wanted.get("tags") or []))
    if live_tags != want_tags:
        diffs.append(f"tags: live={live_tags} tfvars={want_tags}")
    live_disks = _norm_disks(live)
    want_disks = _norm_disks(wanted)
    for iface in sorted(set(live_disks) | set(want_disks)):
        if iface not in live_disks:
            diffs.append(f"disk {iface}: live=missing tfvars={want_disks[iface]}")
        elif iface not in want_disks:
            diffs.append(f"disk {iface}: live={live_disks[iface]} tfvars=missing")
        else:
            for key in ("datastore_id", "file_format", "iothread",
                        "backup", "replicate"):
                if live_disks[iface][key] != want_disks[iface][key]:
                    diffs.append(f"disk {iface} {key}: live={live_disks[iface][key]!r} "
                                 f"tfvars={want_disks[iface][key]!r}")
            if _num(live_disks[iface]["size_gb"]) != _num(want_disks[iface]["size_gb"]):
                diffs.append(f"disk {iface} size_gb: live={live_disks[iface]['size_gb']!r} "
                             f"tfvars={want_disks[iface]['size_gb']!r}")
    if live.get("template") != is_template:
        diffs.append(f"template: live={live.get('template')!r} "
                     f"tfvars={'template' if is_template else 'vm'}")
    return diffs


def compare_live_tfvars(live, tfvars):
    """Pure compare, used by tests. live/tfvars: {id: entry} plus template flag."""
    live_ids = set(live)
    want_ids = set(tfvars["vms"]) | set(tfvars["templates"])
    live_only = sorted(live_ids - want_ids, key=int)
    tfvars_only = sorted(want_ids - live_ids, key=int)
    matched, mismatches = [], {}
    for vmid in sorted(live_ids & want_ids, key=int):
        is_template = vmid in tfvars["templates"]
        wanted = tfvars["templates" if is_template else "vms"][vmid]
        diffs = compare_entry(live[vmid], wanted, is_template)
        if diffs:
            mismatches[vmid] = diffs
        else:
            matched.append(vmid)
    templates_live = sorted((k for k, v in live.items() if v.get("template")), key=int)
    templates_want = sorted(tfvars["templates"], key=int)
    return {"live_count": len(live_ids), "tfvars_count": len(want_ids),
            "live_only": live_only, "tfvars_only": tfvars_only,
            "matched": matched, "mismatches": mismatches,
            "templates_live": templates_live, "templates_tfvars": templates_want,
            "pass": not live_only and not tfvars_only and not mismatches
                    and templates_live == templates_want}


def fetch_live(fetch, session, base, node):
    """List live VMs/templates from Proxmox, GET only. Returns {id: entry}."""
    r = session.get(f"{base}/nodes/{node}/qemu", timeout=30)
    r.raise_for_status()
    listings = r.json().get("data", [])
    live = {}
    for listing in sorted(listings, key=lambda x: x.get("vmid", 0)):
        vmid = listing.get("vmid")
        if vmid is None:
            continue
        cfg = session.get(f"{base}/nodes/{node}/qemu/{vmid}/config",
                          timeout=30).json().get("data", {})
        status = session.get(f"{base}/nodes/{node}/qemu/{vmid}/status/current",
                             timeout=30).json().get("data", {})
        disks, nics = [], []
        for key in sorted(cfg):
            if fetch.DISK_KEYS.match(key) or key in ("efidisk0", "tpmstate0"):
                disks.append(fetch.parse_disk_device(key, cfg[key]))
            if fetch.NIC_KEYS.match(key):
                nics.append(fetch.parse_nic_device(key, cfg[key]))
        data_disks = [d for d in disks if d["kind"] == "data"]
        cdroms = [d for d in disks if d["kind"] == "cdrom"]
        first_nic = nics[0] if nics else {}
        tags = [t for t in re.split(r"[;,]", str(listing.get("tags", "") or ""))
                if t.strip()]
        live[str(vmid)] = {
            "name": str(cfg.get("name", listing.get("name", "")) or ""),
            "node": node,
            "template": bool(fetch.parse_template(cfg, listing)),
            "cpu": fetch.parse_int_or_none(cfg.get("cores", listing.get("cpus"))),
            "memory_mb": fetch.parse_int_or_none(cfg.get("memory")),
            "memory_ignore": vmid in fetch.MEMORY_IGNORE_VM_IDS,
            "disks": [{"interface": d["interface"], "datastore_id": d["datastore"],
                       "size_gb": d["size_gb"], "file_format": d["file_format"],
                       "iothread": d["iothread"], "backup": d["backup"],
                       "replicate": d["replicate"]} for d in data_disks],
            "bios": fetch.parse_bios(cfg.get("bios")),
            "agent_enabled": fetch.parse_agent(cfg.get("agent")),
            "on_boot": fetch.parse_onboot(cfg.get("onboot")),
            "started": fetch.parse_started(status, listing),
            "cdrom_file_id": cdroms[0]["file_id"] if cdroms else None,
            "cdrom_interface": cdroms[0]["interface"] if cdroms else None,
            "cpu_type": str(cfg.get("cpu", "") or "").strip() or None,
            "scsi_hardware": str(cfg.get("scsihw", "") or "").strip() or None,
            "cpu_numa": fetch.parse_numa(cfg.get("numa")),
            "cpu_hotplugged": fetch.parse_hotplugged(cfg),
            "nic_queues": fetch.parse_int_or_none(first_nic.get("queues")),
            "machine": str(cfg.get("machine", "") or "") or None,
            "ostype": str(cfg.get("ostype", "") or "") or None,
            "bridge": first_nic.get("bridge"),
            "firewall": first_nic.get("firewall"),
            "tags": tags,
            "description": str(cfg.get("description", "") or "").strip() or None,
            "hotplug": str(cfg.get("hotplug", "") or "").strip() or None,
            "cpu_affinity": str(cfg.get("affinity", "") or "").strip() or None,
            "initialization_upgrade": fetch.parse_ciupgrade(cfg.get("ciupgrade")),
        }
    return live


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify live Ashwathama vs tfvars, read-only.")
    parser.add_argument("--tfvars", default="terraform/ashwathama/vms.auto.tfvars")
    parser.add_argument("--site", default="ashwathama", choices=["ashwathama"])
    parser.add_argument("--host", default=SITE["host"])
    parser.add_argument("--node", default=SITE["node"])
    parser.add_argument("--token-env", default=SITE["token_env"])
    parser.add_argument("--tls-verify", action="store_true")
    parser.add_argument("--out", default=None, help="Write JSON report here, e.g. out/verify.json.")
    args = parser.parse_args(argv)

    token = os.environ.get(args.token_env, "")
    if not token:
        print(f"Set {args.token_env} first, e.g. export {args.token_env}='vishal@pam!token=secret'", file=sys.stderr)
        return 2
    fetch = load_fetch()
    session = requests.Session()
    session.headers.update({"Authorization": f"PVEAPIToken={token}"})
    session.verify = args.tls_verify
    base = f"https://{args.host}:8006/api2/json"
    print(f"Live source: GET {base}/nodes/{args.node}/qemu, then /config and /status/current per VM.")
    try:
        live = fetch_live(fetch, session, base, args.node)
    except Exception as exc:
        print(f"Failed to list live VMs: {str(exc).replace(token, '[REDACTED]')}", file=sys.stderr)
        return 2
    try:
        tfvars = parse_tfvars(args.tfvars)
    except Exception as exc:
        print(f"Failed to parse tfvars {args.tfvars}: {exc}", file=sys.stderr)
        return 2

    result = compare_live_tfvars(live, tfvars)
    print(f"Live: {result['live_count']} (VMs {result['live_count'] - len(result['templates_live'])}, templates {len(result['templates_live'])} {result['templates_live']})")
    print(f"Tfvars: {result['tfvars_count']} (VMs {len(tfvars['vms'])}, templates {len(tfvars['templates'])} {result['templates_tfvars']})")
    print(f"Matched: {len(result['matched'])}")
    if result["live_only"]:
        print(f"Live only, left behind, not in tfvars: {result['live_only']}")
    if result["tfvars_only"]:
        print(f"Tfvars only, stale, not live: {result['tfvars_only']}")
    for vmid, diffs in result["mismatches"].items():
        print(f"VM {vmid} field mismatches:")
        for d in diffs:
            print(f"  {d}")
    if result["pass"]:
        print("PASS: live and tfvars match exactly, nothing left behind.")
    else:
        print("FAIL: live and tfvars do not match. Do not apply until live-only, tfvars-only and mismatches are resolved.")
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"Wrote report to {args.out}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
