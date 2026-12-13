#!/usr/bin/env python3
"""OCI ARM Sniper - retry launching an Oracle Cloud Always Free A1.Flex
instance until capacity is available.

Security model:
- All credentials stay on your machine. This program only talks to
  Oracle Cloud APIs (via the official `oci` SDK) and, optionally,
  the Telegram Bot API if you configure a bot token yourself.
- No telemetry, no analytics, no third-party endpoints.
- Configuration is read from a local JSON file you create with the
  setup wizard (`python3 src/setup_wizard.py`). Nothing is hardcoded.
"""
import json
import os
import random
import sys
import time
from datetime import datetime

try:
    import oci
except ImportError:
    sys.exit("Missing dependency: pip install oci  (or run ./install.sh)")

CONFIG_PATH = os.environ.get(
    "OCI_SNIPER_CONFIG",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config.json"),
)


def load_config(path=CONFIG_PATH):
    if not os.path.exists(path):
        sys.exit(
            f"Config not found: {path}\n"
            "Run the setup wizard first:  python3 src/setup_wizard.py"
        )
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    required = ["compartment_id", "availability_domain", "subnet_id", "image_id"]
    missing = [k for k in required if not cfg.get(k)]
    if missing:
        sys.exit(f"Config missing fields: {', '.join(missing)}. Re-run the setup wizard.")
    return cfg


def log(msg, log_file=None):
    text = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(text, flush=True)
    if log_file:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def notify(cfg, text):
    """Optional Telegram notification. Only runs if YOU set a bot token."""
    token = cfg.get("telegram_bot_token")
    chat_id = cfg.get("telegram_chat_id")
    if not token or not chat_id:
        return
    try:
        import urllib.request
        import urllib.parse

        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage", data=data
        )
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:  # notification failure must never stop the sniper
        print(f"Telegram notify failed (ignored): {e}")


def build_launch_details(cfg):
    return oci.core.models.LaunchInstanceDetails(
        compartment_id=cfg["compartment_id"],
        availability_domain=cfg["availability_domain"],
        shape=cfg.get("shape", "VM.Standard.A1.Flex"),
        shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(
            ocpus=float(cfg.get("ocpus", 2)),
            memory_in_gbs=float(cfg.get("memory_in_gbs", 12)),
        ),
        display_name=cfg.get("display_name", "A1-Flex-Sniper"),
        create_vnic_details=oci.core.models.CreateVnicDetails(
            subnet_id=cfg["subnet_id"],
            assign_public_ip=bool(cfg.get("assign_public_ip", True)),
        ),
        source_details=oci.core.models.InstanceSourceViaImageDetails(
            image_id=cfg["image_id"]
        ),
        metadata=(
            {"ssh_authorized_keys": cfg["ssh_public_key"]}
            if cfg.get("ssh_public_key")
            else None
        ),
    )


def classify_error(err_text):
    low = err_text.lower()
    if "out of host capacity" in low or "capacity" in low:
        return "capacity"
    if "too many requests" in low or "429" in low:
        return "rate_limit"
    if "limitexceeded" in low or "limit exceeded" in low:
        return "limit"
    return "other"


def main():
    cfg = load_config()
    oci_config = oci.config.from_file(cfg.get("oci_config_file", "~/.oci/config"))
    compute = oci.core.ComputeClient(oci_config)
    log_file = cfg.get("log_file", "sniper.log")
    cap_min = int(cfg.get("capacity_wait_min", 180))
    cap_max = int(cfg.get("capacity_wait_max", 300))
    err_wait = int(cfg.get("error_wait", 300))
    attempt = 0

    log(f"Sniper started: {cfg.get('shape', 'VM.Standard.A1.Flex')} "
        f"{cfg.get('ocpus', 2)} OCPU / {cfg.get('memory_in_gbs', 12)} GB "
        f"in {cfg['availability_domain']}", log_file)
    notify(cfg, "OCI ARM Sniper started.")

    while True:
        attempt += 1
        try:
            result = compute.launch_instance(build_launch_details(cfg))
            instance = result.data
            log(f"SUCCESS after {attempt} attempts. Instance: {instance.id}", log_file)
            notify(cfg, f"OCI ARM Sniper SUCCESS!\nInstance: {instance.id}")
            return 0
        except Exception as e:
            kind = classify_error(str(e))
            if kind == "capacity":
                wait = random.randint(cap_min, cap_max)
                log(f"[{attempt}] Out of capacity, retry in {wait}s", log_file)
            elif kind == "rate_limit":
                wait = err_wait * 2
                log(f"[{attempt}] Rate limited (429), backing off {wait}s", log_file)
            elif kind == "limit":
                log(f"[{attempt}] Service limit exceeded - check your tenancy "
                    f"limits / existing instances. Retrying in {err_wait}s", log_file)
                wait = err_wait
            else:
                log(f"[{attempt}] Error: {e} - retry in {err_wait}s", log_file)
                wait = err_wait
            time.sleep(wait)


if __name__ == "__main__":
    raise SystemExit(main())
