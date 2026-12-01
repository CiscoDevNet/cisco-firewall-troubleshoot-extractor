# Cisco Firewall Troubleshoot Bundle Extractor

Extract Cisco Secure Firewall troubleshoot bundles and organize key diagnostic
files for faster investigation and self-service troubleshooting.

## Use Case

When investigating a firewall issue, use the extractor to unpack a troubleshoot
bundle and collect key diagnostic files in one place. This helps you find the
relevant evidence for self-service troubleshooting.

## Features

- Supports FTD and FMC troubleshoot bundles and FXOS FPRM and BC1 bundles,
  including ASA FPRM bundles.
- Recursively extracts nested `.tar`, `.tar.gz`, `.tgz`, and `.gz` archives.
- Collects selected logs, reports, and command outputs in a separate folder.
- Preserves FXOS diagnostic paths and separates BC1 component archives to reduce
  filename collisions.
- Leaves the original input bundle unchanged and records extraction failures.
- Uses only the Python standard library.

## Requirements

- Python 3.12 or later.
- A local FTD, FMC, or FXOS troubleshoot bundle in tar format, including ASA
  FPRM bundles.
- Sufficient disk space for the extracted contents and selected copies.

## Installation

1. Install [Python 3.12 or later](https://www.python.org/downloads/).
2. On the repository page, select **Code > Download ZIP** and extract the ZIP,
   or clone the repository using Git.
3. Locate `cisco_fw_extractor.py` in the downloaded repository. No additional
   Python packages or configuration are required.

## Usage

Open a terminal in the directory where you want the output to be created. Run
the downloaded script with the path to your bundle:

### Windows (PowerShell)

```powershell
python C:\path\to\cisco_fw_extractor.py -f "C:\bundles\device-troubleshoot.tar.gz"
```

### macOS (Terminal)

The script uses Python's standard library and is expected to work on macOS, but
has not yet been tested on macOS. Check that `python3 --version` reports Python
3.12 or later, then run:

```bash
python3 /path/to/cisco_fw_extractor.py -f "/path/to/device-troubleshoot.tar.gz"
```

### Interactive Mode

On either platform, omit `-f` to enter the bundle path when prompted. For example,
on Windows:

```powershell
python C:\path\to\cisco_fw_extractor.py
```

Use `--help` to display all options, for example:

```bash
python3 /path/to/cisco_fw_extractor.py --help
```

## Output

The script creates these items in the **current working directory**, not
necessarily beside the input bundle:

| Item | Description |
| --- | --- |
| `<bundle-name>_extracted` | Recursively extracted bundle contents, retaining their directory structure. |
| `<bundle-name>_important files` | Copies of selected diagnostics from the bundle. |
| `failed_extractions.txt` | Appended error details, created when an operation fails. |

For FTD/FMC bundles, selected files are copied directly into the `important files`
folder, without their original parent directories. Selected directories retain
their contents. Files with the same name can overwrite one another in this copy;
the full extracted bundle retains the original directory structure. For FXOS,
selected reports and platform logs retain their relative paths. For BC1 bundles,
component archives are extracted into separate folders. Use a fresh output
directory when switching from an older version of the extractor. The original
bundle is not deleted; successfully processed nested archives in the extracted
copy are removed, while failed nested archives are retained.

The script returns exit code `0` on success, `1` for extraction or copy
failures, and `2` for invalid command-line usage. Missing optional diagnostics
are not treated as failures.

See the [FTD/FMC File Reference](FILE_REFERENCE.md) for descriptions of the
selected diagnostic files.

## Security and Privacy

Troubleshoot bundles and extracted files can contain sensitive configuration,
logs, network details, and other customer information. Keep them in an
authorized location and follow your organization's handling policies. Do not
upload bundles or extracted data to a public repository.

The extractor skips archive links and special files and checks extraction paths.
Only process bundles from trusted sources, and ensure sufficient disk space.

## Cisco Resources

- [Troubleshoot an Unresponsive Cisco Secure Firewall](https://www.cisco.com/c/en/us/support/docs/security/secure-firewall-threat-defense/223274-troubleshoot-an-unresponsive-cisco.html#toc-hId--747260475)
- [Collect Logs for Firepower Common Issues](https://www.cisco.com/c/en/us/support/docs/security/secure-firewall-threat-defense/220998-collect-logs-for-firepower-common-issues.html)
- [Cisco Secure Firewall Threat Defense troubleshooting documents](https://www.cisco.com/c/en/us/support/security/firepower-ngfw/products-tech-notes-list.html)

## License and Support

This project is licensed under the [Apache License 2.0](https://github.com/CiscoDevNet/cisco-firewall-troubleshoot-extractor/blob/main/LICENSE).
The script is provided as-is and is not supported by Cisco TAC.
