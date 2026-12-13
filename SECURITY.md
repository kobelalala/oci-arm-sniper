# Security Policy

## Threat model

This tool runs with credentials that can create cloud resources. The design goal is that a user can verify, in minutes, that nothing else happens.

## Guarantees

1. **No exfiltration.** The only outbound connections are to Oracle Cloud APIs (official `oci` SDK) and, if the user configures it, `api.telegram.org`. There is no telemetry, update check, or analytics endpoint. Verify: `grep -rnE "https?://" src/ install.sh run.sh`.
2. **No hardcoded secrets or identifiers.** The repository contains no OCIDs, tokens, or author infrastructure. All identifiers come from the user's own tenancy via the setup wizard.
3. **Local-only config.** `config.json` may contain a Telegram bot token; the wizard writes it with `chmod 600` and `.gitignore` excludes it. Never commit it.
4. **No shelling out.** The Python code does not execute shell commands, download code, or eval input. `install.sh` only creates a venv and pip-installs `requirements.txt` (the official `oci` SDK).

## Recommended hardening

- Create a dedicated IAM user for sniping instead of using your tenancy administrator:
  - Group policy example (replace compartment name):
    `Allow group snipers to manage instance-family in compartment <your-compartment>`
    `Allow group snipers to use virtual-network-family in compartment <your-compartment>`
    `Allow group snipers to read all-resources in tenancy`
- Keep the API private key at `~/.oci/*.pem` with `chmod 600`.
- Review `config.json` shape values before running to stay inside Always Free limits.

## Reporting

Open a GitHub issue for suspected vulnerabilities. Please do not paste private keys, tokens, or full OCIDs into issues.
