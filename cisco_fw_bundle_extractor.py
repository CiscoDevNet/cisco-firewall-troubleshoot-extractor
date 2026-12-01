"""Extract Cisco FTD, FMC, and FXOS (FPRM/BC1) troubleshoot bundles.

Requires Python 3.12 or newer and only the standard library.

The original bundle is kept unchanged. Contents are written beneath
<bundle-name>_extracted in the current working directory. Nested .tar, .tar.gz,
.tgz, and .gz files are expanded recursively; only successfully processed nested
archives are deleted. Links and special files are skipped, and Windows-invalid
filename characters are replaced with underscores.

FTD/FMC diagnostics retain the original flattened important-file selection.
FXOS bundles are recognized by tech_support_brief or sam_techsupportinfo rather
than by an FTD/FMC results-directory layout. Their key reports and platform/SAM
logs are copied with relative paths preserved to avoid filename collisions.
BC1 component archives get separate folders, as in fxos_parser.py, so files from
FPRM, CIMC, MEZZ, and IOCard archives cannot overwrite one another.

Errors are printed and appended to failed_extractions.txt. Missing optional
diagnostics are not failures. Exit status is 1 on extraction/copy failure.
Run `python cisco_fw_bundle_extractor.py --help` for usage and examples.
"""

import argparse
import copy
from dataclasses import dataclass
import gzip
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tarfile
import tempfile
import time
from typing import Optional, Sequence
import zlib

# Copyright 2026 Cisco Systems, Inc. and its affiliates
# 
# SPDX-License-Identifier: Apache-2.0
__author__ = ["Mikis Zafeiroudis (mzafeiro)"]
__version__ = "3.0"

