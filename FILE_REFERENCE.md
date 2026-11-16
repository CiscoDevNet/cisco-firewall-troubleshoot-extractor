# FTD/FMC Selected File Reference

This reference describes selected files and directories that the extractor may
copy to the `important files` folder. Availability varies by platform, software
version, configuration, and the contents of the troubleshoot bundle. Missing
optional files are not treated as extraction failures. This list describes
FTD/FMC selections; FXOS FPRM and BC1 selections are handled separately.

Long entries continue on the following line within the same row.

```text
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| File or Folder                                       | Description                                          | Platform                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| Lina_troubleshoot                                    | Contains the FTD LINA show tech.                     | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| action_queue.log                                     | Logs related to policy deployment failures and FMC   | FTD, FMC                   |
|                                                      | tasks.                                               |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| asa-appagent.log                                     | LINA app agent logs.                                 | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| asa-ssp_ntp.log                                      | LINA NTP logs.                                       | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ASAconsole.log                                       | Logs related to FTD LINA.                            | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| CGroups.log                                          | Memory information useful for investigating          | FTD, FMC                   |
|                                                      | out-of-memory events.                                |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| date.output                                          | System date and time information.                    | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| fover_trace.log                                      | High-availability information when failover is       | FTD                        |
|                                                      | configured.                                          |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| cluster_trace.log                                    | Cluster information when clustering is configured.   | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| df -a.output                                         | All file systems, including those with zero blocks;  | FTD, FMC                   |
|                                                      | useful for disk investigations.                      |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| df -k.output                                         | Disk usage for mounted file systems in 1024-byte     | FTD, FMC                   |
|                                                      | blocks.                                              |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| for CORE in `ls var-common _ grep core`; do file     | Core file information useful for investigating       | FTD, FMC                   |
| var-common-${CORE}; done.output                      | process tracebacks.                                  |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| for CORE in `ls opt-cisco-csp-cores _ grep core`; do | Core file information useful for investigating       | FTD                        |
| file -opt-cisco-csp-cores-${CORE}; done.output       | process tracebacks.                                  |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| for CORE in `ls var-data-cores _ grep core`; do file | Core file information useful for investigating       | FTD                        |
| -var-data-cores-${CORE}; done.output                 | process tracebacks.                                  |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| hwclock -r.output                                    | Hardware clock information.                          | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ifconfig -a.output                                   | Network interface information, including management  | FTD, FMC                   |
|                                                      | IP addresses.                                        |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ims.conf                                             | Hardware and software information.                   | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| iotop.log                                            | I/O usage information; useful for performance        | FTD, FMC                   |
|                                                      | investigations.                                      |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ls -RAlsht --ignore=nfs --ignore=mnt --ignore=shm    | File listing useful for investigating disk usage.    | FTD, FMC                   |
| --ignore=media --ignore=home .output                 |                                                      |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| lsof -n.output                                       | Files opened by running processes; useful for disk   | FTD, FMC                   |
|                                                      | investigations.                                      |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| messages                                             | System logs.                                         | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ngfwManager.log                                      | Deployment and HA/cluster information.               | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ntp.log                                              | NTP information useful for investigating clock       | FTD                        |
|                                                      | drift.                                               |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| patch_history_detailed                               | Upgrade history with dates.                          | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| policy_deployment.log                                | Policy deployment information.                       | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| process_stderr.log                                   | Process standard error output.                       | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| process_stdout.log                                   | Process standard output.                             | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| ssp-shutdown.log                                     | Information useful for investigating unexpected      | FTD                        |
|                                                      | reboots.                                             |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| top.log                                              | Memory and CPU information.                          | FTD, FMC                   |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| usmsharedsvcs.log                                    | Information useful for investigating policy          | FMC                        |
|                                                      | deployment failures.                                 |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| vmssharedsvcs.log                                    | Information useful for investigating policy          | FMC                        |
|                                                      | deployment failures.                                 |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| portmgr.out                                          | Information useful for interface issues and          | FTD 2xx, 1xxx, 21xx, 31xx, |
|                                                      | unexpected reboots.                                  | 42xx, 61xx                 |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| prune_cores.log                                      | Information about existing and deleted FXOS cores.   | FTD 2xx, 1xxx, 21xx, 31xx, |
|                                                      |                                                      | 42xx, 61xx                 |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| svc_sam_appAG.log                                    | FXOS app agent logs.                                 | FTD                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| svc_sam_dme.log                                      | FXOS DME logs for chassis issues.                    | FTD 2xx, 1xxx, 21xx, 31xx, |
|                                                      |                                                      | 42xx, 61xx                 |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| svc_sam_portAG.log                                   | FXOS port and interface events.                      | FTD 2xx, 1xxx, 21xx, 31xx, |
|                                                      |                                                      | 42xx, 61xx                 |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| topout.log                                           | FXOS top output.                                     | FTD 2xx, 1xxx, 21xx, 31xx, |
|                                                      |                                                      | 42xx, 61xx                 |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| update_state.json                                    | Information about the last update and device         | FTD, FMC                   |
|                                                      | hostname; source: /etc/sf/update_state.json.         |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| device_info.json                                     | Device details such as model, serial number, Snort   | FTD, FMC                   |
|                                                      | version, memory, OS version, hostname, and VDB       |                            |
|                                                      | version. Available in newer releases, such as 7.6.x; |                            |
|                                                      | source: /etc/sf/device_info.json.                    |                            |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
| backup.log                                           | Backup-related logs; source: /var/log/backup.log.    | FMC                        |
+------------------------------------------------------+------------------------------------------------------+----------------------------+
```
