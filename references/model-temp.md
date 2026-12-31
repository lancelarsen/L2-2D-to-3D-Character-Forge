# Temporary Files for 3D Modeling

## Choose the Folder

Set the local Forge preference once per machine. Save `{"root":"D:/Dev/AI/_Temp"}` with the user's chosen absolute path in `$CODEX_HOME/l2-2d-to-3d-character-forge/temp.json`. If `CODEX_HOME` is unset, use `~/.codex`. The directory must exist. A missing or redirected directory stops the job. Machines without a preference keep their operating system's temp location.

## Start a Job

From the Forge checkout, start one folder per task. Save its path and use it again in every shell for that task, including backup retries. Keep different tasks in different folders.

```powershell
$tool = (Resolve-Path ./scripts/model_temp.py).Path
$job = python -B $tool start
if ($LASTEXITCODE) { throw "Could not create a modeling folder" }
$env:L2_MODEL_WORK = $env:TEMP = $env:TMP = $env:TMPDIR = $job
```

Use a dedicated shell for the job. For a single subprocess, use `python -B $tool run $job <program> <arguments>` instead. Both approaches keep the user's Windows settings intact.

Launch modeling, rendering, browser tests, Sites packaging and backup tools in this environment. Point explicit scratch paths, temporary downloads, caches and test restores into the job as well. Keep final assets, source material and review evidence outside it. Keep atomic replacements beside their destination when a tool requires the same volume.

For a viewer release, run [Prepare Checkout](publishing.md#share-git-storage-for-temporary-viewer-checkouts) in the job environment. Set the Sites archive path to a sibling of the printed checkout inside the job. Keep the permanent viewer and its shared Git storage in place.

## Record the Disposable Files

Stop writers first. Review the exact paths and the commit of each finished worktree. The example assumes a viewer release and a private source backup. Omit unused options. Repeat `--file` for each disposable file and `--viewer` for each clean, detached Forge viewer worktree. Never list an original, deliverable, active file or shared folder.

```powershell
$archive = Join-Path $job "release.tar"
$list = Join-Path $job "inputs.txt"
$items = @($job, "--file", $archive, "--file", $list, "--viewer", $site)
$stamp = python -B $tool record @items
if ($LASTEXITCODE) { throw "Review the job before backup" }
```

Keep the returned fingerprint and exact arguments with the task. For a delayed backup, pass them to the retry worker before it starts. Keep the worker's changing log out of the recorded set. Never recompute a fingerprint to make a failed check pass.

## Clean Up After Verification

First [verify all required backups](../SKILL.md#clean-up-after-backup). Confirm remote commits, the deployed viewer revision when applicable, and any required restore checks. Make sure there are no remaining users of this job. A successful viewer push alone cannot confirm character source coverage.

For a private source backup, use the trusted sync script and the same reviewed input list. After the sync succeeds, run the following in the success path of the task or its retry worker.

```powershell
python -B $tool cleanup @items --verified $stamp --sync $sync --source-list $list
if ($LASTEXITCODE) { throw "Check the remaining files and backup status" }
```

This runs `--verify` and requires `--plan` to report zero changes. For jobs with no private source files, omit both source options. In all cases, passing `--verified` attests that the caller has checked the other required backups. The fingerprint checks local contents and revisions.

The command checks the paths again, removes finished viewer worktrees with Git, deletes only matching files and removes empty folders. It prints free space before and after. Check any leftovers and report why they remain. If the backup fails, stays queued or times out, preserve the job for recovery. Never run a scheduled purge of the shared root.
