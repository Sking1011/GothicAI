# Ryzen storage, cleanup and NAS transfers

Receiving results, accounting for downtime, cleaning rules and verified data transfer to the storage. Summary - in the section ["How it works now"](ryzen.md#how-it-works-now).

After successfully receiving e2e and bench logs, the script deletes the deleted `runs/<RUN>` and `inputs/<RUN>`, including the failed runs. If the logs cannot be collected, both directories are saved and a warning is printed. After pytest, it is removed `inputs/<RUN>`. Before filling under the worktree lock, one line displays free space on Ryzen and the size of individual folders `~/gothic-ai/e2e/*`. After infused PR release the state of worktree through `scripts/ryzen.sh clean`.

Each `e2e`, `bench` and `pytest` call under the lock of its worktree updates `~/gothic-ai/e2e/<имя worktree>/.last-used` and shows the free space. Removal of other people’s sessions and `uv cache prune` from preparation removed: now a unified policy [cleaner](#disk-cleaner).  `scripts/ryzen.sh du` review shows the size, simple, reassemblable part, and planned action for each folder without changes on the disk.

### Disk cleaner

The new version of custom `gothic-janitor.timer` runs [`scripts/ryzen_janitor.py`](../scripts/ryzen_janitor.py) hourly (`Persistent=true`, Linger already on). The service is operated outside `gq` with `Nice=19`, `IOSchedulingClass=idle`; the second copy immediately goes out on its own lock. The root of `~/gothic-ai` problems can be a reference to `/data/gothic-ai`; the janitor doesn't walk inside. The free bytes of the file system of tasks are separately checked and `/`.

- After **2 idleness** tasks, the reassembled directories are deleted and the rest of the data is transferred with reconciliation SHA-256.  `e2e/<сессия>/` and `codex-check/<задача>/` are considered to be simple in session. The most recent change in the folder and its contents is taken into account, including `.last-used`; the old label does not hide the latest data.
- Reassembled is determined by a clear list of names in the code: `build*`, assemblies of utilities like `storygraph-build`, `.venv`/`venv`, `uv` caches, hot training caches and service caches Python. Bypass recursive: this includes `e2e/<сессия>/build`, `e2e/<сессия>/storygraph-build` and `codex-check/<задача>/build`. It is deleted before transfer and not copied to NAS. Total `engine-cache` is also reassembled.
- **Emergency mode:** if the file system tasks or `/` is less than **60 GiB**, the cleaner immediately takes candidates with **12 hourly** downtime, from the oldest ones. After each action, the place is checked again; the pass ends when **100 GiB** is running out on a missing file system or when candidates are exhausted. Folders on another disk do not count towards releasing the desired file system.
- **Protection:** `.keep` in the task/session, including in the attached folder, saves it entirely.  `.keep` search does not go down to the directories `.venv`, `venv`, `site-packages`, `dist-packages` and `node_modules`: The markers inside them do not protect the task/session. `.keep` parents also protect their parents. Do not touch `body*`, `nav-probe`, `bin`, `lib`, `game`, `game-settings`, `play`, `gq`, `queue`, other hidden root directories and /glob names from the `~/gothic-ai/.janitor-keep`. Inside `body*` and `nav-probe`, nothing is removed or portable, including emergency mode. Any folder with cwd, an open or executable live process file (`/proc/*/cwd`, `/proc/*/fd`, `/proc/*/exe`), or a link from a pending, start-up, or running `gq` application is omitted, including e2e. Cleaner takes neighboring e2e-lock with non-blocking flock and saves lock file.
-  `nas_archive.move` copies the remainder of a task or session to a new path under `/mnt/shared/gothic-ai/archive/` and deletes locally only after reconciliation. Existing appointment is not overwritten; allowed to repeat your own unfinished attempt with the marker, including after the date change. Simple and occupancy are checked before removal and during transfer. The intrinsic changes in mtime are stored in `~/gothic-ai/.janitor/attempts.json` and ignored only when the exact match is correct; new activity protects the task.
- Total `~/.cache/uv` is removed after the same downtime unless the `.keep` is occupied and protected at the root of the cache or its parents;  `.keep` attachments in uv cache do not protect. No previous weekly `uv cache clean` cleanups are available.
-  **`~/.cache/gothic-ai/base`** retains `current` and its pointer prints, `.use` prints and two of the most recent prints. `.use` —  flock file: the game holds shared lock, so having an unoccupied file does not mean using the game. Removal takes a shared cache lock and exclusive `.use`. The remaining prints are deleted after **2 days** downtime if a copy is available in the `/mnt/shared/gothic-ai/base`; the emergency period does not reduce this.

Without CIFS-mount NAS transfers are skipped, removal of reassembled continues. If the folder error continues, the final code is non-zero. Disappeared child records are skipped in counting; the disappearance of the folder itself or the task resumed during copying is considered a skip. Every action writes a path, bytes, and rule. The final row in the unit and `~/gothic-ai/.janitor/last.json` logs contain the deletion and transfer volumes, the number of folders and the reasons for the omissions. `run` displays the last summary and in case of service error, saving the non-zero code.

```sh
scripts/ryzen.sh du
scripts/ryzen-janitor.sh run --dry-run
scripts/ryzen-janitor.sh status
# Only after the user approves the plan:
scripts/ryzen-janitor.sh install
scripts/ryzen-janitor.sh run
scripts/ryzen-janitor.sh uninstall
```

`du` displays the "table folder - size - simple - reassembled - action". `run --dry-run` prints actions, rules and bytes without deletion and transfer. Both commands transfer the current worktree code to the temporary Ryzen folder, perform only a review, and delete their temporary copy; the installed service is not launched or updated. New versions of janitor and `gq` await user permission to "set".

`install` atomically replaces `ryzen_janitor.py` and a separate copy of `nas_archive.py` under the name `ryzen_janitor_archive.py` in `~/gothic-ai/lib/`, sets custom `.service`/`.timer` and includes a timer without `sudo`. `uninstall` stops the service and timer and only deletes their files; total `lib/nas_archive.py` does not change. `run` uses an installed service. The checks on the affected rules are in `scripts/tests/test_ryzen_janitor.py`Checks for two queue discs - in `scripts/tests/test_gq.py`, wrappers in `scripts/tests/test_ryzen.py`.

If rights are mistaken, the cleaner and the archiver delete their directories without the right to record, returning the owner the right to write (and perform for directories) on the parent and the deleted path; symbolic links are not denoted and their rights are not changed, other people's records are not touched.

There is no separate recovery when forced to stop inside `rmtree`: a partial cleanup can update mtime and delay the 2 transfer of the day; after closing the verified archive, the repeat in the same path is clearly rejected until the date change.

### Transfer of results to NAS

The completed phase is transferred from `~/gothic-ai/<путь>` to `/mnt/shared/gothic-ai/<тот же путь>`. This makes [`scripts/nas_archive.py`](../scripts/nas_archive.py) available as CLI and the `move(src, keep_local=False, dry_run=False)` library function returning the number of bytes:

```sh
# On Ryzen, from a project checkout:
python3 scripts/nas_archive.py move "$HOME/gothic-ai/my-task/results" --dry-run
python3 scripts/nas_archive.py move "$HOME/gothic-ai/my-task/results" --keep-local
python3 scripts/nas_archive.py move "$HOME/gothic-ai/my-task/results"
# From Mac through the queue; DIR is an absolute path on Ryzen:
scripts/gq submit --class batch --threads 4 --mem 4G --max 30m --name phase \
  --archive /home/USER/gothic-ai/my-task/results -- python3 /absolute/path/to/phase.py
```

The roots of Ryzen are given by `GOTHIC_LOCAL_ROOT` and `GOTHIC_NAS_ROOT`; SSH-the slate does not transmit these variables to Mac. Source outside the local root or the root itself is deflected. For `gq run` and `gq submit` `--archive DIR` is repeated for multiple folders and checked when submitted; the folder can be created by the team itself. `gq_job` transfers these arguments to `submit`. After completing a command with any `ExecStopPost` code of its application, it transfers each folder, writes the outcome and bytes to the application log and `gq logs`. Error gives warning and saves command code. During the transfer, the completion handler extends the wait systemd; the team limit and its 60-second stoppage time are maintained. Cancelled application does not carry anything. If completion is restored `reconcile`Transfer is not required: in the journal and `gq logs` recorded `skipped after recovery; local data kept (0 bytes)`event `archive` receiver `outcome="skipped"`. Local folder remains for future janitor. Without the option, the queue behavior is the same. Future `scripts/gq install` installation delivers transfer library; this PR does not update the queue.

Before copying, the module addresses NAS to raise autofs, then checks the `cifs` record for the root or ancestor in `/proc/mounts`: one existing directory is not enough. For sealed checks only, `GOTHIC_NAS_MOUNTS` specifies a different mountain file. Copy – rsync `--no-links` without `pytest-*` files and directories at any depth. Link paths and their goals are stored in root `.symlinks.tsv` and displayed; the original file with this name is rejected so as not to erase the data. The execution bit is not saved on CIFS.

After the copy, each ordinary file is checked by SHA-256. The source is removed only after a complete match; if the mountain error, lack of space, copy failure or reconciliation it is saved, the team returns the non-zero code with one line of cause. Rsync works without `--checksum`: for reliable repetition with the same size and mtime `--ignore-times` overwrites files without first reading NAS. Repeated `move` completes the transfer to the same folder without duplication; result is reconfirmed SHA-256. `--keep-local` copy and verify without deletion, `--dry-run` outputs paths and bytes without copying. For the cleaner, `move` takes `destination_relative` and `attempt_id` (CLI: `--destination-relative archive/<задача>-<YYYYMMDD> --attempt-id <id>`): the path is given relative to the root NAS, the absolute path and `..` are deflected. The new appointment is created exclusively; existing is accepted only with the marker of the unfinished attempt, the same source and id. After reconciliation, the marker is removed before local removal so that the interrupted cleanup does not allow re-recording to the verified archive. Appointment without a suitable marker is rejected; this attempt is reset, allowing you to select a new path with the current date on the next launch. Before re-copying from the destination with the marker of this attempt, records that are absent in the source image are deleted; the attempt marker is saved, and the root `.symlinks.tsv` is saved until overwritten only if there are links in the source; unlinked old table is removed. In this mode, all remaining files are copied and verified;  `pytest-*` exception applies only to the previous mode without a new appointment. Excluded `pytest-*` deleted with the original folder after the successful transfer of the remaining data. While the phase is writing the results, it cannot be archived; builds, `.venv` and `uv` cache remain local.

Checks isolated by time roots and fake Mount file: `scripts/tests/test_nas_archive.py`, `test_gq.py`, `test_gq_job.py`. The live Smook uses a separate random folder and a temporary copy of the module on Ryzen, after checking deletes its data from the data NAS.
