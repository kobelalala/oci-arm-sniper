#!/usr/bin/env python3
"""Interactive setup wizard for OCI ARM Sniper.

Guides a first-time user through:
1. Checking the OCI CLI config (~/.oci/config) and API key.
2. Auto-discovering tenancy, availability domains, subnets and images
   through the official OCI SDK - no OCID copy-pasting required.
3. Writing a local config.json (git-ignored, chmod 600).

Your private key never leaves this machine; the wizard only reads the
public identifiers Oracle returns for your own tenancy.
"""
import json
import os
import stat
import sys

try:
    import oci
except ImportError:
    sys.exit("Missing dependency: pip install oci  (or run ./install.sh first)")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_OUT = os.path.join(ROOT, "config.json")


def ask(prompt, default=None):
    suffix = f" [{default}]" if default else ""
    val = input(f"{prompt}{suffix}: ").strip()
    return val or default


def choose(title, items, label):
    print(f"\n{title}")
    for i, item in enumerate(items, 1):
        print(f"  {i}. {label(item)}")
    while True:
        raw = input(f"Choose 1-{len(items)} [1]: ").strip() or "1"
        if raw.isdigit() and 1 <= int(raw) <= len(items):
            return items[int(raw) - 1]
        print("Invalid choice, try again.")


def main():
    print("=== OCI ARM Sniper setup wizard ===\n")
    print("Prerequisite: an Oracle Cloud account with an API key configured.")
    print("If ~/.oci/config does not exist yet, follow docs/SETUP.md first")
    print("(Console -> Profile -> API Keys -> Add API Key -> download config).\n")

    oci_config_file = os.path.expanduser(
        ask("OCI config file", "~/.oci/config"))
    if not os.path.exists(oci_config_file):
        sys.exit(f"Not found: {oci_config_file}. See docs/SETUP.md.")

    config = oci.config.from_file(oci_config_file)
    tenancy_id = config["tenancy"]
    print(f"\nTenancy: {tenancy_id}")
    print(f"Region:  {config.get('region', '(from config)')}")

    identity = oci.identity.IdentityClient(config)
    network = oci.core.VirtualNetworkClient(config)
    compute = oci.core.ComputeClient(config)

    ads = identity.list_availability_domains(tenancy_id).data
    ad = choose("Availability domain:", ads, lambda a: a.name)

    vcns = network.list_vcns(tenancy_id).data
    if not vcns:
        sys.exit("No VCN found. Create one in the Console "
                 "(Networking -> Virtual Cloud Networks -> Start VCN Wizard).")
    vcn = choose("VCN:", vcns, lambda v: f"{v.display_name} ({v.cidr_block})")

    subnets = network.list_subnets(tenancy_id, vcn_id=vcn.id).data
    public = [s for s in subnets if not s.prohibit_public_ip_on_vnic] or subnets
    subnet = choose("Subnet (public preferred):", public,
                    lambda s: f"{s.display_name} ({s.cidr_block})")

    print("\nLooking up latest Ubuntu ARM image...")
    images = compute.list_images(
        tenancy_id, operating_system="Canonical Ubuntu",
        shape="VM.Standard.A1.Flex", sort_by="TIMECREATED",
        sort_order="DESC").data
    if not images:
        sys.exit("No Ubuntu ARM image found in this region.")
    image = choose("Image:", images[:5],
                   lambda i: f"{i.display_name} ({i.time_created:%Y-%m-%d})")

    ocpus = ask("OCPUs (Always Free max 4 total)", "2")
    memory = ask("Memory GB (Always Free max 24 total)", "12")
    ssh_key = ask("SSH public key (paste contents of ~/.ssh/id_rsa.pub, "
                  "blank to skip)", "")
    tg_token = ask("Telegram bot token for notifications (blank to skip)", "")
    tg_chat = ask("Telegram chat id (blank to skip)", "") if tg_token else ""

    cfg = {
        "oci_config_file": oci_config_file,
        "compartment_id": tenancy_id,
        "availability_domain": ad.name,
        "subnet_id": subnet.id,
        "image_id": image.id,
        "shape": "VM.Standard.A1.Flex",
        "ocpus": float(ocpus),
        "memory_in_gbs": float(memory),
        "display_name": "A1-Flex-Sniper",
        "assign_public_ip": True,
        "ssh_public_key": ssh_key,
        "telegram_bot_token": tg_token,
        "telegram_chat_id": tg_chat,
        "capacity_wait_min": 180,
        "capacity_wait_max": 300,
        "error_wait": 300,
        "log_file": "sniper.log",
    }
    with open(CONFIG_OUT, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    os.chmod(CONFIG_OUT, stat.S_IRUSR | stat.S_IWUSR)
    print(f"\nWrote {CONFIG_OUT} (chmod 600).")
    print("Start sniping:  ./run.sh   (or: python3 src/sniper.py)")


if __name__ == "__main__":
    print("Choose setup mode:")
    print("  1. Auto-discover (recommended): wizard lists your AD/subnet/image, pick by number")
    print("  2. Manual OCID entry: guided copy-paste with format validation")
    mode = input("Mode [1]: ").strip() or "1"
    if mode == "2":
        manual_mode()
    else:
        main()


OCID_GUIDES = {
    "compartment_id": (
        "ocid1.tenancy.",
        "Tenancy OCID: Console -> top-right profile icon -> Tenancy: <name> "
        "-> copy the OCID shown under Tenancy Information."),
    "subnet_id": (
        "ocid1.subnet.",
        "Subnet OCID: Console -> Networking -> Virtual Cloud Networks -> "
        "your VCN -> Subnets -> click the public subnet -> copy OCID."),
    "image_id": (
        "ocid1.image.",
        "Image OCID: Console -> Compute -> Custom Images / Platform Images "
        "-> pick an Ubuntu aarch64 image -> copy OCID. "
        "(Auto mode finds this for you; manual mode only if you insist.)"),
}


def ask_ocid(field):
    prefix, guide = OCID_GUIDES[field]
    print(f"\n{guide}")
    while True:
        val = input(f"Paste {field} (starts with {prefix}...): ").strip()
        if val.startswith(prefix) and len(val) > len(prefix) + 10:
            print(f"  OK: {val[:24]}...{val[-6:]}")
            return val
        print(f"  That does not look like a {field} OCID "
              f"(must start with {prefix}). Check for extra spaces and retry.")


def manual_mode():
    """Foolproof manual OCID entry for users who prefer copy-paste."""
    print("\n=== Manual OCID mode ===")
    print("You will paste 3 OCIDs + 1 availability domain name.")
    print("Each step tells you exactly where to copy it from. "
          "Nothing is sent anywhere; values are written to local config.json.\n")
    oci_config_file = os.path.expanduser(ask("OCI config file", "~/.oci/config"))
    compartment_id = ask_ocid("compartment_id")
    print("\nAvailability domain: Console -> Compute -> Instances -> "
          "Create instance -> Placement shows names like "
          "'xxxx:US-SANJOSE-1-AD-1'. Copy the full name.")
    ad = ask("Availability domain")
    subnet_id = ask_ocid("subnet_id")
    image_id = ask_ocid("image_id")
    ocpus = ask("OCPUs (Always Free max 4 total)", "2")
    memory = ask("Memory GB (Always Free max 24 total)", "12")
    ssh_key = ask("SSH public key (blank to skip)", "")
    cfg = {
        "oci_config_file": oci_config_file,
        "compartment_id": compartment_id,
        "availability_domain": ad,
        "subnet_id": subnet_id,
        "image_id": image_id,
        "shape": "VM.Standard.A1.Flex",
        "ocpus": float(ocpus),
        "memory_in_gbs": float(memory),
        "display_name": "A1-Flex-Sniper",
        "assign_public_ip": True,
        "ssh_public_key": ssh_key,
        "telegram_bot_token": "",
        "telegram_chat_id": "",
        "capacity_wait_min": 180,
        "capacity_wait_max": 300,
        "error_wait": 300,
        "log_file": "sniper.log",
    }
    with open(CONFIG_OUT, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    os.chmod(CONFIG_OUT, stat.S_IRUSR | stat.S_IWUSR)
    print(f"\nWrote {CONFIG_OUT} (chmod 600). Start: ./run.sh")