# Relative to the FTD/FMC results directory; preserve the original selection.
IMPORTANT_FILES = (
    Path("dir-archives", "etc", "sf", "patch_history_detailed"),
    Path("dir-archives", "etc", "sf", "ims.conf"),
    Path("dir-archives", "var-log", "messages"),
    Path("dir-archives", "var-log", "action_queue.log"),
    Path("dir-archives", "var-log", "process_stderr.log"),
    Path("dir-archives", "var-log", "process_stdout.log"),
    Path("dir-archives", "var-log", "top.log"),
    Path("dir-archives", "var-log", "iotop.log"),
    Path("dir-archives", "var-log", "ASAconsole.log"),
    Path("dir-archives", "var-log", "sf", "policy_deployment.log"),
    Path("dir-archives", "var-log", "CGroups.log"),
    Path("dir-archives", "var-log", "ngfwManager.log"),
    Path("dir-archives", "mnt-disk0-log", "fover_trace.log"),
    Path("dir-archives", "mnt-disk0-log", "cluster_trace.log"),
    Path("dir-archives", "mnt-disk0-log", "asa-appagent.log"),
    Path("dir-archives", "var-opt-CSCOpx-MDC-log-operation", "usmsharedsvcs.log"),
    Path("dir-archives", "var-opt-CSCOpx-MDC-log-operation", "vmssharedsvcs.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "portmgr.out"),
    Path("dir-archives", "opt-cisco-platform-logs", "prune_cores.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "ntp.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "ssp-shutdown.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "svc_sam_dme.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "asa-appagent.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "svc_sam_appAG.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "asa-ssp_ntp.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "svc_sam_portAG.log"),
    Path("dir-archives", "opt-cisco-platform-logs", "sysmgr", "sam_logs", "topout.log"),
    Path("command-outputs", "for CORE in `ls var-common _ grep core`; do file var-common-${CORE}; done.output"),
    Path("command-outputs", "for CORE in `ls opt-cisco-csp-cores _ grep core`; do file -opt-cisco-csp-cores-${CORE}; done.output"),
    Path("command-outputs", "for CORE in `ls var-data-cores _ grep core`; do file -var-data-cores-${CORE}; done.output"),
    Path("command-outputs", "ifconfig -a.output"),
    Path("command-outputs", "hwclock -r.output"),
    Path("command-outputs", "date.output"),
    Path("command-outputs", "df -a.output"),
    Path("command-outputs", "df -k.output"),
    Path("command-outputs", "ls -RAlsht --ignore=nfs --ignore=mnt --ignore=shm --ignore=media --ignore=home .output"),
    Path("command-outputs", "lsof -n.output"),
    Path("dir-archives", "etc", "sf", "update_state.json"),
    Path("dir-archives", "etc", "sf", "device_info.json"),
    Path("dir-archives", "var-log", "backup.log"),
    Path("command-outputs", "Lina_troubleshoot"),
)

FXOS_REPORTS = frozenset({
    "tech_support_brief", "sam_techsupportinfo", "sw_techsupportinfo",
    "sw_kernel_trace_log", "list_of_device_cores", "mgmt_ip_debug_info",
    "rommon-log", "rasdaemon.out",
})
FXOS_MARKERS = frozenset({"tech_support_brief", "sam_techsupportinfo"})
ARCHIVE_ERRORS = (OSError, EOFError, tarfile.TarError, zlib.error)


@dataclass
class ExtractionStats:
    """Track writes, including intermediate archives, independently for each run."""

    files: int = 0
    failures: int = 0
    bytes_written: int = 0


def bundle_name(path: Path) -> str:
    """Remove an archive suffix without discarding dots in the remaining name."""
    for suffix in (".tar.gz", ".tgz", ".tar"):
        if path.name.lower().endswith(suffix):
            return path.name[:-len(suffix)]
    return path.stem


class BundleExtractor:
    """Recursively unpack bundles and collect diagnostics for their detected layout."""

    def __init__(self, failure_log: Path) -> None:
        self.failure_log = failure_log
        self.stats = ExtractionStats()

    def record_failure(self, path: object, error: object) -> None:
        """Print and persist errors rather than silently skipping failed operations."""
        message = f"{path}: {error}"
        self.stats.failures += 1
        print(f"Error: {message}", file=sys.stderr)
        with self.failure_log.open("a", encoding="utf-8") as log:
            log.write(f"{message}\n")

    def extract_member(
        self, archive: tarfile.TarFile, member: tarfile.TarInfo, destination: Path
    ) -> Optional[Path]:
        """Extract a regular file or directory; return files for nested expansion."""
        if not (member.isfile() or member.isdir()):
            print(f"Skipped link or special file: {member.name}")
            return None

        # Tar paths always use POSIX separators, including on Windows.
        original = PurePosixPath(member.name)
        if original.is_absolute() or ".." in original.parts:
            raise ValueError(f"Archive member escapes its destination: {member.name}")
        sanitized = re.sub(r'[<>:"\\|?*]', "_", member.name)
        target = destination.joinpath(*PurePosixPath(sanitized).parts)
        root, resolved = destination.resolve(), target.resolve()
        # Resolving existing paths also catches directory links left by a prior run.
        if root not in resolved.parents and (resolved != root or not member.isdir()):
            raise ValueError(f"Archive member escapes its destination: {member.name}")

        safe_member = copy.copy(member)
        safe_member.name = sanitized
        archive.extract(safe_member, path=destination, filter="data")
        print(f"Extracted: {sanitized}")
        if member.isfile():
            self.stats.files += 1
            self.stats.bytes_written += member.size
            return target
        return None

    def extract_archive(self, source: Path, destination: Path) -> bool:
        """Expand successfully written members after all their siblings are written."""
        failures_before = self.stats.failures
        nested_files = []
        try:
            destination.mkdir(parents=True, exist_ok=True)
            with tarfile.open(source, "r:*") as archive:
                print(f"Starting extraction of {source}")
                for member in archive:
                    try:
                        target = self.extract_member(archive, member, destination)
                        if target is not None:
                            nested_files.append(target)
                    except (*ARCHIVE_ERRORS, ValueError) as error:
                        self.record_failure(f"{source} -> {member.name}", error)
        except ARCHIVE_ERRORS as error:
            self.record_failure(source, error)
            return False

        for path in nested_files:
            self.expand_nested(path)
        print(f"Finished extraction of {source}")
        return self.stats.failures == failures_before

    def extract_gzip(self, source: Path) -> Optional[Path]:
        """Stream gzip data without replacing existing output with a partial file."""
        destination = source.with_suffix("")
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=source.parent, prefix=".extractor-", delete=False
            ) as output:
                temporary = Path(output.name)
                with gzip.open(source, "rb") as compressed:
                    shutil.copyfileobj(compressed, output)
            size = temporary.stat().st_size
            temporary.replace(destination)
            temporary = None
            self.stats.files += 1
            self.stats.bytes_written += size
            source.unlink()
            print(f"Extracted: {source}")
            return destination
        except ARCHIVE_ERRORS as error:
            self.record_failure(source, error)
            return None
        finally:
            if temporary is not None:
                try:
                    temporary.unlink()
                except OSError as error:
                    self.record_failure(temporary, error)

    def expand_nested(self, path: Path) -> None:
        """Unpack nested archives, isolating the independently collected BC1 parts."""
        name = path.name.lower()
        if name.endswith((".tar", ".tar.gz", ".tgz")):
            destination = path.parent
            # BC1 components contain overlapping paths such as var/sysmgr.
            # Match their TechSupport names, not ordinary FTD command archives.
            if re.match(r"^(fprm|cimc|mezz|iocard).*techsupport", name):
                destination /= bundle_name(path)
            if self.extract_archive(path, destination):
                try:
                    path.unlink()
                except OSError as error:
                    self.record_failure(path, error)
        elif name.endswith(".gz"):
            destination = self.extract_gzip(path)
            if destination is not None:
                self.expand_nested(destination)

    def copy_item(self, source: Path, target: Path) -> None:
        """Copy an optional diagnostic item, allowing existing destination folders."""
        if not source.exists():
            print(f"Important file or directory not found: {source}")
            return
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target, dirs_exist_ok=True)
            else:
                shutil.copy2(source, target)
            print(f"Copied: {source} to {target}")
        except OSError as error:
            self.record_failure(source, error)

    def copy_important_files(self, extracted: Path, destination: Path) -> None:
        """Recognize FTD/FMC and FXOS by contents rather than assuming one root."""
        try:
            # A bare FPRM archive has files and several folders at its root.
            # BC1 puts the corresponding reports below component directories.
            # Test the FTD/FMC root first: it may itself contain FXOS evidence.
            roots = [extracted, *(path for path in extracted.iterdir() if path.is_dir())]
            results = [
                path for path in roots
                if (path / "dir-archives").is_dir() or (path / "command-outputs").is_dir()
            ]
            if len(results) == 1:
                print("Detected bundle layout: FTD/FMC")
                destination.mkdir(parents=True, exist_ok=True)
                for relative in IMPORTANT_FILES:
                    self.copy_item(results[0] / relative, destination / relative.name)
                return
            if len(results) > 1:
                raise ValueError("Multiple FTD/FMC results directories found")

            paths = sorted(extracted.rglob("*"))
            if not any(path.name in FXOS_MARKERS and path.is_file() for path in paths):
                raise ValueError("Unrecognized bundle layout: no FTD/FMC or FXOS diagnostic markers")
            print("Detected bundle layout: FXOS (FPRM/BC1)")
            destination.mkdir(parents=True, exist_ok=True)
            selected_directories = []
            for path in paths:
                # Once a whole log directory is selected, do not copy each child again.
                if any(parent in path.parents for parent in selected_directories):
                    continue
                is_log_directory = path.is_dir() and (
                    path.name == "sam_logs"
                    or path.parts[-4:] == ("opt", "cisco", "platform", "logs")
                )
                if is_log_directory or (path.is_file() and path.name in FXOS_REPORTS):
                    self.copy_item(path, destination / path.relative_to(extracted))
                    if is_log_directory:
                        selected_directories.append(path)
        except (OSError, ValueError) as error:
            self.record_failure(extracted, error)

    def print_report(self, elapsed: float) -> None:
        """Report extraction work; totals include writes of intermediate archives."""
        print("\nExtraction Report:")
        print(f"Total size of extracted data: {self.stats.bytes_written / (1024 ** 2):.2f} MBytes")
        print(f"Extracted files: {self.stats.files}")
        print(f"Failed extractions/copies: {self.stats.failures}")
        print(f"Total extraction time: {elapsed:.2f} seconds")


def build_parser() -> argparse.ArgumentParser:
    """Supply usage examples and argparse's automatic -h/--help options."""
    parser = argparse.ArgumentParser(
        description="Extract Cisco NGFW FTD/FMC and FXOS FPRM/BC1 bundles and collect diagnostics.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=r"""Examples:
  python cisco_fw_bundle_extractor.py -f "C:\bundles\device-troubleshoot.tar.gz"
  python cisco_fw_bundle_extractor.py -f "C:\bundles\firepower_FPRM.tar.gz"
  python cisco_fw_bundle_extractor.py -f "C:\bundles\chassis_BC1_all.tar"
  python cisco_fw_bundle_extractor.py

Without -f/--file, prompts for the bundle path. Requires Python 3.12+.
Outputs are created in the current working directory:
  <bundle-name>_extracted        Recursively extracted contents
  <bundle-name>_important files  Selected diagnostics for the detected layout
  failed_extractions.txt        Appended only when an operation fails

FTD/FMC important files use the original flattened layout.
FXOS reports and platform/SAM logs preserve relative paths.
BC1 component archives use separate folders to avoid overwriting shared paths.
Use a fresh output directory when switching from an older extractor version.
Nested formats: .tar, .tar.gz, .tgz, .gz. Original bundles are never deleted.
Failed nested archives are retained.
Exit status: 0 on success, 1 on extraction/copy failure, 2 on invalid usage.
""",
    )
    parser.add_argument("-f", "--file", type=Path, help="Path to an FTD, FMC, or FXOS tar bundle")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Validate input, unpack all supported archives, then collect diagnostics."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.file is None:
        try:
            filename = input("Filename: ").strip().strip('"')
        except EOFError:
            parser.error("No filename supplied; use -f followed by the bundle path.")
        if not filename:
            parser.error("The bundle path cannot be empty.")
        args.file = Path(filename)
    source = args.file
    if not source.is_file():
        parser.error(f"Bundle file does not exist: {source}")

    output = Path.cwd()
    base = bundle_name(source)
    extracted = output / f"{base}_extracted"
    extractor = BundleExtractor(output / "failed_extractions.txt")
    started = time.perf_counter()
    try:
        extractor.extract_archive(source, extracted)
        if extracted.is_dir() and any(extracted.iterdir()):
            print("\nCopying the important files...")
            extractor.copy_important_files(extracted, output / f"{base}_important files")
    except OSError as error:
        # A failure to write the log must also be visible to the caller.
        print(f"Unable to complete extraction or write the failure log: {error}", file=sys.stderr)
        return 1
    extractor.print_report(time.perf_counter() - started)
    return 1 if extractor.stats.failures else 0


if __name__ == "__main__":
    sys.exit(main())
