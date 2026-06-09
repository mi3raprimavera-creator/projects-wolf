This file is a merged representation of the entire codebase, combined into a single document by Repomix.
The content has been processed where content has been compressed (code blocks are separated by ⋮---- delimiter).

# File Summary

## Purpose
This file contains a packed representation of the entire repository's contents.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

## File Format
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  a. A header with the file path (## File: path/to/file)
  b. The full contents of the file in a code block

## Usage Guidelines
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.

## Notes
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Content has been compressed - code blocks are separated by ⋮---- delimiter
- Files are sorted by Git change count (files with more changes are at the bottom)

# Directory Structure
```
.specify/
  extensions/
    agent-context/
      commands/
        speckit.agent-context.update.md
      scripts/
        bash/
          update-agent-context.sh
        powershell/
          update-agent-context.ps1
      agent-context-config.yml
      extension.yml
      README.md
    git/
      commands/
        speckit.git.commit.md
        speckit.git.feature.md
        speckit.git.initialize.md
        speckit.git.remote.md
        speckit.git.validate.md
      scripts/
        bash/
          auto-commit.sh
          create-new-feature.sh
          git-common.sh
          initialize-repo.sh
        powershell/
          auto-commit.ps1
          create-new-feature.ps1
          git-common.ps1
          initialize-repo.ps1
      config-template.yml
      extension.yml
      git-config.yml
      README.md
    .registry
  integrations/
    claude.manifest.json
    speckit.manifest.json
  memory/
    constitution.md
  scripts/
    bash/
      check-prerequisites.sh
      common.sh
      create-new-feature.sh
      setup-plan.sh
      setup-tasks.sh
  templates/
    checklist-template.md
    constitution-template.md
    plan-template.md
    spec-template.md
    tasks-template.md
  workflows/
    speckit/
      workflow.yml
    workflow-registry.json
  extensions.yml
  init-options.json
  integration.json
dashboard/
  engine/
    content_agent.py
    db_manager.py
    goals_model.py
    hermes_chat.py
    match_data_agent.py
    nlp_parser.py
    odds_analyzer.py
    professional_analyst.py
    scheduler.py
    scores_fetcher.py
    surebet.py
    team_info.py
  templates/
    dashboard.html
    index.html
    partido.html
  .repomixignore
  main.py
  repomix-output.xml
  requirements.txt
  run.sh
  start.sh
  text_SofaScore_Betfair_sports_betting_dashboard_UI_design_patterns_compact_match_cards_20260609_021201.json
.aiderignore
.gitignore
CLAUDE.md
hermes-pipeline.sh
README.md
```

# Files

## File: .specify/extensions/agent-context/commands/speckit.agent-context.update.md
````markdown
---
description: "Refresh the managed Spec Kit section in the coding agent context file"
---

# Update Coding Agent Context

Refresh the managed Spec Kit section inside the active coding agent's context/instruction file (e.g. `CLAUDE.md`, `.github/copilot-instructions.md`, `AGENTS.md`).

## Behavior

The script reads the agent-context extension config at
`.specify/extensions/agent-context/agent-context-config.yml` to discover:

- `context_file` — the path of the coding agent context file to manage.
- `context_markers.start` / `.end` — the delimiters surrounding the managed section. Defaults to `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` when the field is missing.

It then creates, replaces, or appends the managed block so that the section points at the most recent plan path when one can be discovered (`specs/<feature>/plan.md`).

If `context_file` is empty or the file cannot be located, the command reports nothing to do and exits successfully.

## Execution

- **Bash**: `.specify/extensions/agent-context/scripts/bash/update-agent-context.sh [plan_path]`
- **PowerShell**: `.specify/extensions/agent-context/scripts/powershell/update-agent-context.ps1 [plan_path]`

When `plan_path` is omitted, the script auto-detects the most recently modified `specs/*/plan.md`.
````

## File: .specify/extensions/agent-context/scripts/bash/update-agent-context.sh
````bash
#!/usr/bin/env bash
# update-agent-context.sh
#
# Refresh the managed Spec Kit section in the coding agent's context file
# (e.g. CLAUDE.md, .github/copilot-instructions.md, AGENTS.md).
#
# Reads `context_file` and `context_markers.{start,end}` from the
# agent-context extension config:
#   .specify/extensions/agent-context/agent-context-config.yml
#
# Usage: update-agent-context.sh [plan_path]
#
# When `plan_path` is omitted, the script picks the most recently modified
# `specs/*/plan.md` if any exist, otherwise emits the section without a
# concrete plan path.

set -euo pipefail

PROJECT_ROOT="$(pwd)"
EXT_CONFIG="$PROJECT_ROOT/.specify/extensions/agent-context/agent-context-config.yml"
DEFAULT_START="<!-- SPECKIT START -->"
DEFAULT_END="<!-- SPECKIT END -->"

if [[ ! -f "$EXT_CONFIG" ]]; then
  echo "agent-context: $EXT_CONFIG not found; nothing to do." >&2
  exit 0
fi

# Locate a suitable Python interpreter (python3, then python).
_python=""
if command -v python3 >/dev/null 2>&1; then
  _python="python3"
elif command -v python >/dev/null 2>&1 && python --version 2>&1 | grep -q "^Python 3"; then
  _python="python"
fi

if [[ -z "$_python" ]]; then
  echo "agent-context: Python 3 not found on PATH; skipping update." >&2
  exit 0
fi

# Parse extension config once; emit three newline-separated fields:
# context_file, context_markers.start, context_markers.end
if ! _raw_opts="$("$_python" - "$EXT_CONFIG" <<'PY'
import sys
try:
    import yaml
except ImportError:
    print(
        "agent-context: PyYAML is required to parse extension config but is not available "
        "in the current Python environment.\n"
        "  To resolve: pip install pyyaml (or install it into the environment used by python3).\n"
        "  Context file will not be updated until PyYAML is importable.",
        file=sys.stderr,
    )
    sys.exit(2)
try:
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
except Exception as exc:
    print(
        f"agent-context: unable to parse {sys.argv[1]} ({exc}); cannot update context.",
        file=sys.stderr,
    )
    sys.exit(2)
if not isinstance(data, dict):
    data = {}
def get_str(obj, *keys):
    node = obj
    for k in keys:
        if isinstance(node, dict) and k in node:
            node = node[k]
        else:
            return ""
    return node if isinstance(node, str) else ""
print(get_str(data, "context_file"))
print(get_str(data, "context_markers", "start"))
print(get_str(data, "context_markers", "end"))
PY
)"; then
  echo "agent-context: skipping update (see above for details)." >&2
  exit 0
fi

_opts_lines=()
while IFS= read -r _line || [[ -n "$_line" ]]; do
  _opts_lines+=("$_line")
done < <(printf '%s\n' "$_raw_opts")
if (( ${#_opts_lines[@]} < 3 )); then
  echo "agent-context: malformed config parser output; expected 3 lines (context_file, marker_start, marker_end), got ${#_opts_lines[@]}; skipping update." >&2
  exit 0
fi
CONTEXT_FILE="${_opts_lines[0]}"
MARKER_START="${_opts_lines[1]}"
MARKER_END="${_opts_lines[2]}"

if [[ -z "$CONTEXT_FILE" ]]; then
  echo "agent-context: context_file not set in extension config; nothing to do." >&2
  exit 0
fi

# Reject absolute paths, backslash separators, and '..' path segments in context_file
if [[ "$CONTEXT_FILE" == /* ]] || [[ "$CONTEXT_FILE" =~ ^[A-Za-z]: ]]; then
  echo "agent-context: context_file must be a project-relative path; got '$CONTEXT_FILE'." >&2
  exit 1
fi
if [[ "$CONTEXT_FILE" == *\\* ]]; then
  echo "agent-context: context_file must not contain backslash separators; got '$CONTEXT_FILE'." >&2
  exit 1
fi
IFS='/' read -ra _cf_parts <<< "$CONTEXT_FILE"
for _seg in "${_cf_parts[@]}"; do
  if [[ "$_seg" == ".." ]]; then
    echo "agent-context: context_file must not contain '..' path segments; got '$CONTEXT_FILE'." >&2
    exit 1
  fi
done
unset _cf_parts _seg

[[ -z "$MARKER_START" ]] && MARKER_START="$DEFAULT_START"
[[ -z "$MARKER_END"   ]] && MARKER_END="$DEFAULT_END"

PLAN_PATH="${1:-}"
if [[ -z "$PLAN_PATH" ]]; then
  # Pick the most recently modified plan.md one level deep (specs/<feature>/plan.md).
  # Use find + sort by modification time to avoid ls/head fragility with
  # spaces in paths or SIGPIPE from pipefail.
  _plan_abs="$("$_python" - "$PROJECT_ROOT" <<'PY'
import sys, os
from pathlib import Path
specs = Path(sys.argv[1]) / "specs"
plans = sorted(
    specs.glob("*/plan.md"),
    key=lambda p: p.stat().st_mtime,
    reverse=True,
)
print(plans[0] if plans else "")
PY
)"
  if [[ -n "$_plan_abs" ]]; then
    PLAN_PATH="${_plan_abs#"$PROJECT_ROOT/"}"
  fi
fi

CTX_PATH="$PROJECT_ROOT/$CONTEXT_FILE"
mkdir -p "$(dirname "$CTX_PATH")"

# Build the managed section
TMP_SECTION="$(mktemp)"
trap 'rm -f "$TMP_SECTION"' EXIT
{
  echo "$MARKER_START"
  echo "For additional context about technologies to be used, project structure,"
  echo "shell commands, and other important information, read the current plan"
  if [[ -n "$PLAN_PATH" ]]; then
    echo "at $PLAN_PATH"
  fi
  echo "$MARKER_END"
} > "$TMP_SECTION"

"$_python" - "$CTX_PATH" "$MARKER_START" "$MARKER_END" "$TMP_SECTION" <<'PY'
import sys, os
ctx_path, start, end, section_path = sys.argv[1:5]
with open(section_path, "r", encoding="utf-8") as fh:
    section = fh.read().rstrip("\n") + "\n"

if os.path.exists(ctx_path):
    with open(ctx_path, "r", encoding="utf-8-sig") as fh:
        content = fh.read()
    s = content.find(start)
    e = content.find(end, s if s != -1 else 0)
    if s != -1 and e != -1 and e > s:
        end_of_marker = e + len(end)
        if end_of_marker < len(content) and content[end_of_marker] == "\r":
            end_of_marker += 1
        if end_of_marker < len(content) and content[end_of_marker] == "\n":
            end_of_marker += 1
        new_content = content[:s] + section + content[end_of_marker:]
    elif s != -1:
        new_content = content[:s] + section
    elif e != -1:
        end_of_marker = e + len(end)
        if end_of_marker < len(content) and content[end_of_marker] == "\r":
            end_of_marker += 1
        if end_of_marker < len(content) and content[end_of_marker] == "\n":
            end_of_marker += 1
        new_content = section + content[end_of_marker:]
    else:
        if content and not content.endswith("\n"):
            content += "\n"
        new_content = (content + "\n" + section) if content else section
else:
    new_content = section

new_content = new_content.replace("\r\n", "\n").replace("\r", "\n")
with open(ctx_path, "wb") as fh:
    fh.write(new_content.encode("utf-8"))
PY

echo "agent-context: updated $CONTEXT_FILE"
````

## File: .specify/extensions/agent-context/scripts/powershell/update-agent-context.ps1
````powershell
#!/usr/bin/env pwsh
# update-agent-context.ps1
#
# Refresh the managed Spec Kit section in the coding agent's context file
# (e.g. CLAUDE.md, .github/copilot-instructions.md, AGENTS.md).
#
# Reads `context_file` and `context_markers.{start,end}` from the
# agent-context extension config:
#   .specify/extensions/agent-context/agent-context-config.yml
#
# Usage: update-agent-context.ps1 [plan_path]

[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$PlanPath
)

function Get-ConfigValue {
    param(
        [AllowNull()][object]$Object,
        [Parameter(Mandatory = $true)][string]$Key
    )

    if ($null -eq $Object) {
        return $null
    }
    if ($Object -is [System.Collections.IDictionary]) {
        return $Object[$Key]
    }
    $prop = $Object.PSObject.Properties[$Key]
    if ($prop) {
        return $prop.Value
    }
    return $null
}

function Test-ConfigObject {
    param(
        [AllowNull()][object]$Object
    )

    if ($null -eq $Object) {
        return $false
    }
    if ($Object -is [System.Collections.IDictionary]) {
        return $true
    }
    if ($Object -is [System.Management.Automation.PSCustomObject]) {
        return $true
    }
    return $false
}

$ErrorActionPreference = 'Stop'
$DefaultStart = '<!-- SPECKIT START -->'
$DefaultEnd   = '<!-- SPECKIT END -->'
$ProjectRoot  = (Get-Location).Path
$ExtConfig    = Join-Path $ProjectRoot '.specify/extensions/agent-context/agent-context-config.yml'

if (-not (Test-Path -LiteralPath $ExtConfig)) {
    Write-Warning "agent-context: $ExtConfig not found; nothing to do."
    exit 0
}

$Options = $null
if (Get-Command ConvertFrom-Yaml -ErrorAction SilentlyContinue) {
    try {
        $Options = Get-Content -LiteralPath $ExtConfig -Raw | ConvertFrom-Yaml -ErrorAction Stop
    } catch {
        # fall through to Python fallback
    }
}

if ($null -eq $Options) {
    # ConvertFrom-Yaml unavailable or failed; fall back to Python+PyYAML.
    $pythonCmd = $null
    foreach ($candidate in @('python3', 'python')) {
        if (Get-Command $candidate -ErrorAction SilentlyContinue) {
            # Verify it is Python 3
            $verOut = & $candidate --version 2>&1
            if ($verOut -match 'Python 3') {
                $pythonCmd = $candidate
                break
            }
        }
    }

    if ($pythonCmd) {
        try {
            $jsonOut = & $pythonCmd -c @'
import json
import sys
try:
    import yaml
except ImportError:
    print(
        "agent-context: PyYAML is required to parse extension config; cannot update context.",
        file=sys.stderr,
    )
    sys.exit(2)

try:
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
except Exception as exc:
    print(
        f"agent-context: unable to parse {sys.argv[1]} ({exc}); cannot update context.",
        file=sys.stderr,
    )
    sys.exit(2)

if not isinstance(data, dict):
    data = {}

print(json.dumps(data))
'@ $ExtConfig
            if ($LASTEXITCODE -eq 0 -and $jsonOut) {
                $Options = $jsonOut | ConvertFrom-Json -ErrorAction Stop
            }
        } catch {
            $Options = $null
        }
    }

    if (-not $Options) {
        Write-Warning "agent-context: unable to parse $ExtConfig; skipping update."
        exit 0
    }
}

if (-not (Test-ConfigObject -Object $Options)) {
    Write-Warning "agent-context: $ExtConfig must contain a YAML mapping; skipping update."
    exit 0
}

$ContextFile = Get-ConfigValue -Object $Options -Key 'context_file'
if (-not $ContextFile) {
    Write-Warning 'agent-context: context_file not set in extension config; nothing to do.'
    exit 0
}

# Reject absolute paths and '..' path segments in context_file
if ([System.IO.Path]::IsPathRooted($ContextFile)) {
    Write-Warning "agent-context: context_file must be a project-relative path; got '$ContextFile'."
    exit 1
}
$cfSegments = $ContextFile -split '[/\\]'
if ($cfSegments -contains '..') {
    Write-Warning "agent-context: context_file must not contain '..' path segments; got '$ContextFile'."
    exit 1
}

$MarkerStart = $DefaultStart
$MarkerEnd   = $DefaultEnd
$cm = Get-ConfigValue -Object $Options -Key 'context_markers'
if ($cm) {
    $cmStart = Get-ConfigValue -Object $cm -Key 'start'
    if ($cmStart -is [string] -and $cmStart) {
        $MarkerStart = $cmStart
    }
    $cmEnd = Get-ConfigValue -Object $cm -Key 'end'
    if ($cmEnd -is [string] -and $cmEnd) {
        $MarkerEnd = $cmEnd
    }
}

if (-not $PlanPath) {
    # Discover plan.md exactly one level deep (specs/<feature>/plan.md),
    # matching the bash glob specs/*/plan.md. Wrap in try/catch so access errors under
    # $ErrorActionPreference = 'Stop' don't abort the script.
    try {
        $specsDir = Join-Path $ProjectRoot 'specs'
        $candidate = Get-ChildItem -Path $specsDir -Directory -ErrorAction SilentlyContinue |
            ForEach-Object { Get-Item -LiteralPath (Join-Path $_.FullName 'plan.md') -ErrorAction SilentlyContinue } |
            Where-Object { $_ } |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($candidate) {
            $PlanPath = [System.IO.Path]::GetRelativePath($ProjectRoot, $candidate.FullName).Replace('\','/')
        }
    } catch {
        # Non-fatal: continue without a plan path.
    }
}

$CtxPath = Join-Path $ProjectRoot $ContextFile
$CtxDir  = Split-Path -Parent $CtxPath
if ($CtxDir -and -not (Test-Path -LiteralPath $CtxDir)) {
    New-Item -ItemType Directory -Path $CtxDir -Force | Out-Null
}

$lines = @($MarkerStart,
           'For additional context about technologies to be used, project structure,',
           'shell commands, and other important information, read the current plan')
if ($PlanPath) {
    $lines += "at $PlanPath"
}
$lines += $MarkerEnd
$Section = ($lines -join "`n") + "`n"

if (Test-Path -LiteralPath $CtxPath) {
    $rawBytes = [System.IO.File]::ReadAllBytes($CtxPath)
    # Strip UTF-8 BOM if present
    if ($rawBytes.Length -ge 3 -and $rawBytes[0] -eq 0xEF -and $rawBytes[1] -eq 0xBB -and $rawBytes[2] -eq 0xBF) {
        $content = [System.Text.Encoding]::UTF8.GetString($rawBytes, 3, $rawBytes.Length - 3)
    } else {
        $content = [System.Text.Encoding]::UTF8.GetString($rawBytes)
    }

    $s = $content.IndexOf($MarkerStart)
    $e = if ($s -ge 0) { $content.IndexOf($MarkerEnd, $s) } else { $content.IndexOf($MarkerEnd) }

    if ($s -ge 0 -and $e -ge 0 -and $e -gt $s) {
        $endOfMarker = $e + $MarkerEnd.Length
        if ($endOfMarker -lt $content.Length -and $content[$endOfMarker] -eq "`r") { $endOfMarker++ }
        if ($endOfMarker -lt $content.Length -and $content[$endOfMarker] -eq "`n") { $endOfMarker++ }
        $newContent = $content.Substring(0, $s) + $Section + $content.Substring($endOfMarker)
    } elseif ($s -ge 0) {
        $newContent = $content.Substring(0, $s) + $Section
    } elseif ($e -ge 0) {
        $endOfMarker = $e + $MarkerEnd.Length
        if ($endOfMarker -lt $content.Length -and $content[$endOfMarker] -eq "`r") { $endOfMarker++ }
        if ($endOfMarker -lt $content.Length -and $content[$endOfMarker] -eq "`n") { $endOfMarker++ }
        $newContent = $Section + $content.Substring($endOfMarker)
    } else {
        if ($content -and -not $content.EndsWith("`n")) { $content += "`n" }
        if ($content) { $newContent = $content + "`n" + $Section } else { $newContent = $Section }
    }
} else {
    $newContent = $Section
}

$newContent = $newContent.Replace("`r`n", "`n").Replace("`r", "`n")
[System.IO.File]::WriteAllText($CtxPath, $newContent, (New-Object System.Text.UTF8Encoding($false)))

Write-Host "agent-context: updated $ContextFile"
````

## File: .specify/extensions/agent-context/agent-context-config.yml
````yaml
context_file: CLAUDE.md
context_markers:
  start: <!-- SPECKIT START -->
  end: <!-- SPECKIT END -->
````

## File: .specify/extensions/agent-context/extension.yml
````yaml
schema_version: "1.0"

extension:
  id: agent-context
  name: "Coding Agent Context"
  version: "1.0.0"
  description: "Manages coding agent context/instruction files (e.g., CLAUDE.md, copilot-instructions.md) with project-specific plan references and configurable markers"
  author: spec-kit-core
  repository: https://github.com/github/spec-kit
  license: MIT

requires:
  speckit_version: ">=0.2.0"

provides:
  commands:
    - name: speckit.agent-context.update
      file: commands/speckit.agent-context.update.md
      description: "Refresh the managed Spec Kit section in the coding agent context file"

hooks:
  after_specify:
    command: speckit.agent-context.update
    optional: true
    description: "Refresh agent context after specification"
  after_plan:
    command: speckit.agent-context.update
    optional: true
    description: "Refresh agent context after planning"

tags:
  - "agent"
  - "context"
  - "core"
````

## File: .specify/extensions/agent-context/README.md
````markdown
# Coding Agent Context Extension

This bundled extension manages the **coding agent context/instruction file** (e.g. `CLAUDE.md`, `.github/copilot-instructions.md`, `AGENTS.md`, `GEMINI.md`, …) for the active integration.

It owns the lifecycle of the managed section delimited by the configurable start/end markers (defaults: `<!-- SPECKIT START -->` / `<!-- SPECKIT END -->`).

## Why an extension?

Not every Spec Kit user wants Spec Kit to write into the coding agent's context file. Extracting this behavior into a dedicated extension lets users:

- **Opt out** entirely with `specify extension disable agent-context` — Spec Kit will then never create or modify the agent context file.
- **Customize the markers** by editing `.specify/extensions/agent-context/agent-context-config.yml` — both the Python layer and the bundled scripts honor the same `context_markers` value.
- **Refresh on demand** with `/speckit.agent-context.update`, or automatically through the hooks declared in `extension.yml` (`after_specify`, `after_plan`).

## Commands

| Command | Description |
|---------|-------------|
| `speckit.agent-context.update` | Refresh the managed section in the agent context file with the current plan path. |

## Configuration

All configuration flows through the extension's own config file at
`.specify/extensions/agent-context/agent-context-config.yml`:

```yaml
# Path to the coding agent context file managed by this extension
context_file: CLAUDE.md

# Delimiters for the managed Spec Kit section
context_markers:
  start: "<!-- SPECKIT START -->"
  end: "<!-- SPECKIT END -->"
```

- `context_file` — the project-relative path to the coding agent context file, written by `specify init` and `specify integration install`.
- `context_markers.start` / `.end` — the delimiters around the managed section. Edit these to use custom markers.

## Requirements

The bundled update scripts require **Python 3** with **PyYAML** for YAML/upsert processing (PowerShell can also use `ConvertFrom-Yaml` when available).

PyYAML ships with the `specify` CLI and is normally available via the same `python3` interpreter. If a hook reports *"PyYAML is required … not available in the current Python environment"*, it means the system `python3` differs from the one used to install Spec Kit. To resolve, run:

```bash
pip install pyyaml
# or target the specific interpreter Spec Kit uses:
/path/to/speckit-python -m pip install pyyaml
```

## Disable

```bash
specify extension disable agent-context
```

When disabled, Spec Kit skips context file creation, updates, and removal (the gates are inside `upsert_context_section()` and `remove_context_section()`).
````

## File: .specify/extensions/git/commands/speckit.git.commit.md
````markdown
---
description: "Auto-commit changes after a Spec Kit command completes"
---

# Auto-Commit Changes

Automatically stage and commit all changes after a Spec Kit command completes.

## Behavior

This command is invoked as a hook after (or before) core commands. It:

1. Determines the event name from the hook context (e.g., if invoked as an `after_specify` hook, the event is `after_specify`; if `before_plan`, the event is `before_plan`)
2. Checks `.specify/extensions/git/git-config.yml` for the `auto_commit` section
3. Looks up the specific event key to see if auto-commit is enabled
4. Falls back to `auto_commit.default` if no event-specific key exists
5. Uses the per-command `message` if configured, otherwise a default message
6. If enabled and there are uncommitted changes, runs `git add .` + `git commit`

## Execution

Determine the event name from the hook that triggered this command, then run the script:

- **Bash**: `.specify/extensions/git/scripts/bash/auto-commit.sh <event_name>`
- **PowerShell**: `.specify/extensions/git/scripts/powershell/auto-commit.ps1 <event_name>`

Replace `<event_name>` with the actual hook event (e.g., `after_specify`, `before_plan`, `after_implement`).

## Configuration

In `.specify/extensions/git/git-config.yml`:

```yaml
auto_commit:
  default: false          # Global toggle — set true to enable for all commands
  after_specify:
    enabled: true          # Override per-command
    message: "[Spec Kit] Add specification"
  after_plan:
    enabled: false
    message: "[Spec Kit] Add implementation plan"
```

## Graceful Degradation

- If Git is not available or the current directory is not a repository: skips with a warning
- If no config file exists: skips (disabled by default)
- If no changes to commit: skips with a message
````

## File: .specify/extensions/git/commands/speckit.git.feature.md
````markdown
---
description: "Create a feature branch with sequential or timestamp numbering"
---

# Create Feature Branch

Create and switch to a new git feature branch for the given specification. This command handles **branch creation only** — the spec directory and files are created by the core `__SPECKIT_COMMAND_SPECIFY__` workflow.

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Environment Variable Override

If the user explicitly provided `GIT_BRANCH_NAME` (e.g., via environment variable, argument, or in their request), pass it through to the script by setting the `GIT_BRANCH_NAME` environment variable before invoking the script. When `GIT_BRANCH_NAME` is set:
- The script uses the exact value as the branch name, bypassing all prefix/suffix generation
- `--short-name`, `--number`, and `--timestamp` flags are ignored
- `FEATURE_NUM` is extracted from the name if it starts with a numeric prefix, otherwise set to the full branch name

## Prerequisites

- Verify Git is available by running `git rev-parse --is-inside-work-tree 2>/dev/null`
- If Git is not available, warn the user and skip branch creation

## Branch Numbering Mode

Determine the branch numbering strategy by checking configuration in this order:

1. Check `.specify/extensions/git/git-config.yml` for `branch_numbering` value
2. Check `.specify/init-options.json` for `branch_numbering` value (backward compatibility)
3. Default to `sequential` if neither exists

## Execution

Generate a concise short name (2-4 words) for the branch:
- Analyze the feature description and extract the most meaningful keywords
- Use action-noun format when possible (e.g., "add-user-auth", "fix-payment-bug")
- Preserve technical terms and acronyms (OAuth2, API, JWT, etc.)

Run the appropriate script based on your platform:

- **Bash**: `.specify/extensions/git/scripts/bash/create-new-feature.sh --json --short-name "<short-name>" "<feature description>"`
- **Bash (timestamp)**: `.specify/extensions/git/scripts/bash/create-new-feature.sh --json --timestamp --short-name "<short-name>" "<feature description>"`
- **PowerShell**: `.specify/extensions/git/scripts/powershell/create-new-feature.ps1 -Json -ShortName "<short-name>" "<feature description>"`
- **PowerShell (timestamp)**: `.specify/extensions/git/scripts/powershell/create-new-feature.ps1 -Json -Timestamp -ShortName "<short-name>" "<feature description>"`

**IMPORTANT**:
- Do NOT pass `--number` — the script determines the correct next number automatically
- Always include the JSON flag (`--json` for Bash, `-Json` for PowerShell) so the output can be parsed reliably
- You must only ever run this script once per feature
- The JSON output will contain `BRANCH_NAME` and `FEATURE_NUM`

## Graceful Degradation

If Git is not installed or the current directory is not a Git repository:
- Branch creation is skipped with a warning: `[specify] Warning: Git repository not detected; skipped branch creation`
- The script still outputs `BRANCH_NAME` and `FEATURE_NUM` so the caller can reference them

## Output

The script outputs JSON with:
- `BRANCH_NAME`: The branch name (e.g., `003-user-auth` or `20260319-143022-user-auth`)
- `FEATURE_NUM`: The numeric or timestamp prefix used
````

## File: .specify/extensions/git/commands/speckit.git.initialize.md
````markdown
---
description: "Initialize a Git repository with an initial commit"
---

# Initialize Git Repository

Initialize a Git repository in the current project directory if one does not already exist.

## Execution

Run the appropriate script from the project root:

- **Bash**: `.specify/extensions/git/scripts/bash/initialize-repo.sh`
- **PowerShell**: `.specify/extensions/git/scripts/powershell/initialize-repo.ps1`

If the extension scripts are not found, fall back to:
- **Bash**: `git init && git add . && git commit -m "Initial commit from Specify template"`
- **PowerShell**: `git init; git add .; git commit -m "Initial commit from Specify template"`

The script handles all checks internally:
- Skips if Git is not available
- Skips if already inside a Git repository
- Runs `git init`, `git add .`, and `git commit` with an initial commit message

## Customization

Replace the script to add project-specific Git initialization steps:
- Custom `.gitignore` templates
- Default branch naming (`git config init.defaultBranch`)
- Git LFS setup
- Git hooks installation
- Commit signing configuration
- Git Flow initialization

## Output

On success:
- `[OK] Git repository initialized`

## Graceful Degradation

If Git is not installed:
- Warn the user
- Skip repository initialization
- The project continues to function without Git (specs can still be created under `specs/`)

If Git is installed but `git init`, `git add .`, or `git commit` fails:
- Surface the error to the user
- Stop this command rather than continuing with a partially initialized repository
````

## File: .specify/extensions/git/commands/speckit.git.remote.md
````markdown
---
description: "Detect Git remote URL for GitHub integration"
---

# Detect Git Remote URL

Detect the Git remote URL for integration with GitHub services (e.g., issue creation).

## Prerequisites

- Check if Git is available by running `git rev-parse --is-inside-work-tree 2>/dev/null`
- If Git is not available, output a warning and return empty:
  ```
  [specify] Warning: Git repository not detected; cannot determine remote URL
  ```

## Execution

Run the following command to get the remote URL:

```bash
git config --get remote.origin.url
```

## Output

Parse the remote URL and determine:

1. **Repository owner**: Extract from the URL (e.g., `github` from `https://github.com/github/spec-kit.git`)
2. **Repository name**: Extract from the URL (e.g., `spec-kit` from `https://github.com/github/spec-kit.git`)
3. **Is GitHub**: Whether the remote points to a GitHub repository

Supported URL formats:
- HTTPS: `https://github.com/<owner>/<repo>.git`
- SSH: `git@github.com:<owner>/<repo>.git`

> [!CAUTION]
> ONLY report a GitHub repository if the remote URL actually points to github.com.
> Do NOT assume the remote is GitHub if the URL format doesn't match.

## Graceful Degradation

If Git is not installed, the directory is not a Git repository, or no remote is configured:
- Return an empty result
- Do NOT error — other workflows should continue without Git remote information
````

## File: .specify/extensions/git/commands/speckit.git.validate.md
````markdown
---
description: "Validate current branch follows feature branch naming conventions"
---

# Validate Feature Branch

Validate that the current Git branch follows the expected feature branch naming conventions.

## Prerequisites

- Check if Git is available by running `git rev-parse --is-inside-work-tree 2>/dev/null`
- If Git is not available, output a warning and skip validation:
  ```
  [specify] Warning: Git repository not detected; skipped branch validation
  ```

## Validation Rules

Get the current branch name:

```bash
git rev-parse --abbrev-ref HEAD
```

The branch name must match one of these patterns:

1. **Sequential**: `^[0-9]{3,}-` (e.g., `001-feature-name`, `042-fix-bug`, `1000-big-feature`)
2. **Timestamp**: `^[0-9]{8}-[0-9]{6}-` (e.g., `20260319-143022-feature-name`)

## Execution

If on a feature branch (matches either pattern):
- Output: `✓ On feature branch: <branch-name>`
- Check if the corresponding spec directory exists under `specs/`:
  - For sequential branches, look for `specs/<prefix>-*` where prefix matches the numeric portion
  - For timestamp branches, look for `specs/<prefix>-*` where prefix matches the `YYYYMMDD-HHMMSS` portion
- If spec directory exists: `✓ Spec directory found: <path>`
- If spec directory missing: `⚠ No spec directory found for prefix <prefix>`

If NOT on a feature branch:
- Output: `✗ Not on a feature branch. Current branch: <branch-name>`
- Output: `Feature branches should be named like: 001-feature-name or 20260319-143022-feature-name`

## Graceful Degradation

If Git is not installed or the directory is not a Git repository:
- Check the `SPECIFY_FEATURE` environment variable as a fallback
- If set, validate that value against the naming patterns
- If not set, skip validation with a warning
````

## File: .specify/extensions/git/scripts/bash/auto-commit.sh
````bash
#!/usr/bin/env bash
# Git extension: auto-commit.sh
# Automatically commit changes after a Spec Kit command completes.
# Checks per-command config keys in git-config.yml before committing.
#
# Usage: auto-commit.sh <event_name>
#   e.g.: auto-commit.sh after_specify

set -e

EVENT_NAME="${1:-}"
if [ -z "$EVENT_NAME" ]; then
    echo "Usage: $0 <event_name>" >&2
    exit 1
fi

SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

_find_project_root() {
    local dir="$1"
    while [ "$dir" != "/" ]; do
        if [ -d "$dir/.specify" ] || [ -d "$dir/.git" ]; then
            echo "$dir"
            return 0
        fi
        dir="$(dirname "$dir")"
    done
    return 1
}

REPO_ROOT=$(_find_project_root "$SCRIPT_DIR") || REPO_ROOT="$(pwd)"
cd "$REPO_ROOT"

# Check if git is available
if ! command -v git >/dev/null 2>&1; then
    echo "[specify] Warning: Git not found; skipped auto-commit" >&2
    exit 0
fi

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "[specify] Warning: Not a Git repository; skipped auto-commit" >&2
    exit 0
fi

# Read per-command config from git-config.yml
_config_file="$REPO_ROOT/.specify/extensions/git/git-config.yml"
_enabled=false
_commit_msg=""

if [ -f "$_config_file" ]; then
    # Parse the auto_commit section for this event.
    # Look for auto_commit.<event_name>.enabled and .message
    # Also check auto_commit.default as fallback.
    _in_auto_commit=false
    _in_event=false
    _default_enabled=false

    while IFS= read -r _line; do
        # Detect auto_commit: section
        if echo "$_line" | grep -q '^auto_commit:'; then
            _in_auto_commit=true
            _in_event=false
            continue
        fi

        # Exit auto_commit section on next top-level key
        if $_in_auto_commit && echo "$_line" | grep -Eq '^[a-z]'; then
            break
        fi

        if $_in_auto_commit; then
            # Check default key
            if echo "$_line" | grep -Eq "^[[:space:]]+default:[[:space:]]"; then
                _val=$(echo "$_line" | sed 's/^[^:]*:[[:space:]]*//' | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]')
                [ "$_val" = "true" ] && _default_enabled=true
            fi

            # Detect our event subsection
            if echo "$_line" | grep -Eq "^[[:space:]]+${EVENT_NAME}:"; then
                _in_event=true
                continue
            fi

            # Inside our event subsection
            if $_in_event; then
                # Exit on next sibling key (same indent level as event name)
                if echo "$_line" | grep -Eq '^[[:space:]]{2}[a-z]' && ! echo "$_line" | grep -Eq '^[[:space:]]{4}'; then
                    _in_event=false
                    continue
                fi
                if echo "$_line" | grep -Eq '[[:space:]]+enabled:'; then
                    _val=$(echo "$_line" | sed 's/^[^:]*:[[:space:]]*//' | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]')
                    [ "$_val" = "true" ] && _enabled=true
                    [ "$_val" = "false" ] && _enabled=false
                fi
                if echo "$_line" | grep -Eq '[[:space:]]+message:'; then
                    _commit_msg=$(echo "$_line" | sed 's/^[^:]*:[[:space:]]*//' | sed 's/^["'\'']//' | sed 's/["'\'']*$//')
                fi
            fi
        fi
    done < "$_config_file"

    # If event-specific key not found, use default
    if [ "$_enabled" = "false" ] && [ "$_default_enabled" = "true" ]; then
        # Only use default if the event wasn't explicitly set to false
        # Check if event section existed at all
        if ! grep -q "^[[:space:]]*${EVENT_NAME}:" "$_config_file" 2>/dev/null; then
            _enabled=true
        fi
    fi
else
    # No config file — auto-commit disabled by default
    exit 0
fi

if [ "$_enabled" != "true" ]; then
    exit 0
fi

# Check if there are changes to commit
if git diff --quiet HEAD 2>/dev/null && git diff --cached --quiet 2>/dev/null && [ -z "$(git ls-files --others --exclude-standard 2>/dev/null)" ]; then
    echo "[specify] No changes to commit after $EVENT_NAME" >&2
    exit 0
fi

# Derive a human-readable command name from the event
# e.g., after_specify -> specify, before_plan -> plan
_command_name=$(echo "$EVENT_NAME" | sed 's/^after_//' | sed 's/^before_//')
_phase=$(echo "$EVENT_NAME" | grep -q '^before_' && echo 'before' || echo 'after')

# Use custom message if configured, otherwise default
if [ -z "$_commit_msg" ]; then
    _commit_msg="[Spec Kit] Auto-commit ${_phase} ${_command_name}"
fi

# Stage and commit
_git_out=$(git add . 2>&1) || { echo "[specify] Error: git add failed: $_git_out" >&2; exit 1; }
_git_out=$(git commit -q -m "$_commit_msg" 2>&1) || { echo "[specify] Error: git commit failed: $_git_out" >&2; exit 1; }

echo "[OK] Changes committed ${_phase} ${_command_name}" >&2
````

## File: .specify/extensions/git/scripts/bash/create-new-feature.sh
````bash
#!/usr/bin/env bash
# Git extension: create-new-feature.sh
# Adapted from core scripts/bash/create-new-feature.sh for extension layout.
# Sources common.sh from the project's installed scripts, falling back to
# git-common.sh for minimal git helpers.

set -e

JSON_MODE=false
DRY_RUN=false
ALLOW_EXISTING=false
SHORT_NAME=""
BRANCH_NUMBER=""
USE_TIMESTAMP=false
ARGS=()
i=1
while [ $i -le $# ]; do
    arg="${!i}"
    case "$arg" in
        --json)
            JSON_MODE=true
            ;;
        --dry-run)
            DRY_RUN=true
            ;;
        --allow-existing-branch)
            ALLOW_EXISTING=true
            ;;
        --short-name)
            if [ $((i + 1)) -gt $# ]; then
                echo 'Error: --short-name requires a value' >&2
                exit 1
            fi
            i=$((i + 1))
            next_arg="${!i}"
            if [[ "$next_arg" == --* ]]; then
                echo 'Error: --short-name requires a value' >&2
                exit 1
            fi
            SHORT_NAME="$next_arg"
            ;;
        --number)
            if [ $((i + 1)) -gt $# ]; then
                echo 'Error: --number requires a value' >&2
                exit 1
            fi
            i=$((i + 1))
            next_arg="${!i}"
            if [[ "$next_arg" == --* ]]; then
                echo 'Error: --number requires a value' >&2
                exit 1
            fi
            BRANCH_NUMBER="$next_arg"
            if [[ ! "$BRANCH_NUMBER" =~ ^[0-9]+$ ]]; then
                echo 'Error: --number must be a non-negative integer' >&2
                exit 1
            fi
            ;;
        --timestamp)
            USE_TIMESTAMP=true
            ;;
        --help|-h)
            echo "Usage: $0 [--json] [--dry-run] [--allow-existing-branch] [--short-name <name>] [--number N] [--timestamp] <feature_description>"
            echo ""
            echo "Options:"
            echo "  --json              Output in JSON format"
            echo "  --dry-run           Compute branch name without creating the branch"
            echo "  --allow-existing-branch  Switch to branch if it already exists instead of failing"
            echo "  --short-name <name> Provide a custom short name (2-4 words) for the branch"
            echo "  --number N          Specify branch number manually (overrides auto-detection)"
            echo "  --timestamp         Use timestamp prefix (YYYYMMDD-HHMMSS) instead of sequential numbering"
            echo "  --help, -h          Show this help message"
            echo ""
            echo "Environment variables:"
            echo "  GIT_BRANCH_NAME     Use this exact branch name, bypassing all prefix/suffix generation"
            echo ""
            echo "Examples:"
            echo "  $0 'Add user authentication system' --short-name 'user-auth'"
            echo "  $0 'Implement OAuth2 integration for API' --number 5"
            echo "  $0 --timestamp --short-name 'user-auth' 'Add user authentication'"
            echo "  GIT_BRANCH_NAME=my-branch $0 'feature description'"
            exit 0
            ;;
        *)
            ARGS+=("$arg")
            ;;
    esac
    i=$((i + 1))
done

FEATURE_DESCRIPTION="${ARGS[*]}"
if [ -z "$FEATURE_DESCRIPTION" ]; then
    echo "Usage: $0 [--json] [--dry-run] [--allow-existing-branch] [--short-name <name>] [--number N] [--timestamp] <feature_description>" >&2
    exit 1
fi

# Trim whitespace and validate description is not empty
FEATURE_DESCRIPTION=$(echo "$FEATURE_DESCRIPTION" | sed -E 's/^[[:space:]]+|[[:space:]]+$//g')
if [ -z "$FEATURE_DESCRIPTION" ]; then
    echo "Error: Feature description cannot be empty or contain only whitespace" >&2
    exit 1
fi

# Function to get highest number from specs directory
get_highest_from_specs() {
    local specs_dir="$1"
    local highest=0

    if [ -d "$specs_dir" ]; then
        for dir in "$specs_dir"/*; do
            [ -d "$dir" ] || continue
            dirname=$(basename "$dir")
            # Match sequential prefixes (>=3 digits), but skip timestamp dirs.
            if echo "$dirname" | grep -Eq '^[0-9]{3,}-' && ! echo "$dirname" | grep -Eq '^[0-9]{8}-[0-9]{6}-'; then
                number=$(echo "$dirname" | grep -Eo '^[0-9]+')
                number=$((10#$number))
                if [ "$number" -gt "$highest" ]; then
                    highest=$number
                fi
            fi
        done
    fi

    echo "$highest"
}

# Function to get highest number from git branches
get_highest_from_branches() {
    git branch -a 2>/dev/null | sed 's/^[* ]*//; s|^remotes/[^/]*/||' | _extract_highest_number
}

# Extract the highest sequential feature number from a list of ref names (one per line).
_extract_highest_number() {
    local highest=0
    while IFS= read -r name; do
        [ -z "$name" ] && continue
        if echo "$name" | grep -Eq '^[0-9]{3,}-' && ! echo "$name" | grep -Eq '^[0-9]{8}-[0-9]{6}-'; then
            number=$(echo "$name" | grep -Eo '^[0-9]+' || echo "0")
            number=$((10#$number))
            if [ "$number" -gt "$highest" ]; then
                highest=$number
            fi
        fi
    done
    echo "$highest"
}

# Function to get highest number from remote branches without fetching (side-effect-free)
get_highest_from_remote_refs() {
    local highest=0

    for remote in $(git remote 2>/dev/null); do
        local remote_highest
        remote_highest=$(GIT_TERMINAL_PROMPT=0 git ls-remote --heads "$remote" 2>/dev/null | sed 's|.*refs/heads/||' | _extract_highest_number)
        if [ "$remote_highest" -gt "$highest" ]; then
            highest=$remote_highest
        fi
    done

    echo "$highest"
}

# Function to check existing branches and return next available number.
check_existing_branches() {
    local specs_dir="$1"
    local skip_fetch="${2:-false}"

    if [ "$skip_fetch" = true ]; then
        local highest_remote=$(get_highest_from_remote_refs)
        local highest_branch=$(get_highest_from_branches)
        if [ "$highest_remote" -gt "$highest_branch" ]; then
            highest_branch=$highest_remote
        fi
    else
        git fetch --all --prune >/dev/null 2>&1 || true
        local highest_branch=$(get_highest_from_branches)
    fi

    local highest_spec=$(get_highest_from_specs "$specs_dir")

    local max_num=$highest_branch
    if [ "$highest_spec" -gt "$max_num" ]; then
        max_num=$highest_spec
    fi

    echo $((max_num + 1))
}

# Function to clean and format a branch name
clean_branch_name() {
    local name="$1"
    echo "$name" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/-\+/-/g' | sed 's/^-//' | sed 's/-$//'
}

# ---------------------------------------------------------------------------
# Source common.sh for resolve_template, json_escape, get_repo_root, has_git.
#
# Search locations in priority order:
#  1. .specify/scripts/bash/common.sh under the project root (installed project)
#  2. scripts/bash/common.sh under the project root (source checkout fallback)
#  3. git-common.sh next to this script (minimal fallback — lacks resolve_template)
# ---------------------------------------------------------------------------
SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Find project root by walking up from the script location
_find_project_root() {
    local dir="$1"
    while [ "$dir" != "/" ]; do
        if [ -d "$dir/.specify" ] || [ -d "$dir/.git" ]; then
            echo "$dir"
            return 0
        fi
        dir="$(dirname "$dir")"
    done
    return 1
}

_common_loaded=false
_PROJECT_ROOT=$(_find_project_root "$SCRIPT_DIR") || true

if [ -n "$_PROJECT_ROOT" ] && [ -f "$_PROJECT_ROOT/.specify/scripts/bash/common.sh" ]; then
    source "$_PROJECT_ROOT/.specify/scripts/bash/common.sh"
    _common_loaded=true
elif [ -n "$_PROJECT_ROOT" ] && [ -f "$_PROJECT_ROOT/scripts/bash/common.sh" ]; then
    source "$_PROJECT_ROOT/scripts/bash/common.sh"
    _common_loaded=true
elif [ -f "$SCRIPT_DIR/git-common.sh" ]; then
    source "$SCRIPT_DIR/git-common.sh"
    _common_loaded=true
fi

if [ "$_common_loaded" != "true" ]; then
    echo "Error: Could not locate common.sh or git-common.sh. Please ensure the Specify core scripts are installed." >&2
    exit 1
fi

# Resolve repository root
if type get_repo_root >/dev/null 2>&1; then
    REPO_ROOT=$(get_repo_root)
elif git rev-parse --show-toplevel >/dev/null 2>&1; then
    REPO_ROOT=$(git rev-parse --show-toplevel)
elif [ -n "$_PROJECT_ROOT" ]; then
    REPO_ROOT="$_PROJECT_ROOT"
else
    echo "Error: Could not determine repository root." >&2
    exit 1
fi

# Check if git is available at this repo root
if type has_git >/dev/null 2>&1; then
    if has_git "$REPO_ROOT"; then
        HAS_GIT=true
    else
        HAS_GIT=false
    fi
elif git -C "$REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    HAS_GIT=true
else
    HAS_GIT=false
fi

cd "$REPO_ROOT"

SPECS_DIR="$REPO_ROOT/specs"

# Function to generate branch name with stop word filtering
generate_branch_name() {
    local description="$1"

    local stop_words="^(i|a|an|the|to|for|of|in|on|at|by|with|from|is|are|was|were|be|been|being|have|has|had|do|does|did|will|would|should|could|can|may|might|must|shall|this|that|these|those|my|your|our|their|want|need|add|get|set)$"

    local clean_name=$(echo "$description" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/ /g')

    local meaningful_words=()
    for word in $clean_name; do
        [ -z "$word" ] && continue
        if ! echo "$word" | grep -qiE "$stop_words"; then
            if [ ${#word} -ge 3 ]; then
                meaningful_words+=("$word")
            elif echo "$description" | grep -qw -- "${word^^}"; then
                meaningful_words+=("$word")
            fi
        fi
    done

    if [ ${#meaningful_words[@]} -gt 0 ]; then
        local max_words=3
        if [ ${#meaningful_words[@]} -eq 4 ]; then max_words=4; fi

        local result=""
        local count=0
        for word in "${meaningful_words[@]}"; do
            if [ $count -ge $max_words ]; then break; fi
            if [ -n "$result" ]; then result="$result-"; fi
            result="$result$word"
            count=$((count + 1))
        done
        echo "$result"
    else
        local cleaned=$(clean_branch_name "$description")
        echo "$cleaned" | tr '-' '\n' | grep -v '^$' | head -3 | tr '\n' '-' | sed 's/-$//'
    fi
}

# Check for GIT_BRANCH_NAME env var override (exact branch name, no prefix/suffix)
if [ -n "${GIT_BRANCH_NAME:-}" ]; then
    BRANCH_NAME="$GIT_BRANCH_NAME"
    # Extract FEATURE_NUM from the branch name if it starts with a numeric prefix
    # Check timestamp pattern first (YYYYMMDD-HHMMSS-) since it also matches the simpler ^[0-9]+ pattern
    if echo "$BRANCH_NAME" | grep -Eq '^[0-9]{8}-[0-9]{6}-'; then
        FEATURE_NUM=$(echo "$BRANCH_NAME" | grep -Eo '^[0-9]{8}-[0-9]{6}')
        BRANCH_SUFFIX="${BRANCH_NAME#${FEATURE_NUM}-}"
    elif echo "$BRANCH_NAME" | grep -Eq '^[0-9]+-'; then
        FEATURE_NUM=$(echo "$BRANCH_NAME" | grep -Eo '^[0-9]+')
        BRANCH_SUFFIX="${BRANCH_NAME#${FEATURE_NUM}-}"
    else
        FEATURE_NUM="$BRANCH_NAME"
        BRANCH_SUFFIX="$BRANCH_NAME"
    fi
else
    # Generate branch name
    if [ -n "$SHORT_NAME" ]; then
        BRANCH_SUFFIX=$(clean_branch_name "$SHORT_NAME")
    else
        BRANCH_SUFFIX=$(generate_branch_name "$FEATURE_DESCRIPTION")
    fi

    # Warn if --number and --timestamp are both specified
    if [ "$USE_TIMESTAMP" = true ] && [ -n "$BRANCH_NUMBER" ]; then
        >&2 echo "[specify] Warning: --number is ignored when --timestamp is used"
        BRANCH_NUMBER=""
    fi

    # Determine branch prefix
    if [ "$USE_TIMESTAMP" = true ]; then
        FEATURE_NUM=$(date +%Y%m%d-%H%M%S)
        BRANCH_NAME="${FEATURE_NUM}-${BRANCH_SUFFIX}"
    else
        if [ -z "$BRANCH_NUMBER" ]; then
            if [ "$DRY_RUN" = true ] && [ "$HAS_GIT" = true ]; then
                BRANCH_NUMBER=$(check_existing_branches "$SPECS_DIR" true)
            elif [ "$DRY_RUN" = true ]; then
                HIGHEST=$(get_highest_from_specs "$SPECS_DIR")
                BRANCH_NUMBER=$((HIGHEST + 1))
            elif [ "$HAS_GIT" = true ]; then
                BRANCH_NUMBER=$(check_existing_branches "$SPECS_DIR")
            else
                HIGHEST=$(get_highest_from_specs "$SPECS_DIR")
                BRANCH_NUMBER=$((HIGHEST + 1))
            fi
        fi

        FEATURE_NUM=$(printf "%03d" "$((10#$BRANCH_NUMBER))")
        BRANCH_NAME="${FEATURE_NUM}-${BRANCH_SUFFIX}"
    fi
fi

# GitHub enforces a 244-byte limit on branch names
MAX_BRANCH_LENGTH=244
_byte_length() { printf '%s' "$1" | LC_ALL=C wc -c | tr -d ' '; }
BRANCH_BYTE_LEN=$(_byte_length "$BRANCH_NAME")
if [ -n "${GIT_BRANCH_NAME:-}" ] && [ "$BRANCH_BYTE_LEN" -gt $MAX_BRANCH_LENGTH ]; then
    >&2 echo "Error: GIT_BRANCH_NAME must be 244 bytes or fewer in UTF-8. Provided value is ${BRANCH_BYTE_LEN} bytes."
    exit 1
elif [ "$BRANCH_BYTE_LEN" -gt $MAX_BRANCH_LENGTH ]; then
    PREFIX_LENGTH=$(( ${#FEATURE_NUM} + 1 ))
    MAX_SUFFIX_LENGTH=$((MAX_BRANCH_LENGTH - PREFIX_LENGTH))

    TRUNCATED_SUFFIX=$(echo "$BRANCH_SUFFIX" | cut -c1-$MAX_SUFFIX_LENGTH)
    TRUNCATED_SUFFIX=$(echo "$TRUNCATED_SUFFIX" | sed 's/-$//')

    ORIGINAL_BRANCH_NAME="$BRANCH_NAME"
    BRANCH_NAME="${FEATURE_NUM}-${TRUNCATED_SUFFIX}"

    >&2 echo "[specify] Warning: Branch name exceeded GitHub's 244-byte limit"
    >&2 echo "[specify] Original: $ORIGINAL_BRANCH_NAME (${#ORIGINAL_BRANCH_NAME} bytes)"
    >&2 echo "[specify] Truncated to: $BRANCH_NAME (${#BRANCH_NAME} bytes)"
fi

if [ "$DRY_RUN" != true ]; then
    if [ "$HAS_GIT" = true ]; then
        branch_create_error=""
        if ! branch_create_error=$(git checkout -q -b "$BRANCH_NAME" 2>&1); then
            current_branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
            if git branch --list "$BRANCH_NAME" | grep -q .; then
                if [ "$ALLOW_EXISTING" = true ]; then
                    if [ "$current_branch" = "$BRANCH_NAME" ]; then
                        :
                    elif ! switch_branch_error=$(git checkout -q "$BRANCH_NAME" 2>&1); then
                        >&2 echo "Error: Failed to switch to existing branch '$BRANCH_NAME'. Please resolve any local changes or conflicts and try again."
                        if [ -n "$switch_branch_error" ]; then
                            >&2 printf '%s\n' "$switch_branch_error"
                        fi
                        exit 1
                    fi
                elif [ "$USE_TIMESTAMP" = true ]; then
                    >&2 echo "Error: Branch '$BRANCH_NAME' already exists. Rerun to get a new timestamp or use a different --short-name."
                    exit 1
                else
                    >&2 echo "Error: Branch '$BRANCH_NAME' already exists. Please use a different feature name or specify a different number with --number."
                    exit 1
                fi
            else
                >&2 echo "Error: Failed to create git branch '$BRANCH_NAME'."
                if [ -n "$branch_create_error" ]; then
                    >&2 printf '%s\n' "$branch_create_error"
                else
                    >&2 echo "Please check your git configuration and try again."
                fi
                exit 1
            fi
        fi
    else
        >&2 echo "[specify] Warning: Git repository not detected; skipped branch creation for $BRANCH_NAME"
    fi

    printf '# To persist: export SPECIFY_FEATURE=%q\n' "$BRANCH_NAME" >&2
fi

if $JSON_MODE; then
    if command -v jq >/dev/null 2>&1; then
        if [ "$DRY_RUN" = true ]; then
            jq -cn \
                --arg branch_name "$BRANCH_NAME" \
                --arg feature_num "$FEATURE_NUM" \
                '{BRANCH_NAME:$branch_name,FEATURE_NUM:$feature_num,DRY_RUN:true}'
        else
            jq -cn \
                --arg branch_name "$BRANCH_NAME" \
                --arg feature_num "$FEATURE_NUM" \
                '{BRANCH_NAME:$branch_name,FEATURE_NUM:$feature_num}'
        fi
    else
        if type json_escape >/dev/null 2>&1; then
            _je_branch=$(json_escape "$BRANCH_NAME")
            _je_num=$(json_escape "$FEATURE_NUM")
        else
            _je_branch="$BRANCH_NAME"
            _je_num="$FEATURE_NUM"
        fi
        if [ "$DRY_RUN" = true ]; then
            printf '{"BRANCH_NAME":"%s","FEATURE_NUM":"%s","DRY_RUN":true}\n' "$_je_branch" "$_je_num"
        else
            printf '{"BRANCH_NAME":"%s","FEATURE_NUM":"%s"}\n' "$_je_branch" "$_je_num"
        fi
    fi
else
    echo "BRANCH_NAME: $BRANCH_NAME"
    echo "FEATURE_NUM: $FEATURE_NUM"
    if [ "$DRY_RUN" != true ]; then
        printf '# To persist in your shell: export SPECIFY_FEATURE=%q\n' "$BRANCH_NAME"
    fi
fi
````

## File: .specify/extensions/git/scripts/bash/git-common.sh
````bash
#!/usr/bin/env bash
# Git-specific common functions for the git extension.
# Extracted from scripts/bash/common.sh — contains only git-specific
# branch validation and detection logic.

# Check if we have git available at the repo root
has_git() {
    local repo_root="${1:-$(pwd)}"
    { [ -d "$repo_root/.git" ] || [ -f "$repo_root/.git" ]; } && \
        command -v git >/dev/null 2>&1 && \
        git -C "$repo_root" rev-parse --is-inside-work-tree >/dev/null 2>&1
}

# Strip a single optional path segment (e.g. gitflow "feat/004-name" -> "004-name").
# Only when the full name is exactly two slash-free segments; otherwise returns the raw name.
spec_kit_effective_branch_name() {
    local raw="$1"
    if [[ "$raw" =~ ^([^/]+)/([^/]+)$ ]]; then
        printf '%s\n' "${BASH_REMATCH[2]}"
    else
        printf '%s\n' "$raw"
    fi
}

# Validate that a branch name matches the expected feature branch pattern.
# Accepts sequential (###-* with >=3 digits) or timestamp (YYYYMMDD-HHMMSS-*) formats.
# Logic aligned with scripts/bash/common.sh check_feature_branch after effective-name normalization.
check_feature_branch() {
    local raw="$1"
    local has_git_repo="$2"

    # For non-git repos, we can't enforce branch naming but still provide output
    if [[ "$has_git_repo" != "true" ]]; then
        echo "[specify] Warning: Git repository not detected; skipped branch validation" >&2
        return 0
    fi

    local branch
    branch=$(spec_kit_effective_branch_name "$raw")

    # Accept sequential prefix (3+ digits) but exclude malformed timestamps
    # Malformed: 7-or-8 digit date + 6-digit time with no trailing slug (e.g. "2026031-143022" or "20260319-143022")
    local is_sequential=false
    if [[ "$branch" =~ ^[0-9]{3,}- ]] && [[ ! "$branch" =~ ^[0-9]{7}-[0-9]{6}- ]] && [[ ! "$branch" =~ ^[0-9]{7,8}-[0-9]{6}$ ]]; then
        is_sequential=true
    fi
    if [[ "$is_sequential" != "true" ]] && [[ ! "$branch" =~ ^[0-9]{8}-[0-9]{6}- ]]; then
        echo "ERROR: Not on a feature branch. Current branch: $raw" >&2
        echo "Feature branches should be named like: 001-feature-name, 1234-feature-name, or 20260319-143022-feature-name" >&2
        return 1
    fi

    return 0
}
````

## File: .specify/extensions/git/scripts/bash/initialize-repo.sh
````bash
#!/usr/bin/env bash
# Git extension: initialize-repo.sh
# Initialize a Git repository with an initial commit.
# Customizable — replace this script to add .gitignore templates,
# default branch config, git-flow, LFS, signing, etc.

set -e

SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Find project root
_find_project_root() {
    local dir="$1"
    while [ "$dir" != "/" ]; do
        if [ -d "$dir/.specify" ] || [ -d "$dir/.git" ]; then
            echo "$dir"
            return 0
        fi
        dir="$(dirname "$dir")"
    done
    return 1
}

REPO_ROOT=$(_find_project_root "$SCRIPT_DIR") || REPO_ROOT="$(pwd)"
cd "$REPO_ROOT"

# Read commit message from extension config, fall back to default
COMMIT_MSG="[Spec Kit] Initial commit"
_config_file="$REPO_ROOT/.specify/extensions/git/git-config.yml"
if [ -f "$_config_file" ]; then
    _msg=$(grep '^init_commit_message:' "$_config_file" 2>/dev/null | sed 's/^init_commit_message:[[:space:]]*//' | sed 's/^["'\'']//' | sed 's/["'\'']*$//')
    if [ -n "$_msg" ]; then
        COMMIT_MSG="$_msg"
    fi
fi

# Check if git is available
if ! command -v git >/dev/null 2>&1; then
    echo "[specify] Warning: Git not found; skipped repository initialization" >&2
    exit 0
fi

# Check if already a git repo
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "[specify] Git repository already initialized; skipping" >&2
    exit 0
fi

# Initialize
_git_out=$(git init -q 2>&1) || { echo "[specify] Error: git init failed: $_git_out" >&2; exit 1; }
_git_out=$(git add . 2>&1) || { echo "[specify] Error: git add failed: $_git_out" >&2; exit 1; }
_git_out=$(git commit --allow-empty -q -m "$COMMIT_MSG" 2>&1) || { echo "[specify] Error: git commit failed: $_git_out" >&2; exit 1; }

echo "✓ Git repository initialized" >&2
````

## File: .specify/extensions/git/scripts/powershell/auto-commit.ps1
````powershell
#!/usr/bin/env pwsh
# Git extension: auto-commit.ps1
# Automatically commit changes after a Spec Kit command completes.
# Checks per-command config keys in git-config.yml before committing.
#
# Usage: auto-commit.ps1 <event_name>
#   e.g.: auto-commit.ps1 after_specify
param(
    [Parameter(Position = 0, Mandatory = $true)]
    [string]$EventName
)
$ErrorActionPreference = 'Stop'

function Find-ProjectRoot {
    param([string]$StartDir)
    $current = Resolve-Path $StartDir
    while ($true) {
        foreach ($marker in @('.specify', '.git')) {
            if (Test-Path (Join-Path $current $marker)) {
                return $current
            }
        }
        $parent = Split-Path $current -Parent
        if ($parent -eq $current) { return $null }
        $current = $parent
    }
}

$repoRoot = Find-ProjectRoot -StartDir $PSScriptRoot
if (-not $repoRoot) { $repoRoot = Get-Location }
Set-Location $repoRoot

# Check if git is available
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Warning "[specify] Warning: Git not found; skipped auto-commit"
    exit 0
}

# Temporarily relax ErrorActionPreference so git stderr warnings
# (e.g. CRLF notices on Windows) do not become terminating errors.
$savedEAP = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
try {
    git rev-parse --is-inside-work-tree 2>$null | Out-Null
    $isRepo = $LASTEXITCODE -eq 0
} finally {
    $ErrorActionPreference = $savedEAP
}
if (-not $isRepo) {
    Write-Warning "[specify] Warning: Not a Git repository; skipped auto-commit"
    exit 0
}

# Read per-command config from git-config.yml
$configFile = Join-Path $repoRoot ".specify/extensions/git/git-config.yml"
$enabled = $false
$commitMsg = ""

if (Test-Path $configFile) {
    # Parse YAML to find auto_commit section
    $inAutoCommit = $false
    $inEvent = $false
    $defaultEnabled = $false

    foreach ($line in Get-Content $configFile) {
        # Detect auto_commit: section
        if ($line -match '^auto_commit:') {
            $inAutoCommit = $true
            $inEvent = $false
            continue
        }

        # Exit auto_commit section on next top-level key
        if ($inAutoCommit -and $line -match '^[a-z]') {
            break
        }

        if ($inAutoCommit) {
            # Check default key
            if ($line -match '^\s+default:\s*(.+)$') {
                $val = $matches[1].Trim().ToLower()
                if ($val -eq 'true') { $defaultEnabled = $true }
            }

            # Detect our event subsection
            if ($line -match "^\s+${EventName}:") {
                $inEvent = $true
                continue
            }

            # Inside our event subsection
            if ($inEvent) {
                # Exit on next sibling key (2-space indent, not 4+)
                if ($line -match '^\s{2}[a-z]' -and $line -notmatch '^\s{4}') {
                    $inEvent = $false
                    continue
                }
                if ($line -match '\s+enabled:\s*(.+)$') {
                    $val = $matches[1].Trim().ToLower()
                    if ($val -eq 'true') { $enabled = $true }
                    if ($val -eq 'false') { $enabled = $false }
                }
                if ($line -match '\s+message:\s*(.+)$') {
                    $commitMsg = $matches[1].Trim() -replace '^["'']' -replace '["'']$'
                }
            }
        }
    }

    # If event-specific key not found, use default
    if (-not $enabled -and $defaultEnabled) {
        $hasEventKey = Select-String -Path $configFile -Pattern "^\s*${EventName}:" -Quiet
        if (-not $hasEventKey) {
            $enabled = $true
        }
    }
} else {
    # No config file -- auto-commit disabled by default
    exit 0
}

if (-not $enabled) {
    exit 0
}

# Check if there are changes to commit
# Relax ErrorActionPreference so CRLF warnings on stderr do not terminate.
$savedEAP = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
try {
    git diff --quiet HEAD 2>$null; $d1 = $LASTEXITCODE
    git diff --cached --quiet 2>$null; $d2 = $LASTEXITCODE
    $untracked = git ls-files --others --exclude-standard 2>$null
} finally {
    $ErrorActionPreference = $savedEAP
}

if ($d1 -eq 0 -and $d2 -eq 0 -and -not $untracked) {
    Write-Host "[specify] No changes to commit after $EventName" -ForegroundColor DarkGray
    exit 0
}

# Derive a human-readable command name from the event
$commandName = $EventName -replace '^after_', '' -replace '^before_', ''
$phase = if ($EventName -match '^before_') { 'before' } else { 'after' }

# Use custom message if configured, otherwise default
if (-not $commitMsg) {
    $commitMsg = "[Spec Kit] Auto-commit $phase $commandName"
}

# Stage and commit
# Relax ErrorActionPreference so CRLF warnings on stderr do not terminate,
# while still allowing redirected error output to be captured for diagnostics.
$savedEAP = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
try {
    $out = git add . 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "git add failed: $out" }
    $out = git commit -q -m $commitMsg 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "git commit failed: $out" }
} catch {
    Write-Warning "[specify] Error: $_"
    exit 1
} finally {
    $ErrorActionPreference = $savedEAP
}

Write-Host "[OK] Changes committed $phase $commandName"
````

## File: .specify/extensions/git/scripts/powershell/create-new-feature.ps1
````powershell
#!/usr/bin/env pwsh
# Git extension: create-new-feature.ps1
# Adapted from core scripts/powershell/create-new-feature.ps1 for extension layout.
# Sources common.ps1 from the project's installed scripts, falling back to
# git-common.ps1 for minimal git helpers.
[CmdletBinding()]
param(
    [switch]$Json,
    [switch]$AllowExistingBranch,
    [switch]$DryRun,
    [string]$ShortName,
    [Parameter()]
    [long]$Number = 0,
    [switch]$Timestamp,
    [switch]$Help,
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$FeatureDescription
)
$ErrorActionPreference = 'Stop'

if ($Help) {
    Write-Host "Usage: ./create-new-feature.ps1 [-Json] [-DryRun] [-AllowExistingBranch] [-ShortName <name>] [-Number N] [-Timestamp] <feature description>"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -Json               Output in JSON format"
    Write-Host "  -DryRun             Compute branch name without creating the branch"
    Write-Host "  -AllowExistingBranch  Switch to branch if it already exists instead of failing"
    Write-Host "  -ShortName <name>   Provide a custom short name (2-4 words) for the branch"
    Write-Host "  -Number N           Specify branch number manually (overrides auto-detection)"
    Write-Host "  -Timestamp          Use timestamp prefix (YYYYMMDD-HHMMSS) instead of sequential numbering"
    Write-Host "  -Help               Show this help message"
    Write-Host ""
    Write-Host "Environment variables:"
    Write-Host "  GIT_BRANCH_NAME     Use this exact branch name, bypassing all prefix/suffix generation"
    Write-Host ""
    exit 0
}

if (-not $FeatureDescription -or $FeatureDescription.Count -eq 0) {
    Write-Error "Usage: ./create-new-feature.ps1 [-Json] [-DryRun] [-AllowExistingBranch] [-ShortName <name>] [-Number N] [-Timestamp] <feature description>"
    exit 1
}

$featureDesc = ($FeatureDescription -join ' ').Trim()

if ([string]::IsNullOrWhiteSpace($featureDesc)) {
    Write-Error "Error: Feature description cannot be empty or contain only whitespace"
    exit 1
}

function Get-HighestNumberFromSpecs {
    param([string]$SpecsDir)

    [long]$highest = 0
    if (Test-Path $SpecsDir) {
        Get-ChildItem -Path $SpecsDir -Directory | ForEach-Object {
            if ($_.Name -match '^(\d{3,})-' -and $_.Name -notmatch '^\d{8}-\d{6}-') {
                [long]$num = 0
                if ([long]::TryParse($matches[1], [ref]$num) -and $num -gt $highest) {
                    $highest = $num
                }
            }
        }
    }
    return $highest
}

function Get-HighestNumberFromNames {
    param([string[]]$Names)

    [long]$highest = 0
    foreach ($name in $Names) {
        if ($name -match '^(\d{3,})-' -and $name -notmatch '^\d{8}-\d{6}-') {
            [long]$num = 0
            if ([long]::TryParse($matches[1], [ref]$num) -and $num -gt $highest) {
                $highest = $num
            }
        }
    }
    return $highest
}

function Get-HighestNumberFromBranches {
    param()

    try {
        $branches = git branch -a 2>$null
        if ($LASTEXITCODE -eq 0 -and $branches) {
            $cleanNames = $branches | ForEach-Object {
                $_.Trim() -replace '^\*?\s+', '' -replace '^remotes/[^/]+/', ''
            }
            return Get-HighestNumberFromNames -Names $cleanNames
        }
    } catch {
        Write-Verbose "Could not check Git branches: $_"
    }
    return 0
}

function Get-HighestNumberFromRemoteRefs {
    [long]$highest = 0
    try {
        $remotes = git remote 2>$null
        if ($remotes) {
            foreach ($remote in $remotes) {
                $env:GIT_TERMINAL_PROMPT = '0'
                $refs = git ls-remote --heads $remote 2>$null
                $env:GIT_TERMINAL_PROMPT = $null
                if ($LASTEXITCODE -eq 0 -and $refs) {
                    $refNames = $refs | ForEach-Object {
                        if ($_ -match 'refs/heads/(.+)$') { $matches[1] }
                    } | Where-Object { $_ }
                    $remoteHighest = Get-HighestNumberFromNames -Names $refNames
                    if ($remoteHighest -gt $highest) { $highest = $remoteHighest }
                }
            }
        }
    } catch {
        Write-Verbose "Could not query remote refs: $_"
    }
    return $highest
}

function Get-NextBranchNumber {
    param(
        [string]$SpecsDir,
        [switch]$SkipFetch
    )

    if ($SkipFetch) {
        $highestBranch = Get-HighestNumberFromBranches
        $highestRemote = Get-HighestNumberFromRemoteRefs
        $highestBranch = [Math]::Max($highestBranch, $highestRemote)
    } else {
        try {
            git fetch --all --prune 2>$null | Out-Null
        } catch { }
        $highestBranch = Get-HighestNumberFromBranches
    }

    $highestSpec = Get-HighestNumberFromSpecs -SpecsDir $SpecsDir
    $maxNum = [Math]::Max($highestBranch, $highestSpec)
    return $maxNum + 1
}

function ConvertTo-CleanBranchName {
    param([string]$Name)
    return $Name.ToLower() -replace '[^a-z0-9]', '-' -replace '-{2,}', '-' -replace '^-', '' -replace '-$', ''
}

# ---------------------------------------------------------------------------
# Source common.ps1 from the project's installed scripts.
# Search locations in priority order:
#  1. .specify/scripts/powershell/common.ps1 under the project root
#  2. scripts/powershell/common.ps1 under the project root (source checkout)
#  3. git-common.ps1 next to this script (minimal fallback)
# ---------------------------------------------------------------------------
function Find-ProjectRoot {
    param([string]$StartDir)
    $current = Resolve-Path $StartDir
    while ($true) {
        foreach ($marker in @('.specify', '.git')) {
            if (Test-Path (Join-Path $current $marker)) {
                return $current
            }
        }
        $parent = Split-Path $current -Parent
        if ($parent -eq $current) { return $null }
        $current = $parent
    }
}

$projectRoot = Find-ProjectRoot -StartDir $PSScriptRoot
$commonLoaded = $false

if ($projectRoot) {
    $candidates = @(
        (Join-Path $projectRoot ".specify/scripts/powershell/common.ps1"),
        (Join-Path $projectRoot "scripts/powershell/common.ps1")
    )
    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            . $candidate
            $commonLoaded = $true
            break
        }
    }
}

if (-not $commonLoaded -and (Test-Path "$PSScriptRoot/git-common.ps1")) {
    . "$PSScriptRoot/git-common.ps1"
    $commonLoaded = $true
}

if (-not $commonLoaded) {
    throw "Unable to locate common script file. Please ensure the Specify core scripts are installed."
}

# Resolve repository root
if (Get-Command Get-RepoRoot -ErrorAction SilentlyContinue) {
    $repoRoot = Get-RepoRoot
} elseif ($projectRoot) {
    $repoRoot = $projectRoot
} else {
    throw "Could not determine repository root."
}

# Check if git is available
if (Get-Command Test-HasGit -ErrorAction SilentlyContinue) {
    # Call without parameters for compatibility with core common.ps1 (no -RepoRoot param)
    # and git-common.ps1 (has -RepoRoot param with default).
    $hasGit = Test-HasGit
} else {
    try {
        git -C $repoRoot rev-parse --is-inside-work-tree 2>$null | Out-Null
        $hasGit = ($LASTEXITCODE -eq 0)
    } catch {
        $hasGit = $false
    }
}

Set-Location $repoRoot

$specsDir = Join-Path $repoRoot 'specs'

function Get-BranchName {
    param([string]$Description)

    $stopWords = @(
        'i', 'a', 'an', 'the', 'to', 'for', 'of', 'in', 'on', 'at', 'by', 'with', 'from',
        'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
        'do', 'does', 'did', 'will', 'would', 'should', 'could', 'can', 'may', 'might', 'must', 'shall',
        'this', 'that', 'these', 'those', 'my', 'your', 'our', 'their',
        'want', 'need', 'add', 'get', 'set'
    )

    $cleanName = $Description.ToLower() -replace '[^a-z0-9\s]', ' '
    $words = $cleanName -split '\s+' | Where-Object { $_ }

    $meaningfulWords = @()
    foreach ($word in $words) {
        if ($stopWords -contains $word) { continue }
        if ($word.Length -ge 3) {
            $meaningfulWords += $word
        } elseif ($Description -match "\b$($word.ToUpper())\b") {
            $meaningfulWords += $word
        }
    }

    if ($meaningfulWords.Count -gt 0) {
        $maxWords = if ($meaningfulWords.Count -eq 4) { 4 } else { 3 }
        $result = ($meaningfulWords | Select-Object -First $maxWords) -join '-'
        return $result
    } else {
        $result = ConvertTo-CleanBranchName -Name $Description
        $fallbackWords = ($result -split '-') | Where-Object { $_ } | Select-Object -First 3
        return [string]::Join('-', $fallbackWords)
    }
}

# Check for GIT_BRANCH_NAME env var override (exact branch name, no prefix/suffix)
if ($env:GIT_BRANCH_NAME) {
    $branchName = $env:GIT_BRANCH_NAME
    # Check 244-byte limit (UTF-8) for override names
    $branchNameUtf8ByteCount = [System.Text.Encoding]::UTF8.GetByteCount($branchName)
    if ($branchNameUtf8ByteCount -gt 244) {
        throw "GIT_BRANCH_NAME must be 244 bytes or fewer in UTF-8. Provided value is $branchNameUtf8ByteCount bytes; please supply a shorter override branch name."
    }
    # Extract FEATURE_NUM from the branch name if it starts with a numeric prefix
    # Check timestamp pattern first (YYYYMMDD-HHMMSS-) since it also matches the simpler ^\d+ pattern
    if ($branchName -match '^(\d{8}-\d{6})-') {
        $featureNum = $matches[1]
    } elseif ($branchName -match '^(\d+)-') {
        $featureNum = $matches[1]
    } else {
        $featureNum = $branchName
    }
} else {
    if ($ShortName) {
        $branchSuffix = ConvertTo-CleanBranchName -Name $ShortName
    } else {
        $branchSuffix = Get-BranchName -Description $featureDesc
    }

    if ($Timestamp -and $Number -ne 0) {
        Write-Warning "[specify] Warning: -Number is ignored when -Timestamp is used"
        $Number = 0
    }

    if ($Timestamp) {
        $featureNum = Get-Date -Format 'yyyyMMdd-HHmmss'
        $branchName = "$featureNum-$branchSuffix"
    } else {
        if ($Number -eq 0) {
            if ($DryRun -and $hasGit) {
                $Number = Get-NextBranchNumber -SpecsDir $specsDir -SkipFetch
            } elseif ($DryRun) {
                $Number = (Get-HighestNumberFromSpecs -SpecsDir $specsDir) + 1
            } elseif ($hasGit) {
                $Number = Get-NextBranchNumber -SpecsDir $specsDir
            } else {
                $Number = (Get-HighestNumberFromSpecs -SpecsDir $specsDir) + 1
            }
        }

        $featureNum = ('{0:000}' -f $Number)
        $branchName = "$featureNum-$branchSuffix"
    }
}

$maxBranchLength = 244
if ($branchName.Length -gt $maxBranchLength) {
    $prefixLength = $featureNum.Length + 1
    $maxSuffixLength = $maxBranchLength - $prefixLength

    $truncatedSuffix = $branchSuffix.Substring(0, [Math]::Min($branchSuffix.Length, $maxSuffixLength))
    $truncatedSuffix = $truncatedSuffix -replace '-$', ''

    $originalBranchName = $branchName
    $branchName = "$featureNum-$truncatedSuffix"

    Write-Warning "[specify] Branch name exceeded GitHub's 244-byte limit"
    Write-Warning "[specify] Original: $originalBranchName ($($originalBranchName.Length) bytes)"
    Write-Warning "[specify] Truncated to: $branchName ($($branchName.Length) bytes)"
}

if (-not $DryRun) {
    if ($hasGit) {
        $branchCreated = $false
        $branchCreateError = ''
        try {
            $branchCreateError = git checkout -q -b $branchName 2>&1 | Out-String
            if ($LASTEXITCODE -eq 0) {
                $branchCreated = $true
            }
        } catch {
            $branchCreateError = $_.Exception.Message
        }

        if (-not $branchCreated) {
            $currentBranch = ''
            try { $currentBranch = (git rev-parse --abbrev-ref HEAD 2>$null).Trim() } catch {}
            $existingBranch = git branch --list $branchName 2>$null
            if ($existingBranch) {
                if ($AllowExistingBranch) {
                    if ($currentBranch -eq $branchName) {
                        # Already on the target branch
                    } else {
                        $switchBranchError = git checkout -q $branchName 2>&1 | Out-String
                        if ($LASTEXITCODE -ne 0) {
                            if ($switchBranchError) {
                                Write-Error "Error: Branch '$branchName' exists but could not be checked out.`n$($switchBranchError.Trim())"
                            } else {
                                Write-Error "Error: Branch '$branchName' exists but could not be checked out. Resolve any uncommitted changes or conflicts and try again."
                            }
                            exit 1
                        }
                    }
                } elseif ($Timestamp) {
                    Write-Error "Error: Branch '$branchName' already exists. Rerun to get a new timestamp or use a different -ShortName."
                    exit 1
                } else {
                    Write-Error "Error: Branch '$branchName' already exists. Please use a different feature name or specify a different number with -Number."
                    exit 1
                }
            } else {
                if ($branchCreateError) {
                    Write-Error "Error: Failed to create git branch '$branchName'.`n$($branchCreateError.Trim())"
                } else {
                    Write-Error "Error: Failed to create git branch '$branchName'. Please check your git configuration and try again."
                }
                exit 1
            }
        }
    } else {
        if ($Json) {
            [Console]::Error.WriteLine("[specify] Warning: Git repository not detected; skipped branch creation for $branchName")
        } else {
            Write-Warning "[specify] Warning: Git repository not detected; skipped branch creation for $branchName"
        }
    }

    $env:SPECIFY_FEATURE = $branchName
}

if ($Json) {
    $obj = [PSCustomObject]@{
        BRANCH_NAME = $branchName
        FEATURE_NUM = $featureNum
        HAS_GIT = $hasGit
    }
    if ($DryRun) {
        $obj | Add-Member -NotePropertyName 'DRY_RUN' -NotePropertyValue $true
    }
    $obj | ConvertTo-Json -Compress
} else {
    Write-Output "BRANCH_NAME: $branchName"
    Write-Output "FEATURE_NUM: $featureNum"
    Write-Output "HAS_GIT: $hasGit"
    if (-not $DryRun) {
        Write-Output "SPECIFY_FEATURE environment variable set to: $branchName"
    }
}
````

## File: .specify/extensions/git/scripts/powershell/git-common.ps1
````powershell
#!/usr/bin/env pwsh
# Git-specific common functions for the git extension.
# Extracted from scripts/powershell/common.ps1 -- contains only git-specific
# branch validation and detection logic.

function Test-HasGit {
    param([string]$RepoRoot = (Get-Location))
    try {
        if (-not (Test-Path (Join-Path $RepoRoot '.git'))) { return $false }
        if (-not (Get-Command git -ErrorAction SilentlyContinue)) { return $false }
        git -C $RepoRoot rev-parse --is-inside-work-tree 2>$null | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Get-SpecKitEffectiveBranchName {
    param([string]$Branch)
    if ($Branch -match '^([^/]+)/([^/]+)$') {
        return $Matches[2]
    }
    return $Branch
}

function Test-FeatureBranch {
    param(
        [string]$Branch,
        [bool]$HasGit = $true
    )

    # For non-git repos, we can't enforce branch naming but still provide output
    if (-not $HasGit) {
        Write-Warning "[specify] Warning: Git repository not detected; skipped branch validation"
        return $true
    }

    $raw = $Branch
    $Branch = Get-SpecKitEffectiveBranchName $raw

    # Accept sequential prefix (3+ digits) but exclude malformed timestamps
    # Malformed: 7-or-8 digit date + 6-digit time with no trailing slug (e.g. "2026031-143022" or "20260319-143022")
    $hasMalformedTimestamp = ($Branch -match '^[0-9]{7}-[0-9]{6}-') -or ($Branch -match '^(?:\d{7}|\d{8})-\d{6}$')
    $isSequential = ($Branch -match '^[0-9]{3,}-') -and (-not $hasMalformedTimestamp)
    if (-not $isSequential -and $Branch -notmatch '^\d{8}-\d{6}-') {
        [Console]::Error.WriteLine("ERROR: Not on a feature branch. Current branch: $raw")
        [Console]::Error.WriteLine("Feature branches should be named like: 001-feature-name, 1234-feature-name, or 20260319-143022-feature-name")
        return $false
    }
    return $true
}
````

## File: .specify/extensions/git/scripts/powershell/initialize-repo.ps1
````powershell
#!/usr/bin/env pwsh
# Git extension: initialize-repo.ps1
# Initialize a Git repository with an initial commit.
# Customizable -- replace this script to add .gitignore templates,
# default branch config, git-flow, LFS, signing, etc.
$ErrorActionPreference = 'Stop'

# Find project root
function Find-ProjectRoot {
    param([string]$StartDir)
    $current = Resolve-Path $StartDir
    while ($true) {
        foreach ($marker in @('.specify', '.git')) {
            if (Test-Path (Join-Path $current $marker)) {
                return $current
            }
        }
        $parent = Split-Path $current -Parent
        if ($parent -eq $current) { return $null }
        $current = $parent
    }
}

$repoRoot = Find-ProjectRoot -StartDir $PSScriptRoot
if (-not $repoRoot) { $repoRoot = Get-Location }
Set-Location $repoRoot

# Read commit message from extension config, fall back to default
$commitMsg = "[Spec Kit] Initial commit"
$configFile = Join-Path $repoRoot ".specify/extensions/git/git-config.yml"
if (Test-Path $configFile) {
    foreach ($line in Get-Content $configFile) {
        if ($line -match '^init_commit_message:\s*(.+)$') {
            $val = $matches[1].Trim() -replace '^["'']' -replace '["'']$'
            if ($val) { $commitMsg = $val }
            break
        }
    }
}

# Check if git is available
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Warning "[specify] Warning: Git not found; skipped repository initialization"
    exit 0
}

# Check if already a git repo
try {
    git rev-parse --is-inside-work-tree 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Warning "[specify] Git repository already initialized; skipping"
        exit 0
    }
} catch { }

# Initialize
try {
    $out = git init -q 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "git init failed: $out" }
    $out = git add . 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "git add failed: $out" }
    $out = git commit --allow-empty -q -m $commitMsg 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw "git commit failed: $out" }
} catch {
    Write-Warning "[specify] Error: $_"
    exit 1
}

Write-Host "[OK] Git repository initialized"
````

## File: .specify/extensions/git/config-template.yml
````yaml
# Git Branching Workflow Extension Configuration
# Copied to .specify/extensions/git/git-config.yml on install

# Branch numbering strategy: "sequential" (001, 002, ...) or "timestamp" (YYYYMMDD-HHMMSS)
branch_numbering: sequential

# Commit message used by `git commit` during repository initialization
init_commit_message: "[Spec Kit] Initial commit"

# Auto-commit before/after core commands.
# Set "default" to enable for all commands, then override per-command.
# Each key can be true/false. Message is customizable per-command.
auto_commit:
  default: false
  before_clarify:
    enabled: false
    message: "[Spec Kit] Save progress before clarification"
  before_plan:
    enabled: false
    message: "[Spec Kit] Save progress before planning"
  before_tasks:
    enabled: false
    message: "[Spec Kit] Save progress before task generation"
  before_implement:
    enabled: false
    message: "[Spec Kit] Save progress before implementation"
  before_checklist:
    enabled: false
    message: "[Spec Kit] Save progress before checklist"
  before_analyze:
    enabled: false
    message: "[Spec Kit] Save progress before analysis"
  before_taskstoissues:
    enabled: false
    message: "[Spec Kit] Save progress before issue sync"
  after_constitution:
    enabled: false
    message: "[Spec Kit] Add project constitution"
  after_specify:
    enabled: false
    message: "[Spec Kit] Add specification"
  after_clarify:
    enabled: false
    message: "[Spec Kit] Clarify specification"
  after_plan:
    enabled: false
    message: "[Spec Kit] Add implementation plan"
  after_tasks:
    enabled: false
    message: "[Spec Kit] Add tasks"
  after_implement:
    enabled: false
    message: "[Spec Kit] Implementation progress"
  after_checklist:
    enabled: false
    message: "[Spec Kit] Add checklist"
  after_analyze:
    enabled: false
    message: "[Spec Kit] Add analysis report"
  after_taskstoissues:
    enabled: false
    message: "[Spec Kit] Sync tasks to issues"
````

## File: .specify/extensions/git/extension.yml
````yaml
schema_version: "1.0"

extension:
  id: git
  name: "Git Branching Workflow"
  version: "1.0.0"
  description: "Feature branch creation, numbering (sequential/timestamp), validation, and Git remote detection"
  author: spec-kit-core
  repository: https://github.com/github/spec-kit
  license: MIT

requires:
  speckit_version: ">=0.2.0"
  tools:
    - name: git
      required: false

provides:
  commands:
    - name: speckit.git.feature
      file: commands/speckit.git.feature.md
      description: "Create a feature branch with sequential or timestamp numbering"
    - name: speckit.git.validate
      file: commands/speckit.git.validate.md
      description: "Validate current branch follows feature branch naming conventions"
    - name: speckit.git.remote
      file: commands/speckit.git.remote.md
      description: "Detect Git remote URL for GitHub integration"
    - name: speckit.git.initialize
      file: commands/speckit.git.initialize.md
      description: "Initialize a Git repository with an initial commit"
    - name: speckit.git.commit
      file: commands/speckit.git.commit.md
      description: "Auto-commit changes after a Spec Kit command completes"

  config:
    - name: "git-config.yml"
      template: "config-template.yml"
      description: "Git branching configuration"
      required: false

hooks:
  before_constitution:
    command: speckit.git.initialize
    optional: false
    description: "Initialize Git repository before constitution setup"
  before_specify:
    command: speckit.git.feature
    optional: false
    description: "Create feature branch before specification"
  before_clarify:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before clarification?"
    description: "Auto-commit before spec clarification"
  before_plan:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before planning?"
    description: "Auto-commit before implementation planning"
  before_tasks:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before task generation?"
    description: "Auto-commit before task generation"
  before_implement:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before implementation?"
    description: "Auto-commit before implementation"
  before_checklist:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before checklist?"
    description: "Auto-commit before checklist generation"
  before_analyze:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before analysis?"
    description: "Auto-commit before analysis"
  before_taskstoissues:
    command: speckit.git.commit
    optional: true
    prompt: "Commit outstanding changes before issue sync?"
    description: "Auto-commit before tasks-to-issues conversion"
  after_constitution:
    command: speckit.git.commit
    optional: true
    prompt: "Commit constitution changes?"
    description: "Auto-commit after constitution update"
  after_specify:
    command: speckit.git.commit
    optional: true
    prompt: "Commit specification changes?"
    description: "Auto-commit after specification"
  after_clarify:
    command: speckit.git.commit
    optional: true
    prompt: "Commit clarification changes?"
    description: "Auto-commit after spec clarification"
  after_plan:
    command: speckit.git.commit
    optional: true
    prompt: "Commit plan changes?"
    description: "Auto-commit after implementation planning"
  after_tasks:
    command: speckit.git.commit
    optional: true
    prompt: "Commit task changes?"
    description: "Auto-commit after task generation"
  after_implement:
    command: speckit.git.commit
    optional: true
    prompt: "Commit implementation changes?"
    description: "Auto-commit after implementation"
  after_checklist:
    command: speckit.git.commit
    optional: true
    prompt: "Commit checklist changes?"
    description: "Auto-commit after checklist generation"
  after_analyze:
    command: speckit.git.commit
    optional: true
    prompt: "Commit analysis results?"
    description: "Auto-commit after analysis"
  after_taskstoissues:
    command: speckit.git.commit
    optional: true
    prompt: "Commit after syncing issues?"
    description: "Auto-commit after tasks-to-issues conversion"

tags:
  - "git"
  - "branching"
  - "workflow"

config:
  defaults:
    branch_numbering: sequential
    init_commit_message: "[Spec Kit] Initial commit"
````

## File: .specify/extensions/git/git-config.yml
````yaml
# Git Branching Workflow Extension Configuration
# Copied to .specify/extensions/git/git-config.yml on install

# Branch numbering strategy: "sequential" (001, 002, ...) or "timestamp" (YYYYMMDD-HHMMSS)
branch_numbering: sequential

# Commit message used by `git commit` during repository initialization
init_commit_message: "[Spec Kit] Initial commit"

# Auto-commit before/after core commands.
# Set "default" to enable for all commands, then override per-command.
# Each key can be true/false. Message is customizable per-command.
auto_commit:
  default: false
  before_clarify:
    enabled: false
    message: "[Spec Kit] Save progress before clarification"
  before_plan:
    enabled: false
    message: "[Spec Kit] Save progress before planning"
  before_tasks:
    enabled: false
    message: "[Spec Kit] Save progress before task generation"
  before_implement:
    enabled: false
    message: "[Spec Kit] Save progress before implementation"
  before_checklist:
    enabled: false
    message: "[Spec Kit] Save progress before checklist"
  before_analyze:
    enabled: false
    message: "[Spec Kit] Save progress before analysis"
  before_taskstoissues:
    enabled: false
    message: "[Spec Kit] Save progress before issue sync"
  after_constitution:
    enabled: false
    message: "[Spec Kit] Add project constitution"
  after_specify:
    enabled: false
    message: "[Spec Kit] Add specification"
  after_clarify:
    enabled: false
    message: "[Spec Kit] Clarify specification"
  after_plan:
    enabled: false
    message: "[Spec Kit] Add implementation plan"
  after_tasks:
    enabled: false
    message: "[Spec Kit] Add tasks"
  after_implement:
    enabled: false
    message: "[Spec Kit] Implementation progress"
  after_checklist:
    enabled: false
    message: "[Spec Kit] Add checklist"
  after_analyze:
    enabled: false
    message: "[Spec Kit] Add analysis report"
  after_taskstoissues:
    enabled: false
    message: "[Spec Kit] Sync tasks to issues"
````

## File: .specify/extensions/git/README.md
````markdown
# Git Branching Workflow Extension

Git repository initialization, feature branch creation, numbering (sequential/timestamp), validation, remote detection, and auto-commit for Spec Kit.

## Overview

This extension provides Git operations as an optional, self-contained module. It manages:

- **Repository initialization** with configurable commit messages
- **Feature branch creation** with sequential (`001-feature-name`) or timestamp (`20260319-143022-feature-name`) numbering
- **Branch validation** to ensure branches follow naming conventions
- **Git remote detection** for GitHub integration (e.g., issue creation)
- **Auto-commit** after core commands (configurable per-command with custom messages)

## Commands

| Command | Description |
|---------|-------------|
| `speckit.git.initialize` | Initialize a Git repository with a configurable commit message |
| `speckit.git.feature` | Create a feature branch with sequential or timestamp numbering |
| `speckit.git.validate` | Validate current branch follows feature branch naming conventions |
| `speckit.git.remote` | Detect Git remote URL for GitHub integration |
| `speckit.git.commit` | Auto-commit changes (configurable per-command enable/disable and messages) |

## Hooks

| Event | Command | Optional | Description |
|-------|---------|----------|-------------|
| `before_constitution` | `speckit.git.initialize` | No | Init git repo before constitution |
| `before_specify` | `speckit.git.feature` | No | Create feature branch before specification |
| `before_clarify` | `speckit.git.commit` | Yes | Commit outstanding changes before clarification |
| `before_plan` | `speckit.git.commit` | Yes | Commit outstanding changes before planning |
| `before_tasks` | `speckit.git.commit` | Yes | Commit outstanding changes before task generation |
| `before_implement` | `speckit.git.commit` | Yes | Commit outstanding changes before implementation |
| `before_checklist` | `speckit.git.commit` | Yes | Commit outstanding changes before checklist |
| `before_analyze` | `speckit.git.commit` | Yes | Commit outstanding changes before analysis |
| `before_taskstoissues` | `speckit.git.commit` | Yes | Commit outstanding changes before issue sync |
| `after_constitution` | `speckit.git.commit` | Yes | Auto-commit after constitution update |
| `after_specify` | `speckit.git.commit` | Yes | Auto-commit after specification |
| `after_clarify` | `speckit.git.commit` | Yes | Auto-commit after clarification |
| `after_plan` | `speckit.git.commit` | Yes | Auto-commit after planning |
| `after_tasks` | `speckit.git.commit` | Yes | Auto-commit after task generation |
| `after_implement` | `speckit.git.commit` | Yes | Auto-commit after implementation |
| `after_checklist` | `speckit.git.commit` | Yes | Auto-commit after checklist |
| `after_analyze` | `speckit.git.commit` | Yes | Auto-commit after analysis |
| `after_taskstoissues` | `speckit.git.commit` | Yes | Auto-commit after issue sync |

## Configuration

Configuration is stored in `.specify/extensions/git/git-config.yml`:

```yaml
# Branch numbering strategy: "sequential" or "timestamp"
branch_numbering: sequential

# Custom commit message for git init
init_commit_message: "[Spec Kit] Initial commit"

# Auto-commit per command (all disabled by default)
# Example: enable auto-commit after specify
auto_commit:
  default: false
  after_specify:
    enabled: true
    message: "[Spec Kit] Add specification"
```

## Installation

```bash
# Install the bundled git extension (no network required)
specify extension add git
```

## Disabling

```bash
# Disable the git extension (spec creation continues without branching)
specify extension disable git

# Re-enable it
specify extension enable git
```

## Graceful Degradation

When Git is not installed or the directory is not a Git repository:
- Spec directories are still created under `specs/`
- Branch creation is skipped with a warning
- Branch validation is skipped with a warning
- Remote detection returns empty results

## Scripts

The extension bundles cross-platform scripts:

- `scripts/bash/create-new-feature.sh` — Bash implementation
- `scripts/bash/git-common.sh` — Shared Git utilities (Bash)
- `scripts/powershell/create-new-feature.ps1` — PowerShell implementation
- `scripts/powershell/git-common.ps1` — Shared Git utilities (PowerShell)
````

## File: .specify/extensions/.registry
````
{
  "schema_version": "1.0",
  "extensions": {
    "git": {
      "version": "1.0.0",
      "source": "local",
      "manifest_hash": "sha256:9731aa8143a72fbebfdb440f155038ab42642517c2b2bdbbf67c8fdbe076ed79",
      "enabled": true,
      "priority": 10,
      "registered_commands": {
        "claude": [
          "speckit.git.feature",
          "speckit.git.validate",
          "speckit.git.remote",
          "speckit.git.initialize",
          "speckit.git.commit"
        ],
        "hermes": [
          "speckit.git.feature",
          "speckit.git.validate",
          "speckit.git.remote",
          "speckit.git.initialize",
          "speckit.git.commit"
        ]
      },
      "registered_skills": [],
      "installed_at": "2026-06-08T12:53:40.102805+00:00"
    },
    "agent-context": {
      "version": "1.0.0",
      "source": "local",
      "manifest_hash": "sha256:9a1dc02d2d0139bb03860392ecacef79183be2c442feda2f9ccaa4e5907b1e47",
      "enabled": true,
      "priority": 10,
      "registered_commands": {
        "claude": [
          "speckit.agent-context.update"
        ],
        "hermes": [
          "speckit.agent-context.update"
        ]
      },
      "registered_skills": [],
      "installed_at": "2026-06-08T12:53:40.252074+00:00"
    }
  }
}
````

## File: .specify/integrations/claude.manifest.json
````json
{
  "integration": "claude",
  "version": "0.9.6.dev0",
  "installed_at": "2026-06-08T12:53:39.911537+00:00",
  "files": {
    ".claude/skills/speckit-analyze/SKILL.md": "2eef0fbff6cad15c9d4714d8986192387811c971a82a1135ab0404f3db0c5e90",
    ".claude/skills/speckit-clarify/SKILL.md": "eb8907c57e9af2c54952370a45e3fb66cb21a64dc7b3d361615bab914c13becf",
    ".claude/skills/speckit-constitution/SKILL.md": "c1a044aba243ca6aff627fb5e4404feb6f1108d4f7dd174631bee3ae477d6c15",
    ".claude/skills/speckit-implement/SKILL.md": "042a0415ce60a5b66adf039da431d9a98cb4897ff330635e0bab0becbbaf3cd2",
    ".claude/skills/speckit-plan/SKILL.md": "fd0e312109109d09d6b691d232925b54df11681e79e1dc333ad49b210d5efb00",
    ".claude/skills/speckit-checklist/SKILL.md": "b05086a11d4b98dcb85822e8a468ef30b8353f132b6dac1359080b93833c4666",
    ".claude/skills/speckit-specify/SKILL.md": "bafe529c22cb971cd2537ca6c5381ba100de0f91f439c62941a2c541fa067f7e",
    ".claude/skills/speckit-tasks/SKILL.md": "023b1c75a62dc6fd8bff67855ebb82ec54a8104e727571aa72200c8afcc3f99b",
    ".claude/skills/speckit-taskstoissues/SKILL.md": "70c78b96ab0609fbeb5ac7333eafaf3a98da947cf996642ba575da3408a55f9b"
  }
}
````

## File: .specify/integrations/speckit.manifest.json
````json
{
  "integration": "speckit",
  "version": "0.9.6.dev0",
  "installed_at": "2026-06-08T12:53:39.948945+00:00",
  "files": {
    ".specify/scripts/bash/create-new-feature.sh": "bcf4964ca0c6c78717bb42d9e66b8c7e5ee82779cd96afc5aa7b08b75abe5790",
    ".specify/scripts/bash/setup-plan.sh": "b23cca3d769a217ab812a6059adb549622471f6893af234cf98ca2019ac4e1a1",
    ".specify/scripts/bash/check-prerequisites.sh": "f4541a00257f035aa55a9fede6d964e51e6851c3dc2f81d0a6f367db18944765",
    ".specify/scripts/bash/common.sh": "1b52fdc114424b83784d59477256e1854c23ee3135273625904eb0231cc0c37e",
    ".specify/scripts/bash/setup-tasks.sh": "7aeee15192a5ab3ba9ff3c3ae450d9994043bf0493c1eabc840da72a9742fc87",
    ".specify/templates/constitution-template.md": "ce7549540fa45543cca797a150201d868e64495fdff39dc38246fb17bd4024b3",
    ".specify/templates/checklist-template.md": "c37695297e5d3153d64f82c21223509940b13932046c7961c42d1d669516130c",
    ".specify/templates/tasks-template.md": "fc29a233f6f5a27ca31f1aa46b596af6500c627441c6e62b2bc4a1d721525842",
    ".specify/templates/plan-template.md": "cc7f7979cf8d8836ec26492785affd80791d3422a2b745062ec695be8c985ef7",
    ".specify/templates/spec-template.md": "3945437fc35cd30a5b2bf7beea680337c3516826d3efa5a6b92c4a7eca1ba28e"
  }
}
````

## File: .specify/memory/constitution.md
````markdown
# Mundial 2026 Constitution
## Proyecto: Web informativa de valor para apostadores chilenos

Sitio web efímero. Vive exactamente 39 días (11 jun – 19 jul 2026).
Motor base: flifli (odds_analyzer, surebet, nlp_parser, db_manager) adaptado al Mundial.
El producto NO hace apuestas — entrega INFORMACIÓN DE VALOR para que el apostador
decida en su propia casa de apuestas.

---

## I. Principios Core (NO NEGOCIABLES)

### I. Información de Valor Primero
El único producto es la información. Nada de ejecutar apuestas, nada de redirigir
a casas de apuestas con afiliados ocultos. El apostador chileno recibe los datos
y decide. La credibilidad es el activo.

### II. Motor flifli — No Reinventar
El motor de análisis de flifli se reutiliza sin reescribir:
- odds_analyzer.py → cuotas, no-vig, value bets, surebets, Kelly
- surebet.py → detección de arbitraje
- db_manager.py → caché SQLite
Modificaciones: solo cambiar rutas hardcodeadas (/root/flifli → /home/administrator/projects/flifli),
agregar soccer_fifa_world_cup a LIGAS_POR_DEPORTE, y ajustar regiones de The Odds API.

### III. Jerarquía Sin Conflictos
- Hermes es el ÚNICO orquestador. Ningún agente coordina a otro.
- Los agentes NUNCA se llaman entre sí. Se comunican via SQLite compartido.
- Un dueño por dominio: cada agente escribe solo su parte del caché.
- Cron escalonado: los agentes no golpean APIs simultáneamente.

### IV. Chile Primero
- Idioma: español chileno (no castellano neutro — "la raja", "bacán", etc. donde corresponda)
- Cobro: Flow.cl para suscripciones recurrentes (fase 3), sin Stripe
- Móvil primero: el 90% del público chileno llega desde el celular
- Zona horaria: America/Santiago en todos los horarios de partidos
- Aviso 18+ y juego responsable: presente en TODAS las páginas, sin excepción

### V. Efímero y Escalable
El proyecto vive 39 días. No hay mantenimiento post-torneo.
Las decisiones técnicas priorizan velocidad y costo sobre elegancia:
- SQLite sobre Postgres (suficiente para el volumen)
- HTML/JS estático sobre frameworks pesados
- Free tiers de APIs sobre planes de pago
Cada fase financia la siguiente. El plan gratis construye la audiencia;
los octavos de final monetizan.

### VI. Klement como Gancho Editorial (No como Motor)
Joachim Klement predijo correctamente Alemania 2014, Francia 2018 y Argentina 2022.
Su predicción 2026: Países Bajos. Se usa como CONTENIDO EDITORIAL (enlace a fuentes
públicas, bien atribuido, sin republicar su paywall). No es el motor de análisis —
es el anzuelo que hace el sitio compartible. El motor son los datos de flifli.

---

## Contexto Técnico

- **VPS**: wolf-1 — Ubuntu 24 LTS — 4 cores / 8GB / 140GB
- **Orquestador**: Hermes v0.16+ con DeepSeek V4 Pro
- **Backend**: FastAPI (reusa estructura de flifli/dashboard/main.py)
- **Frontend**: HTML/CSS/JS responsive, mobile-first, fondo oscuro #0a0a0f
- **Base de datos**: SQLite — dashboard.db (caché + historial)
- **Python**: 3.12+ con venv en ~/projects/flifli/dashboard/.venv
- **Bot FAQ**: Groq API (gratuita) — responde preguntas sobre la página
- **Sync**: rsync via `sync-proyecto flifli` desde Omarchy

---

## APIs y Límites

| API | Uso | Tier | Límite |
|-----|-----|------|--------|
| The Odds API (x4 keys) | Cuotas, surebets | Gratis | 2.000 req/mes totales |
| API-Football | Planteles, DT, forma | Gratis | 100 req/día |
| football-data.org | Fixtures, calendario | Gratis | 10 req/min |
| OpenWeather | Clima por estadio | Gratis | 1.000 req/día |
| Groq | Bot FAQ | Gratis | generous free tier |

Regla crítica: el caché TTL mínimo es 30 minutos para The Odds API.
Solicitar SOLO región "eu" (trae Pinnacle + casas europeas, conserva créditos).

---

## Deporte Target

```python
# Agregar a LIGAS_POR_DEPORTE en odds_analyzer.py
"mundial": ["soccer_fifa_world_cup"]
```

---

## Los Agentes (MVP primero, luego escalar)

### MVP (Fase 1 — antes del 11 jun):
- **odds-agent**: reusa flifli. Cron cada 30 min. Escribe a caché.
- **match-data-agent**: plantel, DT, forma reciente, estadio. API-Football. Cron cada 6h.
- **content-agent**: previas de partidos en chileno + sección Klement. DeepSeek. Cron diario.

### Fase 2 (durante grupos):
- **context-agent**: clima + altura por estadio. OpenWeather.
- **live-scores-agent**: marcadores en tiempo real.
- **marketing-agent**: genera posts IG/Telegram/TikTok.
- **admin-agent**: healthchecks, alerta si caché vence.

---

## Los Tres Planes (tiering)

| Plan | Precio | Contenido |
|------|--------|-----------|
| Gratis | $0 | Calendario, cuotas promedio, previas básicas, bot FAQ |
| Intermedio | $9.900 CLP/mes | Best odds comparados, over/under, probabilidades no-vig |
| Pro/Plus | $19.900 CLP/mes | Value bets (EV+), surebets, Kelly staking, línea Pinnacle |

Estrategia: lanzar todo gratis hasta octavos (28 jun). Convertir con lista capturada.

---

## Rutas Corregidas (flifli → Mundial)

Cambiar en db_manager.py:
```python
# ANTES:
DB_HISTORIAL = "/root/flifli/dashboard/data/dashboard.db"
# DESPUÉS:
DB_HISTORIAL = "/home/administrator/projects/flifli/dashboard/data/dashboard.db"
```

---

## Governance

Esta constitution es la fuente de verdad del proyecto.
Supera cualquier instrucción ad-hoc dada en chat.
Hermes debe leer este archivo antes de trabajar en el proyecto.
El proyecto se apaga el 19 de julio de 2026. No hay mantenimiento post-torneo.

---

## Features Pendientes (en orden de prioridad)

### 1. Reseña Experta por Partido (content-agent)
- Motor: Groq API (GROQ_API_KEY en .env), modelo llama-3.3-70b-versatile
- Input: datos de analizar_partido() — probabilidades no-vig, value bets, surebets, mejor cuota por casa
- Output: 2-3 párrafos en español chileno explicando por qué las métricas favorecen a X equipo
- Se cachea en SQLite (campo resena_experta en tabla partidos_cache), se regenera 1x/día
- Archivo: engine/content_agent.py

### 2. Estadio + Clima + Altura
- API-Football: nombre estadio, ciudad, capacidad
- OpenWeather: temperatura, lluvia, viento en tiempo real por ciudad
- Altura: tabla estática de los 16 estadios del Mundial 2026
- Archivo: engine/match_data_agent.py

### 3. Gráficos Estadísticos
- Comparador de cuotas por casa (barras horizontales, Chart.js)
- Head-to-head histórico (API-Football)
- Forma reciente últimos 5 partidos por equipo (API-Football)
- Se integra en el card expandible de cada partido
````

## File: .specify/scripts/bash/check-prerequisites.sh
````bash
#!/usr/bin/env bash

# Consolidated prerequisite checking script
#
# This script provides unified prerequisite checking for Spec-Driven Development workflow.
# It replaces the functionality previously spread across multiple scripts.
#
# Usage: ./check-prerequisites.sh [OPTIONS]
#
# OPTIONS:
#   --json              Output in JSON format
#   --require-tasks     Require tasks.md to exist (for implementation phase)
#   --include-tasks     Include tasks.md in AVAILABLE_DOCS list
#   --paths-only        Only output path variables (no validation)
#   --help, -h          Show help message
#
# OUTPUTS:
#   JSON mode: {"FEATURE_DIR":"...", "AVAILABLE_DOCS":["..."]}
#   Text mode: FEATURE_DIR:... \n AVAILABLE_DOCS: \n ✓/✗ file.md
#   Paths only: REPO_ROOT: ... \n BRANCH: ... \n FEATURE_DIR: ... etc.

set -e

# Parse command line arguments
JSON_MODE=false
REQUIRE_TASKS=false
INCLUDE_TASKS=false
PATHS_ONLY=false

for arg in "$@"; do
    case "$arg" in
        --json)
            JSON_MODE=true
            ;;
        --require-tasks)
            REQUIRE_TASKS=true
            ;;
        --include-tasks)
            INCLUDE_TASKS=true
            ;;
        --paths-only)
            PATHS_ONLY=true
            ;;
        --help|-h)
            cat << 'EOF'
Usage: check-prerequisites.sh [OPTIONS]

Consolidated prerequisite checking for Spec-Driven Development workflow.

OPTIONS:
  --json              Output in JSON format
  --require-tasks     Require tasks.md to exist (for implementation phase)
  --include-tasks     Include tasks.md in AVAILABLE_DOCS list
  --paths-only        Only output path variables (no prerequisite validation)
  --help, -h          Show this help message

EXAMPLES:
  # Check task prerequisites (plan.md required)
  ./check-prerequisites.sh --json
  
  # Check implementation prerequisites (plan.md + tasks.md required)
  ./check-prerequisites.sh --json --require-tasks --include-tasks
  
  # Get feature paths only (no validation)
  ./check-prerequisites.sh --paths-only
  
EOF
            exit 0
            ;;
        *)
            echo "ERROR: Unknown option '$arg'. Use --help for usage information." >&2
            exit 1
            ;;
    esac
done

# Source common functions
SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

# Get feature paths
_paths_output=$(get_feature_paths) || { echo "ERROR: Failed to resolve feature paths" >&2; exit 1; }
eval "$_paths_output"
unset _paths_output

# If paths-only mode, output paths and exit (no validation)
if $PATHS_ONLY; then
    if $JSON_MODE; then
        # Minimal JSON paths payload (no validation performed)
        if has_jq; then
            jq -cn \
                --arg repo_root "$REPO_ROOT" \
                --arg branch "$CURRENT_BRANCH" \
                --arg feature_dir "$FEATURE_DIR" \
                --arg feature_spec "$FEATURE_SPEC" \
                --arg impl_plan "$IMPL_PLAN" \
                --arg tasks "$TASKS" \
                '{REPO_ROOT:$repo_root,BRANCH:$branch,FEATURE_DIR:$feature_dir,FEATURE_SPEC:$feature_spec,IMPL_PLAN:$impl_plan,TASKS:$tasks}'
        else
            printf '{"REPO_ROOT":"%s","BRANCH":"%s","FEATURE_DIR":"%s","FEATURE_SPEC":"%s","IMPL_PLAN":"%s","TASKS":"%s"}\n' \
                "$(json_escape "$REPO_ROOT")" "$(json_escape "$CURRENT_BRANCH")" "$(json_escape "$FEATURE_DIR")" "$(json_escape "$FEATURE_SPEC")" "$(json_escape "$IMPL_PLAN")" "$(json_escape "$TASKS")"
        fi
    else
        echo "REPO_ROOT: $REPO_ROOT"
        echo "BRANCH: $CURRENT_BRANCH"
        echo "FEATURE_DIR: $FEATURE_DIR"
        echo "FEATURE_SPEC: $FEATURE_SPEC"
        echo "IMPL_PLAN: $IMPL_PLAN"
        echo "TASKS: $TASKS"
    fi
    exit 0
fi

# Validate branch name
check_feature_branch "$CURRENT_BRANCH" "$HAS_GIT" || exit 1

# Validate required directories and files
if [[ ! -d "$FEATURE_DIR" ]]; then
    echo "ERROR: Feature directory not found: $FEATURE_DIR" >&2
    echo "Run /speckit-specify first to create the feature structure." >&2
    exit 1
fi

if [[ ! -f "$IMPL_PLAN" ]]; then
    echo "ERROR: plan.md not found in $FEATURE_DIR" >&2
    echo "Run /speckit-plan first to create the implementation plan." >&2
    exit 1
fi

# Check for tasks.md if required
if $REQUIRE_TASKS && [[ ! -f "$TASKS" ]]; then
    echo "ERROR: tasks.md not found in $FEATURE_DIR" >&2
    echo "Run /speckit-tasks first to create the task list." >&2
    exit 1
fi

# Build list of available documents
docs=()

# Always check these optional docs
[[ -f "$RESEARCH" ]] && docs+=("research.md")
[[ -f "$DATA_MODEL" ]] && docs+=("data-model.md")

# Check contracts directory (only if it exists and has files)
if [[ -d "$CONTRACTS_DIR" ]] && [[ -n "$(ls -A "$CONTRACTS_DIR" 2>/dev/null)" ]]; then
    docs+=("contracts/")
fi

[[ -f "$QUICKSTART" ]] && docs+=("quickstart.md")

# Include tasks.md if requested and it exists
if $INCLUDE_TASKS && [[ -f "$TASKS" ]]; then
    docs+=("tasks.md")
fi

# Output results
if $JSON_MODE; then
    # Build JSON array of documents
    if has_jq; then
        if [[ ${#docs[@]} -eq 0 ]]; then
            json_docs="[]"
        else
            json_docs=$(printf '%s\n' "${docs[@]}" | jq -R . | jq -s .)
        fi
        jq -cn \
            --arg feature_dir "$FEATURE_DIR" \
            --argjson docs "$json_docs" \
            '{FEATURE_DIR:$feature_dir,AVAILABLE_DOCS:$docs}'
    else
        if [[ ${#docs[@]} -eq 0 ]]; then
            json_docs="[]"
        else
            json_docs=$(for d in "${docs[@]}"; do printf '"%s",' "$(json_escape "$d")"; done)
            json_docs="[${json_docs%,}]"
        fi
        printf '{"FEATURE_DIR":"%s","AVAILABLE_DOCS":%s}\n' "$(json_escape "$FEATURE_DIR")" "$json_docs"
    fi
else
    # Text output
    echo "FEATURE_DIR:$FEATURE_DIR"
    echo "AVAILABLE_DOCS:"
    
    # Show status of each potential document
    check_file "$RESEARCH" "research.md"
    check_file "$DATA_MODEL" "data-model.md"
    check_dir "$CONTRACTS_DIR" "contracts/"
    check_file "$QUICKSTART" "quickstart.md"
    
    if $INCLUDE_TASKS; then
        check_file "$TASKS" "tasks.md"
    fi
fi
````

## File: .specify/scripts/bash/common.sh
````bash
#!/usr/bin/env bash
# Common functions and variables for all scripts

# Find repository root by searching upward for .specify directory
# This is the primary marker for spec-kit projects
find_specify_root() {
    local dir="${1:-$(pwd)}"
    # Normalize to absolute path to prevent infinite loop with relative paths
    # Use -- to handle paths starting with - (e.g., -P, -L)
    dir="$(cd -- "$dir" 2>/dev/null && pwd)" || return 1
    local prev_dir=""
    while true; do
        if [ -d "$dir/.specify" ]; then
            echo "$dir"
            return 0
        fi
        # Stop if we've reached filesystem root or dirname stops changing
        if [ "$dir" = "/" ] || [ "$dir" = "$prev_dir" ]; then
            break
        fi
        prev_dir="$dir"
        dir="$(dirname "$dir")"
    done
    return 1
}

# Get repository root, prioritizing .specify directory over git
# This prevents using a parent git repo when spec-kit is initialized in a subdirectory
get_repo_root() {
    # First, look for .specify directory (spec-kit's own marker)
    local specify_root
    if specify_root=$(find_specify_root); then
        echo "$specify_root"
        return
    fi

    # Fallback to git if no .specify found
    if git rev-parse --show-toplevel >/dev/null 2>&1; then
        git rev-parse --show-toplevel
        return
    fi

    # Final fallback to script location for non-git repos
    local script_dir="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    (cd "$script_dir/../../.." && pwd)
}

# Get current branch, with fallback for non-git repositories
get_current_branch() {
    # First check if SPECIFY_FEATURE environment variable is set
    if [[ -n "${SPECIFY_FEATURE:-}" ]]; then
        echo "$SPECIFY_FEATURE"
        return
    fi

    # Then check git if available at the spec-kit root (not parent)
    local repo_root=$(get_repo_root)
    if has_git; then
        git -C "$repo_root" rev-parse --abbrev-ref HEAD
        return
    fi

    # For non-git repos, try to find the latest feature directory
    local specs_dir="$repo_root/specs"

    if [[ -d "$specs_dir" ]]; then
        local latest_feature=""
        local highest=0
        local latest_timestamp=""

        for dir in "$specs_dir"/*; do
            if [[ -d "$dir" ]]; then
                local dirname=$(basename "$dir")
                if [[ "$dirname" =~ ^([0-9]{8}-[0-9]{6})- ]]; then
                    # Timestamp-based branch: compare lexicographically
                    local ts="${BASH_REMATCH[1]}"
                    if [[ "$ts" > "$latest_timestamp" ]]; then
                        latest_timestamp="$ts"
                        latest_feature=$dirname
                    fi
                elif [[ "$dirname" =~ ^([0-9]{3,})- ]]; then
                    local number=${BASH_REMATCH[1]}
                    number=$((10#$number))
                    if [[ "$number" -gt "$highest" ]]; then
                        highest=$number
                        # Only update if no timestamp branch found yet
                        if [[ -z "$latest_timestamp" ]]; then
                            latest_feature=$dirname
                        fi
                    fi
                fi
            fi
        done

        if [[ -n "$latest_feature" ]]; then
            echo "$latest_feature"
            return
        fi
    fi

    echo "main"  # Final fallback
}

# Check if we have git available at the spec-kit root level
# Returns true only if git is installed and the repo root is inside a git work tree
# Handles both regular repos (.git directory) and worktrees/submodules (.git file)
has_git() {
    # First check if git command is available (before calling get_repo_root which may use git)
    command -v git >/dev/null 2>&1 || return 1
    local repo_root=$(get_repo_root)
    # Check if .git exists (directory or file for worktrees/submodules)
    [ -e "$repo_root/.git" ] || return 1
    # Verify it's actually a valid git work tree
    git -C "$repo_root" rev-parse --is-inside-work-tree >/dev/null 2>&1
}

# Strip a single optional path segment (e.g. gitflow "feat/004-name" -> "004-name").
# Only when the full name is exactly two slash-free segments; otherwise returns the raw name.
spec_kit_effective_branch_name() {
    local raw="$1"
    if [[ "$raw" =~ ^([^/]+)/([^/]+)$ ]]; then
        printf '%s\n' "${BASH_REMATCH[2]}"
    else
        printf '%s\n' "$raw"
    fi
}

check_feature_branch() {
    local raw="$1"
    local has_git_repo="$2"

    # For non-git repos, we can't enforce branch naming but still provide output
    if [[ "$has_git_repo" != "true" ]]; then
        echo "[specify] Warning: Git repository not detected; skipped branch validation" >&2
        return 0
    fi

    local branch
    branch=$(spec_kit_effective_branch_name "$raw")

    # Accept sequential prefix (3+ digits) but exclude malformed timestamps
    # Malformed: 7-or-8 digit date + 6-digit time with no trailing slug (e.g. "2026031-143022" or "20260319-143022")
    local is_sequential=false
    if [[ "$branch" =~ ^[0-9]{3,}- ]] && [[ ! "$branch" =~ ^[0-9]{7}-[0-9]{6}- ]] && [[ ! "$branch" =~ ^[0-9]{7,8}-[0-9]{6}$ ]]; then
        is_sequential=true
    fi
    if [[ "$is_sequential" != "true" ]] && [[ ! "$branch" =~ ^[0-9]{8}-[0-9]{6}- ]]; then
        echo "ERROR: Not on a feature branch. Current branch: $raw" >&2
        echo "Feature branches should be named like: 001-feature-name, 1234-feature-name, or 20260319-143022-feature-name" >&2
        return 1
    fi

    return 0
}

# Safely read .specify/feature.json's "feature_directory" value.
# Prints the raw value (possibly relative) to stdout, or empty string if the file
# is missing, unparseable, or does not contain the key. Always returns 0 so callers
# under `set -e` cannot be aborted by parser failure.
# Parser order mirrors the historical get_feature_paths behavior: jq -> python3 -> grep/sed.
read_feature_json_feature_directory() {
    local repo_root="$1"
    local fj="$repo_root/.specify/feature.json"
    [[ -f "$fj" ]] || { printf '%s' ''; return 0; }

    local _fd=''
    if command -v jq >/dev/null 2>&1; then
        if ! _fd=$(jq -r '.feature_directory // empty' "$fj" 2>/dev/null); then
            _fd=''
        fi
    elif command -v python3 >/dev/null 2>&1; then
        # Use Python so pretty-printed/multi-line JSON still parses correctly.
        if ! _fd=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); v=d.get('feature_directory'); print(v if v else '')" "$fj" 2>/dev/null); then
            _fd=''
        fi
    else
        # Last-resort single-line grep/sed fallback. The `|| true` guards against
        # grep returning 1 (no match) aborting under `set -e` / `pipefail`.
        _fd=$( { grep -E '"feature_directory"[[:space:]]*:' "$fj" 2>/dev/null || true; } \
            | head -n 1 \
            | sed -E 's/^[^:]*:[[:space:]]*"([^"]*)".*$/\1/' )
    fi

    printf '%s' "$_fd"
    return 0
}

# Returns 0 when .specify/feature.json lists feature_directory that exists as a directory
# and matches the resolved active FEATURE_DIR (so /speckit-plan can skip git branch pattern checks).
# Delegates parsing to read_feature_json_feature_directory, which is safe under `set -e`.
feature_json_matches_feature_dir() {
    local repo_root="$1"
    local active_feature_dir="$2"

    local _fd
    _fd=$(read_feature_json_feature_directory "$repo_root")

    [[ -n "$_fd" ]] || return 1
    [[ "$_fd" != /* ]] && _fd="$repo_root/$_fd"
    [[ -d "$_fd" ]] || return 1

    local norm_json norm_active
    norm_json="$(cd -- "$_fd" 2>/dev/null && pwd -P)" || return 1
    norm_active="$(cd -- "$active_feature_dir" 2>/dev/null && pwd -P)" || return 1

    [[ "$norm_json" == "$norm_active" ]]
}

# Find feature directory by numeric prefix instead of exact branch match
# This allows multiple branches to work on the same spec (e.g., 004-fix-bug, 004-add-feature)
find_feature_dir_by_prefix() {
    local repo_root="$1"
    local branch_name
    branch_name=$(spec_kit_effective_branch_name "$2")
    local specs_dir="$repo_root/specs"

    # Extract prefix from branch (e.g., "004" from "004-whatever" or "20260319-143022" from timestamp branches)
    local prefix=""
    if [[ "$branch_name" =~ ^([0-9]{8}-[0-9]{6})- ]]; then
        prefix="${BASH_REMATCH[1]}"
    elif [[ "$branch_name" =~ ^([0-9]{3,})- ]]; then
        prefix="${BASH_REMATCH[1]}"
    else
        # If branch doesn't have a recognized prefix, fall back to exact match
        echo "$specs_dir/$branch_name"
        return
    fi

    # Search for directories in specs/ that start with this prefix
    local matches=()
    if [[ -d "$specs_dir" ]]; then
        for dir in "$specs_dir"/"$prefix"-*; do
            if [[ -d "$dir" ]]; then
                matches+=("$(basename "$dir")")
            fi
        done
    fi

    # Handle results
    if [[ ${#matches[@]} -eq 0 ]]; then
        # No match found - return the branch name path (will fail later with clear error)
        echo "$specs_dir/$branch_name"
    elif [[ ${#matches[@]} -eq 1 ]]; then
        # Exactly one match - perfect!
        echo "$specs_dir/${matches[0]}"
    else
        # Multiple matches - this shouldn't happen with proper naming convention
        echo "ERROR: Multiple spec directories found with prefix '$prefix': ${matches[*]}" >&2
        echo "Please ensure only one spec directory exists per prefix." >&2
        return 1
    fi
}

get_feature_paths() {
    local repo_root=$(get_repo_root)
    local current_branch=$(get_current_branch)
    local has_git_repo="false"

    if has_git; then
        has_git_repo="true"
    fi

    # Resolve feature directory.  Priority:
    #   1. SPECIFY_FEATURE_DIRECTORY env var (explicit override)
    #   2. .specify/feature.json "feature_directory" key (persisted by /speckit-specify)
    #   3. Branch-name-based prefix lookup (legacy fallback)
    local feature_dir
    if [[ -n "${SPECIFY_FEATURE_DIRECTORY:-}" ]]; then
        feature_dir="$SPECIFY_FEATURE_DIRECTORY"
        # Normalize relative paths to absolute under repo root
        [[ "$feature_dir" != /* ]] && feature_dir="$repo_root/$feature_dir"
    elif [[ -f "$repo_root/.specify/feature.json" ]]; then
        # Shared, set -e-safe parser: jq -> python3 -> grep/sed. Returns empty on
        # missing/unparseable/unset so we fall through to the branch-prefix lookup.
        local _fd
        _fd=$(read_feature_json_feature_directory "$repo_root")
        if [[ -n "$_fd" ]]; then
            feature_dir="$_fd"
            # Normalize relative paths to absolute under repo root
            [[ "$feature_dir" != /* ]] && feature_dir="$repo_root/$feature_dir"
        elif ! feature_dir=$(find_feature_dir_by_prefix "$repo_root" "$current_branch"); then
            echo "ERROR: Failed to resolve feature directory" >&2
            return 1
        fi
    elif ! feature_dir=$(find_feature_dir_by_prefix "$repo_root" "$current_branch"); then
        echo "ERROR: Failed to resolve feature directory" >&2
        return 1
    fi

    # Use printf '%q' to safely quote values, preventing shell injection
    # via crafted branch names or paths containing special characters
    printf 'REPO_ROOT=%q\n' "$repo_root"
    printf 'CURRENT_BRANCH=%q\n' "$current_branch"
    printf 'HAS_GIT=%q\n' "$has_git_repo"
    printf 'FEATURE_DIR=%q\n' "$feature_dir"
    printf 'FEATURE_SPEC=%q\n' "$feature_dir/spec.md"
    printf 'IMPL_PLAN=%q\n' "$feature_dir/plan.md"
    printf 'TASKS=%q\n' "$feature_dir/tasks.md"
    printf 'RESEARCH=%q\n' "$feature_dir/research.md"
    printf 'DATA_MODEL=%q\n' "$feature_dir/data-model.md"
    printf 'QUICKSTART=%q\n' "$feature_dir/quickstart.md"
    printf 'CONTRACTS_DIR=%q\n' "$feature_dir/contracts"
}

# Check if jq is available for safe JSON construction
has_jq() {
    command -v jq >/dev/null 2>&1
}

get_invoke_separator() {
    local repo_root="${1:-$(get_repo_root)}"
    if [[ "${_SPECIFY_INVOKE_SEPARATOR_CACHE_REPO_ROOT:-}" == "$repo_root" && -n "${_SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE:-}" ]]; then
        printf '%s\n' "$_SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE"
        return 0
    fi

    local integration_json="$repo_root/.specify/integration.json"
    local separator="."
    local parsed_with_jq=0

    if [[ -f "$integration_json" ]]; then
        if command -v jq >/dev/null 2>&1; then
            local jq_separator
            if jq_separator=$(jq -r '(.default_integration // .integration // "") as $k | if $k == "" then "." else (.integration_settings[$k].invoke_separator // ".") end' "$integration_json" 2>/dev/null); then
                parsed_with_jq=1
                case "$jq_separator" in
                    "."|"-") separator="$jq_separator" ;;
                esac
            fi
        fi

        if [[ "$parsed_with_jq" -eq 0 ]] && command -v python3 >/dev/null 2>&1; then
            if separator=$(python3 - "$integration_json" <<'PY' 2>/dev/null
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as fh:
        state = json.load(fh)
    key = state.get("default_integration") or state.get("integration") or ""
    settings = state.get("integration_settings")
    separator = "."
    if isinstance(key, str) and isinstance(settings, dict):
        entry = settings.get(key)
        if isinstance(entry, dict) and entry.get("invoke_separator") in {".", "-"}:
            separator = entry["invoke_separator"]
    print(separator)
except Exception:
    print(".")
PY
); then
                case "$separator" in
                    "."|"-") ;;
                    *) separator="." ;;
                esac
            else
                separator="."
            fi
        fi
    fi

    _SPECIFY_INVOKE_SEPARATOR_CACHE_REPO_ROOT="$repo_root"
    _SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE="$separator"
    printf '%s\n' "$separator"
}

format_speckit_command() {
    local command_name="$1"
    local repo_root="${2:-$(get_repo_root)}"
    local separator
    if [[ "${_SPECIFY_INVOKE_SEPARATOR_CACHE_REPO_ROOT:-}" == "$repo_root" && -n "${_SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE:-}" ]]; then
        separator="$_SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE"
    else
        separator=$(get_invoke_separator "$repo_root")
        _SPECIFY_INVOKE_SEPARATOR_CACHE_REPO_ROOT="$repo_root"
        _SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE="$separator"
    fi

    command_name="${command_name#/}"
    command_name="${command_name#speckit.}"
    command_name="${command_name#speckit-}"
    command_name="${command_name//./$separator}"

    printf '/speckit%s%s\n' "$separator" "$command_name"
}

# Escape a string for safe embedding in a JSON value (fallback when jq is unavailable).
# Handles backslash, double-quote, and JSON-required control character escapes (RFC 8259).
json_escape() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\t'/\\t}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\b'/\\b}"
    s="${s//$'\f'/\\f}"
    # Escape any remaining U+0001-U+001F control characters as \uXXXX.
    # (U+0000/NUL cannot appear in bash strings and is excluded.)
    # LC_ALL=C ensures ${#s} counts bytes and ${s:$i:1} yields single bytes,
    # so multi-byte UTF-8 sequences (first byte >= 0xC0) pass through intact.
    local LC_ALL=C
    local i char code
    for (( i=0; i<${#s}; i++ )); do
        char="${s:$i:1}"
        printf -v code '%d' "'$char" 2>/dev/null || code=256
        if (( code >= 1 && code <= 31 )); then
            printf '\\u%04x' "$code"
        else
            printf '%s' "$char"
        fi
    done
}

check_file() { [[ -f "$1" ]] && echo "  ✓ $2" || echo "  ✗ $2"; }
check_dir() { [[ -d "$1" && -n $(ls -A "$1" 2>/dev/null) ]] && echo "  ✓ $2" || echo "  ✗ $2"; }

# Resolve a template name to a file path using the priority stack:
#   1. .specify/templates/overrides/
#   2. .specify/presets/<preset-id>/templates/ (sorted by priority from .registry)
#   3. .specify/extensions/<ext-id>/templates/
#   4. .specify/templates/ (core)
resolve_template() {
    local template_name="$1"
    local repo_root="$2"
    local base="$repo_root/.specify/templates"

    # Priority 1: Project overrides
    local override="$base/overrides/${template_name}.md"
    [ -f "$override" ] && echo "$override" && return 0

    # Priority 2: Installed presets (sorted by priority from .registry)
    local presets_dir="$repo_root/.specify/presets"
    if [ -d "$presets_dir" ]; then
        local registry_file="$presets_dir/.registry"
        if [ -f "$registry_file" ] && command -v python3 >/dev/null 2>&1; then
            # Read preset IDs sorted by priority (lower number = higher precedence).
            # The python3 call is wrapped in an if-condition so that set -e does not
            # abort the function when python3 exits non-zero (e.g. invalid JSON).
            local sorted_presets=""
            if sorted_presets=$(SPECKIT_REGISTRY="$registry_file" python3 -c "
import json, sys, os
try:
    with open(os.environ['SPECKIT_REGISTRY']) as f:
        data = json.load(f)
    presets = data.get('presets', {})
    for pid, meta in sorted(presets.items(), key=lambda x: x[1].get('priority', 10) if isinstance(x[1], dict) else 10):
        if isinstance(meta, dict) and meta.get('enabled', True) is not False:
            print(pid)
except Exception:
    sys.exit(1)
" 2>/dev/null); then
                if [ -n "$sorted_presets" ]; then
                    # python3 succeeded and returned preset IDs — search in priority order
                    while IFS= read -r preset_id; do
                        local candidate="$presets_dir/$preset_id/templates/${template_name}.md"
                        [ -f "$candidate" ] && echo "$candidate" && return 0
                    done <<< "$sorted_presets"
                fi
                # python3 succeeded but registry has no presets — nothing to search
            else
                # python3 failed (missing, or registry parse error) — fall back to unordered directory scan
                for preset in "$presets_dir"/*/; do
                    [ -d "$preset" ] || continue
                    local candidate="$preset/templates/${template_name}.md"
                    [ -f "$candidate" ] && echo "$candidate" && return 0
                done
            fi
        else
            # Fallback: alphabetical directory order (no python3 available)
            for preset in "$presets_dir"/*/; do
                [ -d "$preset" ] || continue
                local candidate="$preset/templates/${template_name}.md"
                [ -f "$candidate" ] && echo "$candidate" && return 0
            done
        fi
    fi

    # Priority 3: Extension-provided templates
    local ext_dir="$repo_root/.specify/extensions"
    if [ -d "$ext_dir" ]; then
        for ext in "$ext_dir"/*/; do
            [ -d "$ext" ] || continue
            # Skip hidden directories (e.g. .backup, .cache)
            case "$(basename "$ext")" in .*) continue;; esac
            local candidate="$ext/templates/${template_name}.md"
            [ -f "$candidate" ] && echo "$candidate" && return 0
        done
    fi

    # Priority 4: Core templates
    local core="$base/${template_name}.md"
    [ -f "$core" ] && echo "$core" && return 0

    # Template not found in any location.
    # Return 1 so callers can distinguish "not found" from "found".
    # Callers running under set -e should use: TEMPLATE=$(resolve_template ...) || true
    return 1
}

# Resolve a template name to composed content using composition strategies.
# Reads strategy metadata from preset manifests and composes content
# from multiple layers using prepend, append, or wrap strategies.
#
# Usage: CONTENT=$(resolve_template_content "template-name" "$REPO_ROOT")
# Returns composed content string on stdout; exit code 1 if not found.
resolve_template_content() {
    local template_name="$1"
    local repo_root="$2"
    local base="$repo_root/.specify/templates"

    # Collect all layers (highest priority first)
    local -a layer_paths=()
    local -a layer_strategies=()

    # Priority 1: Project overrides (always "replace")
    local override="$base/overrides/${template_name}.md"
    if [ -f "$override" ]; then
        layer_paths+=("$override")
        layer_strategies+=("replace")
    fi

    # Priority 2: Installed presets (sorted by priority from .registry)
    local presets_dir="$repo_root/.specify/presets"
    if [ -d "$presets_dir" ]; then
        local registry_file="$presets_dir/.registry"
        local sorted_presets=""
        if [ -f "$registry_file" ] && command -v python3 >/dev/null 2>&1; then
            if sorted_presets=$(SPECKIT_REGISTRY="$registry_file" python3 -c "
import json, sys, os
try:
    with open(os.environ['SPECKIT_REGISTRY']) as f:
        data = json.load(f)
    presets = data.get('presets', {})
    for pid, meta in sorted(presets.items(), key=lambda x: x[1].get('priority', 10) if isinstance(x[1], dict) else 10):
        if isinstance(meta, dict) and meta.get('enabled', True) is not False:
            print(pid)
except Exception:
    sys.exit(1)
" 2>/dev/null); then
                if [ -n "$sorted_presets" ]; then
                    local yaml_warned=false
                    while IFS= read -r preset_id; do
                        # Read strategy and file path from preset manifest
                        local strategy="replace"
                        local manifest_file=""
                        local manifest="$presets_dir/$preset_id/preset.yml"
                        if [ -f "$manifest" ] && command -v python3 >/dev/null 2>&1; then
                            # Requires PyYAML; falls back to replace/convention if unavailable
                            local result
                            local py_stderr
                            py_stderr=$(mktemp)
                            result=$(SPECKIT_MANIFEST="$manifest" SPECKIT_TMPL="$template_name" python3 -c "
import sys, os
try:
    import yaml
except ImportError:
    print('yaml_missing', file=sys.stderr)
    print('replace\t')
    sys.exit(0)
try:
    with open(os.environ['SPECKIT_MANIFEST']) as f:
        data = yaml.safe_load(f)
    for t in data.get('provides', {}).get('templates', []):
        if t.get('name') == os.environ['SPECKIT_TMPL'] and t.get('type', 'template') == 'template':
            print(t.get('strategy', 'replace') + '\t' + t.get('file', ''))
            sys.exit(0)
    print('replace\t')
except Exception:
    print('replace\t')
" 2>"$py_stderr")
                            local parse_status=$?
                            if [ $parse_status -eq 0 ] && [ -n "$result" ]; then
                                IFS=$'\t' read -r strategy manifest_file <<< "$result"
                                strategy=$(printf '%s' "$strategy" | tr '[:upper:]' '[:lower:]')
                            fi
                            if [ "$yaml_warned" = false ] && grep -q 'yaml_missing' "$py_stderr" 2>/dev/null; then
                                echo "Warning: PyYAML not available; composition strategies may be ignored" >&2
                                yaml_warned=true
                            fi
                            rm -f "$py_stderr"
                        fi
                        # Try manifest file path first, then convention path
                        local candidate=""
                        if [ -n "$manifest_file" ]; then
                            # Reject absolute paths and parent traversal
                            case "$manifest_file" in
                                /*|*../*|../*) manifest_file="" ;;
                            esac
                        fi
                        if [ -n "$manifest_file" ]; then
                            local mf="$presets_dir/$preset_id/$manifest_file"
                            [ -f "$mf" ] && candidate="$mf"
                        fi
                        if [ -z "$candidate" ]; then
                            local cf="$presets_dir/$preset_id/templates/${template_name}.md"
                            [ -f "$cf" ] && candidate="$cf"
                        fi
                        if [ -n "$candidate" ]; then
                            layer_paths+=("$candidate")
                            layer_strategies+=("$strategy")
                        fi
                    done <<< "$sorted_presets"
                fi
            else
                # python3 failed — fall back to unordered directory scan (replace only)
                for preset in "$presets_dir"/*/; do
                    [ -d "$preset" ] || continue
                    local candidate="$preset/templates/${template_name}.md"
                    if [ -f "$candidate" ]; then
                        layer_paths+=("$candidate")
                        layer_strategies+=("replace")
                    fi
                done
            fi
        else
            # No python3 or registry — fall back to unordered directory scan (replace only)
            for preset in "$presets_dir"/*/; do
                [ -d "$preset" ] || continue
                local candidate="$preset/templates/${template_name}.md"
                if [ -f "$candidate" ]; then
                    layer_paths+=("$candidate")
                    layer_strategies+=("replace")
                fi
            done
        fi
    fi

    # Priority 3: Extension-provided templates (always "replace")
    local ext_dir="$repo_root/.specify/extensions"
    if [ -d "$ext_dir" ]; then
        for ext in "$ext_dir"/*/; do
            [ -d "$ext" ] || continue
            case "$(basename "$ext")" in .*) continue;; esac
            local candidate="$ext/templates/${template_name}.md"
            if [ -f "$candidate" ]; then
                layer_paths+=("$candidate")
                layer_strategies+=("replace")
            fi
        done
    fi

    # Priority 4: Core templates (always "replace")
    local core="$base/${template_name}.md"
    if [ -f "$core" ]; then
        layer_paths+=("$core")
        layer_strategies+=("replace")
    fi

    local count=${#layer_paths[@]}
    [ "$count" -eq 0 ] && return 1

    # Check if any layer uses a non-replace strategy
    local has_composition=false
    for s in "${layer_strategies[@]}"; do
        [ "$s" != "replace" ] && has_composition=true && break
    done

    # If the top (highest-priority) layer is replace, it wins entirely —
    # lower layers are irrelevant regardless of their strategies.
    if [ "${layer_strategies[0]}" = "replace" ]; then
        cat "${layer_paths[0]}"
        return 0
    fi

    if [ "$has_composition" = false ]; then
        cat "${layer_paths[0]}"
        return 0
    fi

    # Find the effective base: scan from highest priority (index 0) downward
    # to find the nearest replace layer. Only compose layers above that base.
    local base_idx=-1
    local i
    for (( i=0; i<count; i++ )); do
        if [ "${layer_strategies[$i]}" = "replace" ]; then
            base_idx=$i
            break
        fi
    done

    if [ $base_idx -lt 0 ]; then
        return 1  # no base layer found
    fi

    # Read the base content; compose layers above the base (higher priority)
    local content
    content=$(cat "${layer_paths[$base_idx]}"; printf x)
    content="${content%x}"

    for (( i=base_idx-1; i>=0; i-- )); do
        local path="${layer_paths[$i]}"
        local strat="${layer_strategies[$i]}"
        local layer_content
        # Preserve trailing newlines
        layer_content=$(cat "$path"; printf x)
        layer_content="${layer_content%x}"

        case "$strat" in
            replace) content="$layer_content" ;;
            prepend) content="$(printf '%s\n\n%s' "$layer_content" "$content")" ;;
            append)  content="$(printf '%s\n\n%s' "$content" "$layer_content")" ;;
            wrap)
                case "$layer_content" in
                    *'{CORE_TEMPLATE}'*) ;;
                    *) echo "Error: wrap strategy missing {CORE_TEMPLATE} placeholder" >&2; return 1 ;;
                esac
                while [[ "$layer_content" == *'{CORE_TEMPLATE}'* ]]; do
                    local before="${layer_content%%\{CORE_TEMPLATE\}*}"
                    local after="${layer_content#*\{CORE_TEMPLATE\}}"
                    layer_content="${before}${content}${after}"
                done
                content="$layer_content"
                ;;
            *) echo "Error: unknown strategy '$strat'" >&2; return 1 ;;
        esac
    done

    printf '%s' "$content"
    return 0
}
````

## File: .specify/scripts/bash/create-new-feature.sh
````bash
#!/usr/bin/env bash

set -e

JSON_MODE=false
DRY_RUN=false
ALLOW_EXISTING=false
SHORT_NAME=""
BRANCH_NUMBER=""
USE_TIMESTAMP=false
ARGS=()
i=1
while [ $i -le $# ]; do
    arg="${!i}"
    case "$arg" in
        --json)
            JSON_MODE=true
            ;;
        --dry-run)
            DRY_RUN=true
            ;;
        --allow-existing-branch)
            ALLOW_EXISTING=true
            ;;
        --short-name)
            if [ $((i + 1)) -gt $# ]; then
                echo 'Error: --short-name requires a value' >&2
                exit 1
            fi
            i=$((i + 1))
            next_arg="${!i}"
            # Check if the next argument is another option (starts with --)
            if [[ "$next_arg" == --* ]]; then
                echo 'Error: --short-name requires a value' >&2
                exit 1
            fi
            SHORT_NAME="$next_arg"
            ;;
        --number)
            if [ $((i + 1)) -gt $# ]; then
                echo 'Error: --number requires a value' >&2
                exit 1
            fi
            i=$((i + 1))
            next_arg="${!i}"
            if [[ "$next_arg" == --* ]]; then
                echo 'Error: --number requires a value' >&2
                exit 1
            fi
            BRANCH_NUMBER="$next_arg"
            ;;
        --timestamp)
            USE_TIMESTAMP=true
            ;;
        --help|-h)
            echo "Usage: $0 [--json] [--dry-run] [--allow-existing-branch] [--short-name <name>] [--number N] [--timestamp] <feature_description>"
            echo ""
            echo "Options:"
            echo "  --json              Output in JSON format"
            echo "  --dry-run           Compute branch name and paths without creating branches, directories, or files"
            echo "  --allow-existing-branch  Switch to branch if it already exists instead of failing"
            echo "  --short-name <name> Provide a custom short name (2-4 words) for the branch"
            echo "  --number N          Specify branch number manually (overrides auto-detection)"
            echo "  --timestamp         Use timestamp prefix (YYYYMMDD-HHMMSS) instead of sequential numbering"
            echo "  --help, -h          Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0 'Add user authentication system' --short-name 'user-auth'"
            echo "  $0 'Implement OAuth2 integration for API' --number 5"
            echo "  $0 --timestamp --short-name 'user-auth' 'Add user authentication'"
            exit 0
            ;;
        *)
            ARGS+=("$arg")
            ;;
    esac
    i=$((i + 1))
done

FEATURE_DESCRIPTION="${ARGS[*]}"
if [ -z "$FEATURE_DESCRIPTION" ]; then
    echo "Usage: $0 [--json] [--dry-run] [--allow-existing-branch] [--short-name <name>] [--number N] [--timestamp] <feature_description>" >&2
    exit 1
fi

# Trim whitespace and validate description is not empty (e.g., user passed only whitespace)
FEATURE_DESCRIPTION=$(echo "$FEATURE_DESCRIPTION" | sed -E 's/^[[:space:]]+|[[:space:]]+$//g')
if [ -z "$FEATURE_DESCRIPTION" ]; then
    echo "Error: Feature description cannot be empty or contain only whitespace" >&2
    exit 1
fi

# Function to get highest number from specs directory
get_highest_from_specs() {
    local specs_dir="$1"
    local highest=0
    
    if [ -d "$specs_dir" ]; then
        for dir in "$specs_dir"/*; do
            [ -d "$dir" ] || continue
            dirname=$(basename "$dir")
            # Match sequential prefixes (>=3 digits), but skip timestamp dirs.
            if echo "$dirname" | grep -Eq '^[0-9]{3,}-' && ! echo "$dirname" | grep -Eq '^[0-9]{8}-[0-9]{6}-'; then
                number=$(echo "$dirname" | grep -Eo '^[0-9]+')
                number=$((10#$number))
                if [ "$number" -gt "$highest" ]; then
                    highest=$number
                fi
            fi
        done
    fi
    
    echo "$highest"
}

# Function to get highest number from git branches
get_highest_from_branches() {
    git branch -a 2>/dev/null | sed 's/^[* ]*//; s|^remotes/[^/]*/||' | _extract_highest_number
}

# Extract the highest sequential feature number from a list of ref names (one per line).
# Shared by get_highest_from_branches and get_highest_from_remote_refs.
_extract_highest_number() {
    local highest=0
    while IFS= read -r name; do
        [ -z "$name" ] && continue
        if echo "$name" | grep -Eq '^[0-9]{3,}-' && ! echo "$name" | grep -Eq '^[0-9]{8}-[0-9]{6}-'; then
            number=$(echo "$name" | grep -Eo '^[0-9]+' || echo "0")
            number=$((10#$number))
            if [ "$number" -gt "$highest" ]; then
                highest=$number
            fi
        fi
    done
    echo "$highest"
}

# Function to get highest number from remote branches without fetching (side-effect-free)
get_highest_from_remote_refs() {
    local highest=0

    for remote in $(git remote 2>/dev/null); do
        local remote_highest
        remote_highest=$(GIT_TERMINAL_PROMPT=0 git ls-remote --heads "$remote" 2>/dev/null | sed 's|.*refs/heads/||' | _extract_highest_number)
        if [ "$remote_highest" -gt "$highest" ]; then
            highest=$remote_highest
        fi
    done

    echo "$highest"
}

# Function to check existing branches (local and remote) and return next available number.
# When skip_fetch is true, queries remotes via ls-remote (read-only) instead of fetching.
check_existing_branches() {
    local specs_dir="$1"
    local skip_fetch="${2:-false}"

    if [ "$skip_fetch" = true ]; then
        # Side-effect-free: query remotes via ls-remote
        local highest_remote=$(get_highest_from_remote_refs)
        local highest_branch=$(get_highest_from_branches)
        if [ "$highest_remote" -gt "$highest_branch" ]; then
            highest_branch=$highest_remote
        fi
    else
        # Fetch all remotes to get latest branch info (suppress errors if no remotes)
        git fetch --all --prune >/dev/null 2>&1 || true
        local highest_branch=$(get_highest_from_branches)
    fi

    # Get highest number from ALL specs (not just matching short name)
    local highest_spec=$(get_highest_from_specs "$specs_dir")

    # Take the maximum of both
    local max_num=$highest_branch
    if [ "$highest_spec" -gt "$max_num" ]; then
        max_num=$highest_spec
    fi

    # Return next number
    echo $((max_num + 1))
}

# Function to clean and format a branch name
clean_branch_name() {
    local name="$1"
    echo "$name" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/-\+/-/g' | sed 's/^-//' | sed 's/-$//'
}

# Resolve repository root using common.sh functions which prioritize .specify over git
SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

REPO_ROOT=$(get_repo_root)

# Check if git is available at this repo root (not a parent)
if has_git; then
    HAS_GIT=true
else
    HAS_GIT=false
fi

cd "$REPO_ROOT"

SPECS_DIR="$REPO_ROOT/specs"
if [ "$DRY_RUN" != true ]; then
    mkdir -p "$SPECS_DIR"
fi

# Function to generate branch name with stop word filtering and length filtering
generate_branch_name() {
    local description="$1"
    
    # Common stop words to filter out
    local stop_words="^(i|a|an|the|to|for|of|in|on|at|by|with|from|is|are|was|were|be|been|being|have|has|had|do|does|did|will|would|should|could|can|may|might|must|shall|this|that|these|those|my|your|our|their|want|need|add|get|set)$"
    
    # Convert to lowercase and split into words
    local clean_name=$(echo "$description" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/ /g')
    
    # Filter words: remove stop words and words shorter than 3 chars (unless they're uppercase acronyms in original)
    local meaningful_words=()
    for word in $clean_name; do
        # Skip empty words
        [ -z "$word" ] && continue
        
        # Keep words that are NOT stop words AND (length >= 3 OR are potential acronyms)
        if ! echo "$word" | grep -qiE "$stop_words"; then
            if [ ${#word} -ge 3 ]; then
                meaningful_words+=("$word")
            elif echo "$description" | grep -q "\b${word^^}\b"; then
                # Keep short words if they appear as uppercase in original (likely acronyms)
                meaningful_words+=("$word")
            fi
        fi
    done
    
    # If we have meaningful words, use first 3-4 of them
    if [ ${#meaningful_words[@]} -gt 0 ]; then
        local max_words=3
        if [ ${#meaningful_words[@]} -eq 4 ]; then max_words=4; fi
        
        local result=""
        local count=0
        for word in "${meaningful_words[@]}"; do
            if [ $count -ge $max_words ]; then break; fi
            if [ -n "$result" ]; then result="$result-"; fi
            result="$result$word"
            count=$((count + 1))
        done
        echo "$result"
    else
        # Fallback to original logic if no meaningful words found
        local cleaned=$(clean_branch_name "$description")
        echo "$cleaned" | tr '-' '\n' | grep -v '^$' | head -3 | tr '\n' '-' | sed 's/-$//'
    fi
}

# Generate branch name
if [ -n "$SHORT_NAME" ]; then
    # Use provided short name, just clean it up
    BRANCH_SUFFIX=$(clean_branch_name "$SHORT_NAME")
else
    # Generate from description with smart filtering
    BRANCH_SUFFIX=$(generate_branch_name "$FEATURE_DESCRIPTION")
fi

# Warn if --number and --timestamp are both specified
if [ "$USE_TIMESTAMP" = true ] && [ -n "$BRANCH_NUMBER" ]; then
    >&2 echo "[specify] Warning: --number is ignored when --timestamp is used"
    BRANCH_NUMBER=""
fi

# Determine branch prefix
if [ "$USE_TIMESTAMP" = true ]; then
    FEATURE_NUM=$(date +%Y%m%d-%H%M%S)
    BRANCH_NAME="${FEATURE_NUM}-${BRANCH_SUFFIX}"
else
    # Determine branch number
    if [ -z "$BRANCH_NUMBER" ]; then
        if [ "$DRY_RUN" = true ] && [ "$HAS_GIT" = true ]; then
            # Dry-run: query remotes via ls-remote (side-effect-free, no fetch)
            BRANCH_NUMBER=$(check_existing_branches "$SPECS_DIR" true)
        elif [ "$DRY_RUN" = true ]; then
            # Dry-run without git: local spec dirs only
            HIGHEST=$(get_highest_from_specs "$SPECS_DIR")
            BRANCH_NUMBER=$((HIGHEST + 1))
        elif [ "$HAS_GIT" = true ]; then
            # Check existing branches on remotes
            BRANCH_NUMBER=$(check_existing_branches "$SPECS_DIR")
        else
            # Fall back to local directory check
            HIGHEST=$(get_highest_from_specs "$SPECS_DIR")
            BRANCH_NUMBER=$((HIGHEST + 1))
        fi
    fi

    # Force base-10 interpretation to prevent octal conversion (e.g., 010 → 8 in octal, but should be 10 in decimal)
    FEATURE_NUM=$(printf "%03d" "$((10#$BRANCH_NUMBER))")
    BRANCH_NAME="${FEATURE_NUM}-${BRANCH_SUFFIX}"
fi

# GitHub enforces a 244-byte limit on branch names
# Validate and truncate if necessary
MAX_BRANCH_LENGTH=244
if [ ${#BRANCH_NAME} -gt $MAX_BRANCH_LENGTH ]; then
    # Calculate how much we need to trim from suffix
    # Account for prefix length: timestamp (15) + hyphen (1) = 16, or sequential (3) + hyphen (1) = 4
    PREFIX_LENGTH=$(( ${#FEATURE_NUM} + 1 ))
    MAX_SUFFIX_LENGTH=$((MAX_BRANCH_LENGTH - PREFIX_LENGTH))
    
    # Truncate suffix at word boundary if possible
    TRUNCATED_SUFFIX=$(echo "$BRANCH_SUFFIX" | cut -c1-$MAX_SUFFIX_LENGTH)
    # Remove trailing hyphen if truncation created one
    TRUNCATED_SUFFIX=$(echo "$TRUNCATED_SUFFIX" | sed 's/-$//')
    
    ORIGINAL_BRANCH_NAME="$BRANCH_NAME"
    BRANCH_NAME="${FEATURE_NUM}-${TRUNCATED_SUFFIX}"
    
    >&2 echo "[specify] Warning: Branch name exceeded GitHub's 244-byte limit"
    >&2 echo "[specify] Original: $ORIGINAL_BRANCH_NAME (${#ORIGINAL_BRANCH_NAME} bytes)"
    >&2 echo "[specify] Truncated to: $BRANCH_NAME (${#BRANCH_NAME} bytes)"
fi

FEATURE_DIR="$SPECS_DIR/$BRANCH_NAME"
SPEC_FILE="$FEATURE_DIR/spec.md"

if [ "$DRY_RUN" != true ]; then
    if [ "$HAS_GIT" = true ]; then
        branch_create_error=""
        if ! branch_create_error=$(git checkout -q -b "$BRANCH_NAME" 2>&1); then
            current_branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
            # Check if branch already exists
            if git branch --list "$BRANCH_NAME" | grep -q .; then
                if [ "$ALLOW_EXISTING" = true ]; then
                    # If we're already on the branch, continue without another checkout.
                    if [ "$current_branch" = "$BRANCH_NAME" ]; then
                        :
                    # Otherwise switch to the existing branch instead of failing.
                    elif ! switch_branch_error=$(git checkout -q "$BRANCH_NAME" 2>&1); then
                        >&2 echo "Error: Failed to switch to existing branch '$BRANCH_NAME'. Please resolve any local changes or conflicts and try again."
                        if [ -n "$switch_branch_error" ]; then
                            >&2 printf '%s\n' "$switch_branch_error"
                        fi
                        exit 1
                    fi
                elif [ "$USE_TIMESTAMP" = true ]; then
                    >&2 echo "Error: Branch '$BRANCH_NAME' already exists. Rerun to get a new timestamp or use a different --short-name."
                    exit 1
                else
                    >&2 echo "Error: Branch '$BRANCH_NAME' already exists. Please use a different feature name or specify a different number with --number."
                    exit 1
                fi
            else
                >&2 echo "Error: Failed to create git branch '$BRANCH_NAME'."
                if [ -n "$branch_create_error" ]; then
                    >&2 printf '%s\n' "$branch_create_error"
                else
                    >&2 echo "Please check your git configuration and try again."
                fi
                exit 1
            fi
        fi
    else
        >&2 echo "[specify] Warning: Git repository not detected; skipped branch creation for $BRANCH_NAME"
    fi

    mkdir -p "$FEATURE_DIR"

    if [ ! -f "$SPEC_FILE" ]; then
        TEMPLATE=$(resolve_template "spec-template" "$REPO_ROOT") || true
        if [ -n "$TEMPLATE" ] && [ -f "$TEMPLATE" ]; then
            cp "$TEMPLATE" "$SPEC_FILE"
        else
            echo "Warning: Spec template not found; created empty spec file" >&2
            touch "$SPEC_FILE"
        fi
    fi

    # Inform the user how to persist the feature variable in their own shell
    printf '# To persist: export SPECIFY_FEATURE=%q\n' "$BRANCH_NAME" >&2
fi

if $JSON_MODE; then
    if command -v jq >/dev/null 2>&1; then
        if [ "$DRY_RUN" = true ]; then
            jq -cn \
                --arg branch_name "$BRANCH_NAME" \
                --arg spec_file "$SPEC_FILE" \
                --arg feature_num "$FEATURE_NUM" \
                '{BRANCH_NAME:$branch_name,SPEC_FILE:$spec_file,FEATURE_NUM:$feature_num,DRY_RUN:true}'
        else
            jq -cn \
                --arg branch_name "$BRANCH_NAME" \
                --arg spec_file "$SPEC_FILE" \
                --arg feature_num "$FEATURE_NUM" \
                '{BRANCH_NAME:$branch_name,SPEC_FILE:$spec_file,FEATURE_NUM:$feature_num}'
        fi
    else
        if [ "$DRY_RUN" = true ]; then
            printf '{"BRANCH_NAME":"%s","SPEC_FILE":"%s","FEATURE_NUM":"%s","DRY_RUN":true}\n' "$(json_escape "$BRANCH_NAME")" "$(json_escape "$SPEC_FILE")" "$(json_escape "$FEATURE_NUM")"
        else
            printf '{"BRANCH_NAME":"%s","SPEC_FILE":"%s","FEATURE_NUM":"%s"}\n' "$(json_escape "$BRANCH_NAME")" "$(json_escape "$SPEC_FILE")" "$(json_escape "$FEATURE_NUM")"
        fi
    fi
else
    echo "BRANCH_NAME: $BRANCH_NAME"
    echo "SPEC_FILE: $SPEC_FILE"
    echo "FEATURE_NUM: $FEATURE_NUM"
    if [ "$DRY_RUN" != true ]; then
        printf '# To persist in your shell: export SPECIFY_FEATURE=%q\n' "$BRANCH_NAME"
    fi
fi
````

## File: .specify/scripts/bash/setup-plan.sh
````bash
#!/usr/bin/env bash

set -e

# Parse command line arguments
JSON_MODE=false
ARGS=()

for arg in "$@"; do
    case "$arg" in
        --json) 
            JSON_MODE=true 
            ;;
        --help|-h) 
            echo "Usage: $0 [--json]"
            echo "  --json    Output results in JSON format"
            echo "  --help    Show this help message"
            exit 0 
            ;;
        *) 
            ARGS+=("$arg") 
            ;;
    esac
done

# Get script directory and load common functions
SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

# Get all paths and variables from common functions
_paths_output=$(get_feature_paths) || { echo "ERROR: Failed to resolve feature paths" >&2; exit 1; }
eval "$_paths_output"
unset _paths_output

# If feature.json pins an existing feature directory, branch naming is not required.
if ! feature_json_matches_feature_dir "$REPO_ROOT" "$FEATURE_DIR"; then
    check_feature_branch "$CURRENT_BRANCH" "$HAS_GIT" || exit 1
fi

# Ensure the feature directory exists
mkdir -p "$FEATURE_DIR"

# Copy plan template if plan doesn't already exist
if [[ -f "$IMPL_PLAN" ]]; then
    if $JSON_MODE; then
        echo "Plan already exists at $IMPL_PLAN, skipping template copy" >&2
    else
        echo "Plan already exists at $IMPL_PLAN, skipping template copy"
    fi
else
    TEMPLATE=$(resolve_template "plan-template" "$REPO_ROOT") || true
    if [[ -n "$TEMPLATE" ]] && [[ -f "$TEMPLATE" ]]; then
        cp "$TEMPLATE" "$IMPL_PLAN"
        if $JSON_MODE; then
            echo "Copied plan template to $IMPL_PLAN" >&2
        else
            echo "Copied plan template to $IMPL_PLAN"
        fi
    else
        if $JSON_MODE; then
            echo "Warning: Plan template not found" >&2
        else
            echo "Warning: Plan template not found"
        fi
        # Create a basic plan file if template doesn't exist
        touch "$IMPL_PLAN"
    fi
fi

# Output results
if $JSON_MODE; then
    if has_jq; then
        jq -cn \
            --arg feature_spec "$FEATURE_SPEC" \
            --arg impl_plan "$IMPL_PLAN" \
            --arg specs_dir "$FEATURE_DIR" \
            --arg branch "$CURRENT_BRANCH" \
            --arg has_git "$HAS_GIT" \
            '{FEATURE_SPEC:$feature_spec,IMPL_PLAN:$impl_plan,SPECS_DIR:$specs_dir,BRANCH:$branch,HAS_GIT:$has_git}'
    else
        printf '{"FEATURE_SPEC":"%s","IMPL_PLAN":"%s","SPECS_DIR":"%s","BRANCH":"%s","HAS_GIT":"%s"}\n' \
            "$(json_escape "$FEATURE_SPEC")" "$(json_escape "$IMPL_PLAN")" "$(json_escape "$FEATURE_DIR")" "$(json_escape "$CURRENT_BRANCH")" "$(json_escape "$HAS_GIT")"
    fi
else
    echo "FEATURE_SPEC: $FEATURE_SPEC"
    echo "IMPL_PLAN: $IMPL_PLAN" 
    echo "SPECS_DIR: $FEATURE_DIR"
    echo "BRANCH: $CURRENT_BRANCH"
    echo "HAS_GIT: $HAS_GIT"
fi
````

## File: .specify/scripts/bash/setup-tasks.sh
````bash
#!/usr/bin/env bash

set -e

# Parse command line arguments
JSON_MODE=false

for arg in "$@"; do
    case "$arg" in
        --json) JSON_MODE=true ;;
        --help|-h)
            echo "Usage: $0 [--json]"
            echo "  --json    Output results in JSON format"
            echo "  --help    Show this help message"
            exit 0
            ;;
        *) echo "ERROR: Unknown option '$arg'" >&2; exit 1 ;;
    esac
done

# Source common functions
SCRIPT_DIR="$(CDPATH="" cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

# Get feature paths
_paths_output=$(get_feature_paths) || { echo "ERROR: Failed to resolve feature paths" >&2; exit 1; }
eval "$_paths_output"
unset _paths_output

# Validate branch
# If feature.json pins an existing feature directory, branch naming is not required.
if ! feature_json_matches_feature_dir "$REPO_ROOT" "$FEATURE_DIR"; then
    check_feature_branch "$CURRENT_BRANCH" "$HAS_GIT" || exit 1
fi

if [[ ! -f "$IMPL_PLAN" ]]; then
    echo "ERROR: plan.md not found in $FEATURE_DIR" >&2
    echo "Run /speckit-plan first to create the implementation plan." >&2
    exit 1
fi

if [[ ! -f "$FEATURE_SPEC" ]]; then
    echo "ERROR: spec.md not found in $FEATURE_DIR" >&2
    echo "Run /speckit-specify first to create the feature structure." >&2
    exit 1
fi

# Build available docs list
docs=()
[[ -f "$RESEARCH" ]] && docs+=("research.md")
[[ -f "$DATA_MODEL" ]] && docs+=("data-model.md")
if [[ -d "$CONTRACTS_DIR" ]] && [[ -n "$(ls -A "$CONTRACTS_DIR" 2>/dev/null)" ]]; then
    docs+=("contracts/")
fi
[[ -f "$QUICKSTART" ]] && docs+=("quickstart.md")

# Resolve tasks template through override stack
TASKS_TEMPLATE=$(resolve_template "tasks-template" "$REPO_ROOT") || true
if [[ -z "$TASKS_TEMPLATE" ]] || [[ ! -f "$TASKS_TEMPLATE" ]]; then
    echo "ERROR: Could not resolve required tasks-template from the template override stack for $REPO_ROOT" >&2
    echo "Template 'tasks-template' was not found in any supported location (overrides, presets, extensions, or shared core). Add an override at .specify/templates/overrides/tasks-template.md, or run 'specify init' / reinstall shared infra to restore the core .specify/templates/tasks-template.md template." >&2
    exit 1
fi

# Output results
if $JSON_MODE; then
    if has_jq; then
        if [[ ${#docs[@]} -eq 0 ]]; then
            json_docs="[]"
        else
            json_docs=$(printf '%s\n' "${docs[@]}" | jq -R . | jq -s .)
        fi
        jq -cn \
            --arg feature_dir "$FEATURE_DIR" \
            --argjson docs "$json_docs" \
            --arg tasks_template "${TASKS_TEMPLATE:-}" \
            '{FEATURE_DIR:$feature_dir,AVAILABLE_DOCS:$docs,TASKS_TEMPLATE:$tasks_template}'
    else
        if [[ ${#docs[@]} -eq 0 ]]; then
            json_docs="[]"
        else
            json_docs=$(for d in "${docs[@]}"; do printf '"%s",' "$(json_escape "$d")"; done)
            json_docs="[${json_docs%,}]"
        fi
        printf '{"FEATURE_DIR":"%s","AVAILABLE_DOCS":%s,"TASKS_TEMPLATE":"%s"}\n' \
            "$(json_escape "$FEATURE_DIR")" "$json_docs" "$(json_escape "${TASKS_TEMPLATE:-}")"
    fi
else
    echo "FEATURE_DIR: $FEATURE_DIR"
    echo "TASKS_TEMPLATE: ${TASKS_TEMPLATE:-not found}"
    echo "AVAILABLE_DOCS:"
    check_file "$RESEARCH" "research.md"
    check_file "$DATA_MODEL" "data-model.md"
    check_dir "$CONTRACTS_DIR" "contracts/"
    check_file "$QUICKSTART" "quickstart.md"
fi
````

## File: .specify/templates/checklist-template.md
````markdown
# [CHECKLIST TYPE] Checklist: [FEATURE NAME]

**Purpose**: [Brief description of what this checklist covers]
**Created**: [DATE]
**Feature**: [Link to spec.md or relevant documentation]

**Note**: This checklist is generated by the `/speckit-checklist` command based on feature context and requirements.

<!-- 
  ============================================================================
  IMPORTANT: The checklist items below are SAMPLE ITEMS for illustration only.
  
  The /speckit-checklist command MUST replace these with actual items based on:
  - User's specific checklist request
  - Feature requirements from spec.md
  - Technical context from plan.md
  - Implementation details from tasks.md
  
  DO NOT keep these sample items in the generated checklist file.
  ============================================================================
-->

## [Category 1]

- [ ] CHK001 First checklist item with clear action
- [ ] CHK002 Second checklist item
- [ ] CHK003 Third checklist item

## [Category 2]

- [ ] CHK004 Another category item
- [ ] CHK005 Item with specific criteria
- [ ] CHK006 Final item in this category

## Notes

- Check items off as completed: `[x]`
- Add comments or findings inline
- Link to relevant resources or documentation
- Items are numbered sequentially for easy reference
````

## File: .specify/templates/constitution-template.md
````markdown
# [PROJECT_NAME] Constitution
<!-- Example: Spec Constitution, TaskFlow Constitution, etc. -->

## Core Principles

### [PRINCIPLE_1_NAME]
<!-- Example: I. Library-First -->
[PRINCIPLE_1_DESCRIPTION]
<!-- Example: Every feature starts as a standalone library; Libraries must be self-contained, independently testable, documented; Clear purpose required - no organizational-only libraries -->

### [PRINCIPLE_2_NAME]
<!-- Example: II. CLI Interface -->
[PRINCIPLE_2_DESCRIPTION]
<!-- Example: Every library exposes functionality via CLI; Text in/out protocol: stdin/args → stdout, errors → stderr; Support JSON + human-readable formats -->

### [PRINCIPLE_3_NAME]
<!-- Example: III. Test-First (NON-NEGOTIABLE) -->
[PRINCIPLE_3_DESCRIPTION]
<!-- Example: TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced -->

### [PRINCIPLE_4_NAME]
<!-- Example: IV. Integration Testing -->
[PRINCIPLE_4_DESCRIPTION]
<!-- Example: Focus areas requiring integration tests: New library contract tests, Contract changes, Inter-service communication, Shared schemas -->

### [PRINCIPLE_5_NAME]
<!-- Example: V. Observability, VI. Versioning & Breaking Changes, VII. Simplicity -->
[PRINCIPLE_5_DESCRIPTION]
<!-- Example: Text I/O ensures debuggability; Structured logging required; Or: MAJOR.MINOR.BUILD format; Or: Start simple, YAGNI principles -->

## [SECTION_2_NAME]
<!-- Example: Additional Constraints, Security Requirements, Performance Standards, etc. -->

[SECTION_2_CONTENT]
<!-- Example: Technology stack requirements, compliance standards, deployment policies, etc. -->

## [SECTION_3_NAME]
<!-- Example: Development Workflow, Review Process, Quality Gates, etc. -->

[SECTION_3_CONTENT]
<!-- Example: Code review requirements, testing gates, deployment approval process, etc. -->

## Governance
<!-- Example: Constitution supersedes all other practices; Amendments require documentation, approval, migration plan -->

[GOVERNANCE_RULES]
<!-- Example: All PRs/reviews must verify compliance; Complexity must be justified; Use [GUIDANCE_FILE] for runtime development guidance -->

**Version**: [CONSTITUTION_VERSION] | **Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]
<!-- Example: Version: 2.1.1 | Ratified: 2025-06-13 | Last Amended: 2025-07-16 -->
````

## File: .specify/templates/plan-template.md
````markdown
# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]

**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [e.g., Python 3.11, Swift 5.9, Rust 1.75 or NEEDS CLARIFICATION]

**Primary Dependencies**: [e.g., FastAPI, UIKit, LLVM or NEEDS CLARIFICATION]

**Storage**: [if applicable, e.g., PostgreSQL, CoreData, files or N/A]

**Testing**: [e.g., pytest, XCTest, cargo test or NEEDS CLARIFICATION]

**Target Platform**: [e.g., Linux server, iOS 15+, WASM or NEEDS CLARIFICATION]

**Project Type**: [e.g., library/cli/web-service/mobile-app/compiler/desktop-app or NEEDS CLARIFICATION]

**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]

**Constraints**: [domain-specific, e.g., <200ms p95, <100MB memory, offline-capable or NEEDS CLARIFICATION]

**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 50 screens or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

[Gates determined based on constitution file]

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
````

## File: .specify/templates/spec-template.md
````markdown
# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: User description: "$ARGUMENTS"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently - e.g., "Can be fully tested by [specific action] and delivers [specific value]"]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 3 - [Brief Title] (Priority: P3)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST [specific capability, e.g., "allow users to create accounts"]
- **FR-002**: System MUST [specific capability, e.g., "validate email addresses"]
- **FR-003**: Users MUST be able to [key interaction, e.g., "reset their password"]
- **FR-004**: System MUST [data requirement, e.g., "persist user preferences"]
- **FR-005**: System MUST [behavior, e.g., "log all security events"]

*Example of marking unclear requirements:*

- **FR-006**: System MUST authenticate users via [NEEDS CLARIFICATION: auth method not specified - email/password, SSO, OAuth?]
- **FR-007**: System MUST retain user data for [NEEDS CLARIFICATION: retention period not specified]

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [What it represents, key attributes without implementation]
- **[Entity 2]**: [What it represents, relationships to other entities]

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: [Measurable metric, e.g., "Users can complete account creation in under 2 minutes"]
- **SC-002**: [Measurable metric, e.g., "System handles 1000 concurrent users without degradation"]
- **SC-003**: [User satisfaction metric, e.g., "90% of users successfully complete primary task on first attempt"]
- **SC-004**: [Business metric, e.g., "Reduce support tickets related to [X] by 50%"]

## Assumptions

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right assumptions based on reasonable defaults
  chosen when the feature description did not specify certain details.
-->

- [Assumption about target users, e.g., "Users have stable internet connectivity"]
- [Assumption about scope boundaries, e.g., "Mobile support is out of scope for v1"]
- [Assumption about data/environment, e.g., "Existing authentication system will be reused"]
- [Dependency on existing system/service, e.g., "Requires access to the existing user profile API"]
````

## File: .specify/templates/tasks-template.md
````markdown
---

description: "Task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

<!--
  ============================================================================
  IMPORTANT: The tasks below are SAMPLE TASKS for illustration purposes only.

  The /speckit-tasks command MUST replace these with actual tasks based on:
  - User stories from spec.md (with their priorities P1, P2, P3...)
  - Feature requirements from plan.md
  - Entities from data-model.md
  - Endpoints from contracts/

  Tasks MUST be organized by user story so each story can be:
  - Implemented independently
  - Tested independently
  - Delivered as an MVP increment

  DO NOT keep these sample tasks in the generated tasks.md file.
  ============================================================================
-->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per implementation plan
- [ ] T002 Initialize [language] project with [framework] dependencies
- [ ] T003 [P] Configure linting and formatting tools

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks (adjust based on your project):

- [ ] T004 Setup database schema and migrations framework
- [ ] T005 [P] Implement authentication/authorization framework
- [ ] T006 [P] Setup API routing and middleware structure
- [ ] T007 Create base models/entities that all stories depend on
- [ ] T008 Configure error handling and logging infrastructure
- [ ] T009 Setup environment configuration management

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - [Title] (Priority: P1) 🎯 MVP

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T010 [P] [US1] Contract test for [endpoint] in tests/contract/test_[name].py
- [ ] T011 [P] [US1] Integration test for [user journey] in tests/integration/test_[name].py

### Implementation for User Story 1

- [ ] T012 [P] [US1] Create [Entity1] model in src/models/[entity1].py
- [ ] T013 [P] [US1] Create [Entity2] model in src/models/[entity2].py
- [ ] T014 [US1] Implement [Service] in src/services/[service].py (depends on T012, T013)
- [ ] T015 [US1] Implement [endpoint/feature] in src/[location]/[file].py
- [ ] T016 [US1] Add validation and error handling
- [ ] T017 [US1] Add logging for user story 1 operations

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T018 [P] [US2] Contract test for [endpoint] in tests/contract/test_[name].py
- [ ] T019 [P] [US2] Integration test for [user journey] in tests/integration/test_[name].py

### Implementation for User Story 2

- [ ] T020 [P] [US2] Create [Entity] model in src/models/[entity].py
- [ ] T021 [US2] Implement [Service] in src/services/[service].py
- [ ] T022 [US2] Implement [endpoint/feature] in src/[location]/[file].py
- [ ] T023 [US2] Integrate with User Story 1 components (if needed)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - [Title] (Priority: P3)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T024 [P] [US3] Contract test for [endpoint] in tests/contract/test_[name].py
- [ ] T025 [P] [US3] Integration test for [user journey] in tests/integration/test_[name].py

### Implementation for User Story 3

- [ ] T026 [P] [US3] Create [Entity] model in src/models/[entity].py
- [ ] T027 [US3] Implement [Service] in src/services/[service].py
- [ ] T028 [US3] Implement [endpoint/feature] in src/[location]/[file].py

**Checkpoint**: All user stories should now be independently functional

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] TXXX [P] Documentation updates in docs/
- [ ] TXXX Code cleanup and refactoring
- [ ] TXXX Performance optimization across all stories
- [ ] TXXX [P] Additional unit tests (if requested) in tests/unit/
- [ ] TXXX Security hardening
- [ ] TXXX Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for [endpoint] in tests/contract/test_[name].py"
Task: "Integration test for [user journey] in tests/integration/test_[name].py"

# Launch all models for User Story 1 together:
Task: "Create [Entity1] model in src/models/[entity1].py"
Task: "Create [Entity2] model in src/models/[entity2].py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
````

## File: .specify/workflows/speckit/workflow.yml
````yaml
schema_version: "1.0"
workflow:
  id: "speckit"
  name: "Full SDD Cycle"
  version: "1.0.0"
  author: "GitHub"
  description: "Runs specify → plan → tasks → implement with review gates"

requires:
  # 0.8.5 is the first release with engine-side resolution of the
  # ``integration: "auto"`` default. Older versions would treat "auto"
  # as a literal integration key and fail at dispatch.
  speckit_version: ">=0.8.5"
  integrations:
    # The four commands below (specify, plan, tasks, implement) are core
    # spec-kit commands provided by every integration. The list here is an
    # advisory, non-exhaustive compatibility hint following the documented
    # ``any: [...]`` schema -- it is NOT a closed set. The workflow runs
    # against any integration the project was initialized with, including
    # ones not listed below, as long as that integration provides the four
    # core commands referenced in ``steps``.
    any:
      - "claude"
      - "copilot"
      - "gemini"
      - "opencode"

inputs:
  spec:
    type: string
    required: true
    prompt: "Describe what you want to build"
  integration:
    type: string
    default: "auto"
    prompt: "Integration to use (e.g. claude, copilot, gemini; 'auto' uses the project's initialized integration)"
  scope:
    type: string
    default: "full"
    enum: ["full", "backend-only", "frontend-only"]

steps:
  - id: specify
    command: speckit.specify
    integration: "{{ inputs.integration }}"
    input:
      args: "{{ inputs.spec }}"

  - id: review-spec
    type: gate
    message: "Review the generated spec before planning."
    options: [approve, reject]
    on_reject: abort

  - id: plan
    command: speckit.plan
    integration: "{{ inputs.integration }}"
    input:
      args: "{{ inputs.spec }}"

  - id: review-plan
    type: gate
    message: "Review the plan before generating tasks."
    options: [approve, reject]
    on_reject: abort

  - id: tasks
    command: speckit.tasks
    integration: "{{ inputs.integration }}"
    input:
      args: "{{ inputs.spec }}"

  - id: implement
    command: speckit.implement
    integration: "{{ inputs.integration }}"
    input:
      args: "{{ inputs.spec }}"
````

## File: .specify/workflows/workflow-registry.json
````json
{
  "schema_version": "1.0",
  "workflows": {
    "speckit": {
      "name": "Full SDD Cycle",
      "version": "1.0.0",
      "description": "Runs specify \u2192 plan \u2192 tasks \u2192 implement with review gates",
      "source": "bundled",
      "installed_at": "2026-06-08T12:53:40.142879+00:00",
      "updated_at": "2026-06-08T12:53:40.142922+00:00"
    }
  }
}
````

## File: .specify/extensions.yml
````yaml
installed:
- agent-context
- git
settings:
  auto_execute_hooks: true
hooks:
  before_constitution:
  - extension: git
    command: speckit.git.initialize
    enabled: true
    optional: false
    prompt: Execute speckit.git.initialize?
    description: Initialize Git repository before constitution setup
    condition: null
  before_specify:
  - extension: git
    command: speckit.git.feature
    enabled: true
    optional: false
    prompt: Execute speckit.git.feature?
    description: Create feature branch before specification
    condition: null
  before_clarify:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before clarification?
    description: Auto-commit before spec clarification
    condition: null
  before_plan:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before planning?
    description: Auto-commit before implementation planning
    condition: null
  before_tasks:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before task generation?
    description: Auto-commit before task generation
    condition: null
  before_implement:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before implementation?
    description: Auto-commit before implementation
    condition: null
  before_checklist:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before checklist?
    description: Auto-commit before checklist generation
    condition: null
  before_analyze:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before analysis?
    description: Auto-commit before analysis
    condition: null
  before_taskstoissues:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit outstanding changes before issue sync?
    description: Auto-commit before tasks-to-issues conversion
    condition: null
  after_constitution:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit constitution changes?
    description: Auto-commit after constitution update
    condition: null
  after_specify:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit specification changes?
    description: Auto-commit after specification
    condition: null
  - extension: agent-context
    command: speckit.agent-context.update
    enabled: true
    optional: true
    prompt: Execute speckit.agent-context.update?
    description: Refresh agent context after specification
    condition: null
  after_clarify:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit clarification changes?
    description: Auto-commit after spec clarification
    condition: null
  after_plan:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit plan changes?
    description: Auto-commit after implementation planning
    condition: null
  - extension: agent-context
    command: speckit.agent-context.update
    enabled: true
    optional: true
    prompt: Execute speckit.agent-context.update?
    description: Refresh agent context after planning
    condition: null
  after_tasks:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit task changes?
    description: Auto-commit after task generation
    condition: null
  after_implement:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit implementation changes?
    description: Auto-commit after implementation
    condition: null
  after_checklist:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit checklist changes?
    description: Auto-commit after checklist generation
    condition: null
  after_analyze:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit analysis results?
    description: Auto-commit after analysis
    condition: null
  after_taskstoissues:
  - extension: git
    command: speckit.git.commit
    enabled: true
    optional: true
    prompt: Commit after syncing issues?
    description: Auto-commit after tasks-to-issues conversion
    condition: null
````

## File: .specify/init-options.json
````json
{
  "ai": "claude",
  "ai_skills": true,
  "branch_numbering": "sequential",
  "here": true,
  "integration": "claude",
  "script": "sh",
  "speckit_version": "0.9.6.dev0"
}
````

## File: .specify/integration.json
````json
{
  "version": "0.9.6.dev0",
  "integration_state_schema": 1,
  "installed_integrations": [
    "claude"
  ],
  "integration_settings": {
    "claude": {
      "script": "sh",
      "invoke_separator": "-"
    }
  },
  "integration": "claude",
  "default_integration": "claude"
}
````

## File: dashboard/engine/content_agent.py
````python
"""
Content Agent — Reseñas expertas de partidos del Mundial 2026
=============================================================
Genera análisis en español neutro latinoamericano usando Groq API (llama-3.3-70b-versatile)
con caché SQLite para no gastar tokens por cada visita al sitio.

Jerarquía: este agente escribe solo la tabla `resenas`. Ningún otro agente
la toca. Comunicación vía SQLite compartido (constitution III).
"""
⋮----
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"
TZ_SANTIAGO = ZoneInfo("America/Santiago")
⋮----
# ── DB helpers (tabla resenas) ────────────────────────────────────────────────
⋮----
def _conn()
⋮----
c = sqlite3.connect(DB_PATH)
⋮----
def _asegurar_tabla()
⋮----
# ── Prompt builder ────────────────────────────────────────────────────────────
⋮----
def _construir_prompt(partido: dict) -> str
⋮----
"""Arma el prompt en español profesional con todos los datos relevantes."""
⋮----
local = partido.get("equipo_local", "Local")
visita = partido.get("equipo_visitante", "Visitante")
probs = partido.get("probabilidades_no_vig", {})
mejores = partido.get("mejor_cuota", {})
surebet_margen = partido.get("surebet_margen")
casas = partido.get("casas", [])
⋮----
# Count houses and detect Pinnacle
num_casas = len(casas)
pinnacle_odds = None
⋮----
pinnacle_odds = c
⋮----
lineas = [
⋮----
entrada = mejores.get(clave)
⋮----
# Pinnacle sharp line
⋮----
retorno_garantizado = round((1 - surebet_margen) * 100, 2)
⋮----
# Value bets
value_bets = partido.get("value_bets", [])
⋮----
# Recent form if available
forma = partido.get("forma", {})
⋮----
datos = "\n".join(lineas)
⋮----
prompt = f"""Eres un periodista deportivo profesional. Escribes para un sitio serio de análisis de fútbol, dirigido a apostadores informados.
⋮----
# ── Public API ────────────────────────────────────────────────────────────────
⋮----
def generar_resena(partido_analizado: dict) -> str
⋮----
"""
    Llama a Groq API con modelo llama-3.3-70b-versatile para generar
    una reseña experta en español neutro latinoamericano.

    Retorna 2-3 párrafos de análisis, o string vacío si Groq falla.
    """
api_key = os.getenv("GROQ_API_KEY")
⋮----
prompt = _construir_prompt(partido_analizado)
⋮----
resp = requests.post(
⋮----
body = resp.json()
choices = body.get("choices", [])
⋮----
resena = choices[0].get("message", {}).get("content", "").strip()
⋮----
def generar_resena_cacheada(partido_analizado: dict) -> str
⋮----
"""
    Busca la reseña en SQLite (tabla resenas, clave = partido_id + fecha).
    Si no existe o es de ayer, la genera con generar_resena() y la guarda.
    Así no se gastan tokens de Groq en cada visita al sitio.

    La clave de caché es: partido_id + fecha del partido en zona Santiago.
    """
⋮----
partido_id = partido_analizado.get("id", "")
⋮----
# Determinar fecha del partido en Santiago
commence_str = partido_analizado.get("comienza_en", "")
⋮----
commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
⋮----
commence_utc = commence_utc.replace(tzinfo=_ZI("UTC"))
⋮----
fecha_santiago = commence_utc.astimezone(TZ_SANTIAGO).date()
fecha_str = fecha_santiago.isoformat()
⋮----
hoy_santiago = datetime.now(TZ_SANTIAGO).date()
⋮----
# Buscar en caché
⋮----
row = c.execute(
⋮----
creada_fecha = datetime.fromisoformat(row["creada_en"]).date()
⋮----
creada_fecha = None
⋮----
# Regenerar solo si la reseña se creó antes de hoy
⋮----
# Generar nueva reseña
resena = generar_resena(partido_analizado)
⋮----
# Guardar en caché (insert or replace)
ahora = datetime.now(TZ_SANTIAGO).isoformat()
````

## File: dashboard/engine/db_manager.py
````python
DB_PATH = "/home/administrator/projects/flifli/dashboard/data/dashboard.db"
⋮----
def _conn()
⋮----
c = sqlite3.connect(DB_PATH)
⋮----
def init_db()
⋮----
# ── Consultas (historial de chat) ────────────────────────────────────────────
⋮----
def guardar_consulta(prompt, deporte, equipos, respuesta, fuente="API TheOdds")
⋮----
def obtener_historial(limite=30)
⋮----
rows = c.execute(
⋮----
def obtener_consulta_por_id(consulta_id)
⋮----
row = c.execute("SELECT * FROM consultas WHERE id=?", (consulta_id,)).fetchone()
⋮----
# ── Predicciones del sistema ──────────────────────────────────────────────────
⋮----
def obtener_predicciones_pendientes()
⋮----
rows = c.execute("""
⋮----
def actualizar_resultado_prediccion(pred_id, resultado_real, goles_local, goles_visitante, acertada)
⋮----
now = datetime.now().isoformat()
⋮----
row = c.execute("SELECT deporte FROM predicciones WHERE id=?", (pred_id,)).fetchone()
⋮----
dep = row["deporte"] or "soccer"
fecha = now[:10]
⋮----
# Store team results for form tracking
pred = c.execute(
⋮----
r_local = "W" if goles_local > goles_visitante else "L" if goles_local < goles_visitante else "D"
r_visit = "W" if goles_visitante > goles_local else "L" if goles_visitante < goles_local else "D"
⋮----
def obtener_forma_equipo(equipo, limite=5)
⋮----
def obtener_stats_globales()
⋮----
g = c.execute("""
⋮----
por_dep = c.execute("""
⋮----
tendencia = c.execute("""
⋮----
total = g["total"] or 0
aciertos = g["aciertos"] or 0
fallidos = g["fallidos"] or 0
pendientes = g["pendientes"] or 0
pct = round(aciertos / (aciertos + fallidos) * 100, 1) if (aciertos + fallidos) > 0 else 0
⋮----
def obtener_predicciones_recientes(limite=30)
````

## File: dashboard/engine/goals_model.py
````python
def _poisson(lam, k)
⋮----
def _prob_over(lam, threshold=2.5)
⋮----
cutoff = int(threshold)
⋮----
def _solve_lambda(over_prob, threshold=2.5)
⋮----
over_prob = min(0.92, max(0.08, over_prob))
⋮----
mid = (lo + hi) / 2.0
⋮----
lo = mid
⋮----
hi = mid
⋮----
def calcular_modelo_goles(partido_analizado)
⋮----
cuota = m.get("cuota", 0)
⋮----
best_over = cuota
⋮----
best_under = cuota
⋮----
prob_over = inv_o / (inv_o + inv_u)
⋮----
prob_over = 1.0 / best_over
⋮----
prob_over = 0.52
⋮----
prob_over = min(0.92, max(0.08, prob_over))
lambda_total = _solve_lambda(prob_over)
⋮----
probs = partido_analizado.get("probabilidades_no_vig", {})
prob_local = probs.get("local") or 37.0
prob_visit = probs.get("visitante") or 30.0
total_p = prob_local + prob_visit if (prob_local + prob_visit) > 0 else 67.0
⋮----
share_raw = prob_local / total_p
share_local = 0.7 * share_raw + 0.3 * 0.55
share_local = min(0.72, max(0.38, share_local))
⋮----
lambda_local = round(lambda_total * share_local, 2)
lambda_visit = round(lambda_total * (1 - share_local), 2)
⋮----
def generar_distribucion_goles(lambda_local, lambda_visitante, max_g=5)
⋮----
local_dist = {k: round(_poisson(lambda_local, k) * 100, 2) for k in range(max_g + 1)}
visit_dist = {k: round(_poisson(lambda_visitante, k) * 100, 2) for k in range(max_g + 1)}
⋮----
matrix = {}
⋮----
top_scores = sorted(matrix.items(), key=lambda x: x[1], reverse=True)[:6]
⋮----
prob_local_gana = round(sum(v for k, v in matrix.items()
prob_empate_gol = round(sum(v for k, v in matrix.items()
prob_visit_gana = round(sum(v for k, v in matrix.items()
````

## File: dashboard/engine/hermes_chat.py
````python
"""
Hermes Chat — Motor conversacional con base de conocimiento del sistema.
Responde preguntas sobre conceptos, métricas y funcionamiento de la app.
"""
⋮----
# ── Base de conocimiento ───────────────────────────────────────────────────────
⋮----
KB: dict[str, str] = {
⋮----
# ── Patrones de intención ─────────────────────────────────────────────────────
⋮----
_QUESTION_PATTERNS = [
⋮----
r"\?$",   # cualquier cosa que termine en ?
⋮----
_CONCEPT_MAP: dict[str, list[str]] = {
⋮----
def _is_conversational(texto: str) -> bool
⋮----
t = texto.lower().strip()
⋮----
if kw in t and len(t) < 80:  # frase corta + concepto = pregunta
⋮----
def _find_topic(texto: str) -> str | None
⋮----
t = texto.lower()
⋮----
def _try_claude_chat(texto: str, contexto_extra: str = "") -> str | None
⋮----
api_key = os.getenv("ANTHROPIC_API_KEY")
⋮----
client = anthropic.Anthropic(api_key=api_key)
system = (
response = client.messages.create(
⋮----
def responder_chat(texto: str) -> dict
⋮----
"""
    Devuelve {"tipo": "chat", "respuesta": "..."} si es pregunta conversacional,
    o None si debe procesarse como consulta de partido.
    """
⋮----
topic = _find_topic(texto)
⋮----
# Intentar con Claude si está disponible
claude_resp = _try_claude_chat(texto)
⋮----
# Fallback: base de conocimiento
⋮----
# Respuesta genérica de ayuda
````

## File: dashboard/engine/match_data_agent.py
````python
"""
match_data_agent.py — Estadios del Mundial 2026 + Clima en vivo

Combina datos estáticos de los 16 estadios del Mundial 2026 con clima en
tiempo real vía OpenWeather. Cachea todo en SQLite para no saturar APIs.

Etiqueta: estadio + clima + altura
"""
⋮----
# ── DB path (misma base de datos del dashboard) ───────────────────────────────
DB_PATH = os.path.join(
⋮----
# ── Claves de API ────────────────────────────────────────────────────────────
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
⋮----
# ── TTL de caché ─────────────────────────────────────────────────────────────
MATCH_DATA_TTL = 24 * 3600   # 24 horas (no cambia durante el torneo)
CLIMA_TTL = 2 * 3600         # 2 horas
⋮----
# ═══════════════════════════════════════════════════════════════════════════════
# PASO 1 — Diccionario estático de los 16 estadios del Mundial 2026
⋮----
ESTADIOS_WC2026 = {
⋮----
# ── Helpers ──────────────────────────────────────────────────────────────────
⋮----
def _conn()
⋮----
"""Conexión SQLite con row_factory."""
c = sqlite3.connect(DB_PATH)
⋮----
def _init_tables()
⋮----
"""Crea las tablas de caché si no existen."""
⋮----
def _normalizar(texto: str) -> str
⋮----
"""Normaliza texto para comparación fuzzy: sin tildes, minúsculas."""
⋮----
t = texto.lower().strip()
t = unicodedata.normalize("NFD", t)
t = t.encode("ascii", "ignore").decode("utf-8")
⋮----
# PASO 2 — obtener_datos_partido (heurística equipo→estadio + caché SQLite)
⋮----
# ── Clasificación de selecciones por confederación ────────────────────────────
# Nombres normalizados (múltiples variantes en español e inglés).
⋮----
EQUIPOS_CONCACAF_HOSTS = {
⋮----
EQUIPOS_EUROPA = {
⋮----
# variantes normalizadas (sin tilde, para _normalizar)
⋮----
EQUIPOS_SUDAMERICA = {
⋮----
EQUIPOS_AFRICA = {
⋮----
EQUIPOS_ASIA = {
⋮----
# ── Heurística de equipo → estadio ────────────────────────────────────────────
⋮----
def _determinar_estadio(equipo_local: str, equipo_visitante: str) -> str
⋮----
"""
    Determina el estadio del Mundial 2026 según los equipos enfrentados.

    Reglas (en orden de prioridad):
      1. México presente        → Estadio Azteca
      2. USA / Estados Unidos   → AT&T Stadium
      3. Canadá                 → BC Place
      4. Default (resto)        → MetLife Stadium
         (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)

    El estadio retornado es una clave de ESTADIOS_WC2026.
    """
norm_local = _normalizar(equipo_local)
norm_visita = _normalizar(equipo_visitante)
ambos = {norm_local, norm_visita}
⋮----
# 1. México → Azteca
⋮----
# 2. USA → AT&T Stadium
⋮----
# 3. Canadá → BC Place
⋮----
# 4. Default (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)
⋮----
# ── Caché SQLite ──────────────────────────────────────────────────────────────
⋮----
def _cache_match_data_get(partido_id: str) -> dict | None
⋮----
"""Lee datos de estadio desde caché SQLite si no expiraron."""
⋮----
row = c.execute(
⋮----
ts = datetime.fromisoformat(row["fecha_consulta"])
⋮----
def _cache_match_data_set(partido_id: str, data: dict)
⋮----
"""Guarda datos de estadio en caché SQLite."""
now = datetime.now().isoformat()
⋮----
def obtener_datos_partido(equipo_local: str, equipo_visitante: str) -> dict | None
⋮----
"""
    Obtiene datos del estadio para un partido del Mundial 2026.

    Usa una heurística equipo→estadio basada en el calendario publicado
    del Mundial 2026 (no depende de APIs externas). Cachea en SQLite 24h.

    Retorna dict con keys: nombre, ciudad, pais, lat, lon, capacidad, altitud_m
    o None si el estadio no está en ESTADIOS_WC2026.
    """
⋮----
partido_id = f"{_normalizar(equipo_local)}_vs_{_normalizar(equipo_visitante)}"
⋮----
# ── 1. Caché ──
cached = _cache_match_data_get(partido_id)
⋮----
# ── 2. Determinar estadio por heurística ──
nombre_estadio = _determinar_estadio(equipo_local, equipo_visitante)
⋮----
data = ESTADIOS_WC2026[nombre_estadio]
estadio_encontrado = {"nombre": nombre_estadio, **data}
⋮----
# ── 3. Cachear y retornar ──
⋮----
# PASO 3 — obtener_clima (OpenWeather + caché SQLite 2h)
⋮----
def _cache_clima_get(lat: float, lon: float) -> dict | None
⋮----
"""Lee clima desde caché SQLite si no expiró."""
⋮----
def _cache_clima_set(lat: float, lon: float, data: dict)
⋮----
"""Guarda clima en caché SQLite."""
⋮----
rlat = round(lat, 4)
rlon = round(lon, 4)
⋮----
def obtener_clima(lat: float, lon: float) -> dict | None
⋮----
"""
    Obtiene clima actual vía OpenWeather.

    GET https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={KEY}&units=metric&lang=es

    Retorna dict con: temp (°C), sensacion_termica, descripcion, humedad_pct, viento_kmh,
    o None en caso de error o sin API key.
    """
⋮----
# ── Caché ──
cached = _cache_clima_get(lat, lon)
⋮----
url = "https://api.openweathermap.org/data/2.5/weather"
params = {
resp = requests.get(url, params=params, timeout=8)
⋮----
raw = resp.json()
main = raw.get("main", {})
wind = raw.get("wind", {})
weather_list = raw.get("weather", [])
⋮----
descripcion = weather_list[0].get("description", "Desconocido") if weather_list else "Desconocido"
# Capitalizar primera letra
descripcion = descripcion[0].upper() + descripcion[1:] if descripcion else "Desconocido"
⋮----
# Convertir viento de m/s a km/h
viento_ms = wind.get("speed", 0)
viento_kmh = round(viento_ms * 3.6, 1)
⋮----
result = {
⋮----
# PASO 4 — get_stadium_weather (combinación)
⋮----
def get_stadium_weather(equipo_local: str, equipo_visitante: str) -> dict | None
⋮----
"""
    Combina datos del estadio con clima en vivo.

    Args:
        equipo_local: nombre del equipo local
        equipo_visitante: nombre del equipo visitante

    Returns:
        dict: {
            estadio, ciudad, pais, capacidad, altitud_m,
            temp, sensacion, descripcion, humedad, viento
        }
        o None si no se encuentra el estadio.
    """
estadio_data = obtener_datos_partido(equipo_local, equipo_visitante)
⋮----
lat = estadio_data.get("lat")
lon = estadio_data.get("lon")
⋮----
clima_data = obtener_clima(lat, lon) if lat is not None and lon is not None else None
````

## File: dashboard/engine/nlp_parser.py
````python
EQUIPOS_FUTBOL = {
⋮----
EQUIPOS_TENIS = {
⋮----
EQUIPOS_BASKET = {
⋮----
SPORT_KEYWORDS = {
⋮----
def extraer_deporte(texto)
⋮----
texto_lower = texto.lower()
⋮----
def extraer_equipos(texto)
⋮----
equipos_encontrados = []
⋮----
todos_equipos = {**EQUIPOS_FUTBOL, **EQUIPOS_TENIS, **EQUIPOS_BASKET}
sorted_keys = sorted(todos_equipos.keys(), key=len, reverse=True)
⋮----
def analizar_prompt(texto)
⋮----
deporte = extraer_deporte(texto)
equipos = extraer_equipos(texto)
⋮----
es_pregunta_general = any(p in texto.lower() for p in [
````

## File: dashboard/engine/odds_analyzer.py
````python
API_BASE = "https://api.the-odds-api.com/v4"
CACHE_TTL = 1800  # 30 minutos — conserva créditos
⋮----
_key_index = 0
_cache: dict = {}  # {liga: {"ts": float, "data": list}}
⋮----
def get_api_key()
⋮----
keys = [k for k in [
⋮----
key = keys[_key_index % len(keys)]
_key_index = (_key_index + 1) % len(keys)
⋮----
def _cache_get(liga: str)
⋮----
entry = _cache.get(liga)
⋮----
def _cache_set(liga: str, data: list)
⋮----
LIGAS_POR_DEPORTE = {
⋮----
def calcular_no_vig(cuotas)
⋮----
total_inversa = sum(1 / c for c in cuotas if c and c > 0)
⋮----
def buscar_partidos(equipos, deporte="soccer")
⋮----
api_key = get_api_key()
⋮----
ligas = LIGAS_POR_DEPORTE.get(deporte, LIGAS_POR_DEPORTE["soccer"])
todos_partidos = []
⋮----
# Devuelve datos en caché si son frescos (ahorra créditos)
cached = _cache_get(liga)
⋮----
partidos_liga = cached
⋮----
url = f"{API_BASE}/sports/{liga}/odds"
params = {
⋮----
resp = requests.get(url, params=params, timeout=8)
⋮----
continue  # Liga sin eventos activos
⋮----
partidos_liga = resp.json()
⋮----
equipos_partido = [
coincide = any(e.lower() in " ".join(equipos_partido) for e in equipos) if equipos else True
⋮----
def analizar_partido(partido)
⋮----
resultado = {
⋮----
bookmakers = partido.get("bookmakers", [])
todas_cuotas_local = []
todas_cuotas_empate = []
todas_cuotas_visitante = []
mejor_local = {"valor": 0, "casa": ""}
mejor_empate = {"valor": 0, "casa": ""}
mejor_visitante = {"valor": 0, "casa": ""}
⋮----
casa = bm.get("title", "Desconocida")
cuotas_h2h = {}
cuotas_totals = {}
⋮----
key = mercado.get("key", "")
⋮----
nombre = apuesta.get("name", "")
precio = apuesta.get("price", 0)
⋮----
local_odds = cuotas_h2h.get(partido.get("home_team"))
empate_odds = cuotas_h2h.get("Draw")
visitante_odds = cuotas_h2h.get(partido.get("away_team"))
⋮----
mejor_local = {"valor": local_odds, "casa": casa}
⋮----
mejor_empate = {"valor": empate_odds, "casa": casa}
⋮----
mejor_visitante = {"valor": visitante_odds, "casa": casa}
⋮----
campos_no_vig = []
probs_cuotas = []
⋮----
probs = calcular_no_vig(probs_cuotas)
⋮----
cuotas_arb = [v["valor"] for v in [
````

## File: dashboard/engine/professional_analyst.py
````python
def _signal(ev_pct, prob_fav)
⋮----
def _es_soccer(partido: dict) -> bool
⋮----
dep = partido.get("deporte", "")
⋮----
def generar_analisis_profesional(partido, modelo_goles, value_bets, surebets)
⋮----
ai = _try_claude(partido, modelo_goles, value_bets, surebets)
⋮----
def _try_claude(partido, modelo_goles, value_bets, surebets)
⋮----
api_key = os.getenv("ANTHROPIC_API_KEY")
⋮----
client = anthropic.Anthropic(api_key=api_key)
local = partido["equipo_local"]
visitante = partido["equipo_visitante"]
probs = partido["probabilidades_no_vig"]
mg = modelo_goles
vb_str = (", ".join(f"{v['resultado'].upper()} EV+{v['ev_porcentaje']}%@{v['cuota']}"
sb_str = f"Sí — retorno {surebets[0]['retorno_porcentaje']}%" if surebets else "No"
prompt = (
response = client.messages.create(
texto = response.content[0].text
probs_dict = partido.get("probabilidades_no_vig", {})
prob_fav = max((probs_dict.get("local") or 0), (probs_dict.get("visitante") or 0))
best_ev = max((v.get("ev_porcentaje", 0) for v in value_bets), default=0)
⋮----
def _analisis_reglas(partido, modelo_goles, value_bets, surebets)
⋮----
soccer = _es_soccer(partido)
⋮----
mejores = partido["mejor_cuota"]
num_casas = len(partido.get("casas", []))
⋮----
prob_local = probs.get("local") or 0
prob_empate = probs.get("empate") or 0
prob_visit = probs.get("visitante") or 0
⋮----
cuota_fav = ((mejores.get("local") or {}).get("valor")
⋮----
cuota_fav = ((mejores.get("visitante") or {}).get("valor")
⋮----
best_vb = (max(value_bets, key=lambda x: x.get("ev_porcentaje", 0))
best_ev = best_vb.get("ev_porcentaje", 0) if best_vb else 0
⋮----
parts = []
⋮----
fuerza = "dominante" if prob_fav > 60 else "moderado"
empate_txt = (f" Empate cotiza {prob_empate:.1f}% — el mercado lo descarta parcialmente."
⋮----
# Modelo de goles solo para fútbol
⋮----
lam_t = modelo_goles.get("lambda_total", 2.2)
lam_l = modelo_goles.get("lambda_local", 1.2)
lam_v = modelo_goles.get("lambda_visitante", 1.0)
prob_over = modelo_goles.get("prob_over_2_5", 52)
⋮----
tipo = "alto voltaje ofensivo — Over recomendable"
⋮----
tipo = "duelo cerrado y defensivo — Under favorecido"
⋮----
tipo = "producción de goles equilibrada"
⋮----
sb = surebets[0]
⋮----
ref = f"{favorito}" if favorito else "mercados alternativos"
````

## File: dashboard/engine/scheduler.py
````python
log = logging.getLogger("hermes.scheduler")
_scheduler = None
_last_run = {"predicciones": None, "resultados": None}
⋮----
def iniciar_scheduler(app_state)
⋮----
_scheduler = BackgroundScheduler(timezone="America/Santiago")
⋮----
def detener_scheduler()
⋮----
def ejecutar_predicciones_ahora(app_state)
⋮----
def ejecutar_resultados_ahora(app_state)
⋮----
def estado_scheduler()
⋮----
jobs = []
⋮----
next_run = job.next_run_time
⋮----
def _job_predicciones(app_state)
⋮----
count = 0
⋮----
analizado = analizar_partido(p)
surebets = detectar_surebets(analizado)
value_bets = calcular_valor_esperado(analizado)
modelo = calcular_modelo_goles(analizado)
analisis = generar_analisis_profesional(analizado, modelo, value_bets, surebets)
⋮----
probs = analizado.get("probabilidades_no_vig", {})
prediccion = max(["local", "empate", "visitante"],
⋮----
msg = f"{count} predicciones guardadas"
⋮----
def _job_resultados(app_state)
⋮----
pendientes = obtener_predicciones_pendientes()
⋮----
resultados = obtener_resultados_recientes(dias=3)
res_map = {r["id"]: r for r in resultados}
⋮----
actualizados = 0
⋮----
pid = pred.get("partido_id")
⋮----
r = res_map[pid]
acertada = 1 if r["resultado"] == pred.get("prediccion") else 0
⋮----
msg = f"{actualizados}/{len(pendientes)} resultados actualizados"
````

## File: dashboard/engine/scores_fetcher.py
````python
API_BASE = "https://api.the-odds-api.com/v4"
_cache: dict = {}
CACHE_TTL = 3600
⋮----
LIGAS = [
⋮----
def obtener_resultados_recientes(dias=2)
⋮----
api_key = os.getenv("ODDS_API_KEY_PRIMARY")
⋮----
resultados = []
⋮----
key = f"{liga}_{dias}"
⋮----
resp = requests.get(
⋮----
parsed = _parsear(resp.json())
⋮----
def _parsear(eventos)
⋮----
out = []
⋮----
scores = ev.get("scores") or []
score_map = {}
⋮----
local = ev.get("home_team", "")
visitante = ev.get("away_team", "")
sl = score_map.get(local)
sv = score_map.get(visitante)
⋮----
resultado = "local"
⋮----
resultado = "visitante"
⋮----
resultado = "empate"
````

## File: dashboard/engine/surebet.py
````python
def detectar_surebets(partido_analizado)
⋮----
casas = partido_analizado.get("casas", [])
⋮----
# Global best odds per outcome across ALL bookmakers (O(n) instead of O(n²))
mejor = {
⋮----
val = casa.get(key) or 0.0
⋮----
activas = [(k, v) for k, v in mejor.items() if v["valor"] > 0]
⋮----
margen = sum(1.0 / v["valor"] for _, v in activas)
⋮----
retorno = round((1.0 / margen - 1) * 100, 2)
inversion = 10000
casas_usadas = list(dict.fromkeys(v["casa"] for _, v in activas))
stakes = [round(inversion / v["valor"] / margen, 2) for _, v in activas]
⋮----
def calcular_valor_esperado(partido_analizado, bankroll=100000)
⋮----
ops = []
probs = partido_analizado.get("probabilidades_no_vig", {})
mejores = partido_analizado.get("mejor_cuota", {})
⋮----
prob = probs.get(resultado)
mejor = mejores.get(resultado)
cuota = mejor.get("valor") if isinstance(mejor, dict) else mejor
⋮----
ev = round((cuota * prob / 100 - 1) * 100, 2)
⋮----
stake_kelly = round((cuota * prob / 100 - 1) / (cuota - 1) * bankroll * 0.25, 2)
````

## File: dashboard/engine/team_info.py
````python
_weather_cache: dict = {}
_WEATHER_TTL = 3600
⋮----
WEATHER_DESC = {
⋮----
EQUIPOS_INFO: dict = {
⋮----
# ── Chile ─────────────────────────────────────────────────────────────────
⋮----
# ── España ────────────────────────────────────────────────────────────────
⋮----
# ── Inglaterra ────────────────────────────────────────────────────────────
⋮----
# ── Italia ────────────────────────────────────────────────────────────────
⋮----
# ── Alemania ──────────────────────────────────────────────────────────────
⋮----
# ── Francia ───────────────────────────────────────────────────────────────
⋮----
# ── Portugal ──────────────────────────────────────────────────────────────
⋮----
# ── Argentina ─────────────────────────────────────────────────────────────
⋮----
# ── NBA ───────────────────────────────────────────────────────────────────
⋮----
ALIASES: dict = {
⋮----
# Barcelona
⋮----
# Madrid
⋮----
# England
⋮----
# Italy
⋮----
# Germany
⋮----
# France
⋮----
# Chile
⋮----
# Argentina
⋮----
# NBA
⋮----
def obtener_info_equipo(nombre: str) -> dict | None
⋮----
key = nombre.lower().strip()
⋮----
# Partial match
⋮----
def obtener_clima(lat: float, lon: float) -> dict | None
⋮----
cache_key = f"{round(lat,2)},{round(lon,2)}"
cached = _weather_cache.get(cache_key)
⋮----
url = (
resp = requests.get(url, timeout=5)
⋮----
raw = resp.json().get("current", {})
code = raw.get("weather_code", 0)
result = {
````

## File: dashboard/templates/dashboard.html
````html
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<title>Mundial 2026 — HUD Táctico</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   MUNDIAL 2026 — HUD TÁCTICO · DARK MILITARY PRO
   Grid 3-columnas · Paneles hexagonales · Neón
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-panel:   #0d0d1a;
  --bg-surface: #111122;
  --border:     #1c1c2e;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.06);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.06);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, -apple-system, sans-serif;
  --font-mono:  'JetBrains Mono', 'Cascadia Code', monospace;
  --clip:       polygon(8px 0, calc(100% - 8px) 0, 100% 8px, 100% calc(100% - 8px), calc(100% - 8px) 100%, 8px 100%, 0 calc(100% - 8px), 0 8px);
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:13px;line-height:1.45;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}

/* ── DOT GRID BACKGROUND ── */
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image: radial-gradient(rgba(0,212,255,.04) 0.8px, transparent 0.8px);
  background-size: 24px 24px;
}

/* ── SCANLINE OVERLAY ── */
body::after{
  content:'';position:fixed;inset:0;z-index:9999;pointer-events:none;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0,0,0,.03) 2px,
    rgba(0,0,0,.03) 4px
  );
  opacity:.4;
}

/* ═══════════ HEADER ═══════════ */
#header{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.94);
  backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.header-inner{
  max-width:1600px;margin:0 auto;
  display:flex;align-items:center;justify-content:space-between;
  height:48px;gap:12px;padding:0 8px;
}
.header-title{
  font-size:11px;font-weight:800;letter-spacing:2px;
  color:var(--cyan);text-transform:uppercase;
  font-family:var(--font-mono);
  text-shadow:0 0 12px rgba(0,212,255,.3);
}
.header-links{display:flex;gap:8px;align-items:center}
.header-links a{
  color:var(--text-3);text-decoration:none;font-size:10px;
  font-weight:600;padding:4px 10px;border-radius:4px;
  transition:all .15s;letter-spacing:.4px;
  border:1px solid transparent;
}
.header-links a:hover{color:var(--cyan);border-color:var(--border)}
.header-links a.active{color:var(--cyan);border-color:rgba(0,212,255,.25);background:var(--cyan-dim)}
.live-dot{
  display:inline-block;width:7px;height:7px;border-radius:50%;
  background:var(--green);margin-right:6px;
  box-shadow:0 0 8px rgba(0,255,136,.6);
  animation:liveDotPulse 1.5s ease-in-out infinite;
}
@keyframes liveDotPulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.7)}}

/* ═══════════ MAIN GRID ═══════════ */
#main{
  padding:60px 12px 32px;
  max-width:1600px;margin:0 auto;
  position:relative;z-index:1;
}
.dashboard-grid{
  display:grid;
  grid-template-columns:280px 1fr 300px;
  grid-template-rows:auto auto;
  gap:10px;
  grid-template-areas:
    "stadiums bracket surebets"
    "teams    performance topodds";
}
@media (max-width: 1199px){
  .dashboard-grid{
    grid-template-columns:1fr 1fr;
    grid-template-areas:
      "bracket bracket"
      "stadiums surebets"
      "teams topodds"
      "performance performance";
  }
}
@media (max-width: 767px){
  #main{padding:56px 6px 24px}
  .dashboard-grid{grid-template-columns:1fr;gap:8px}
  .dashboard-grid > *{grid-area:unset!important}
  .header-title{font-size:9px;letter-spacing:1px}
}

/* ═══════════ PANELS ═══════════ */
.panel{
  background:var(--bg-panel);
  border:1px solid var(--border);
  clip-path:var(--clip);
  padding:14px 12px;
  position:relative;
  overflow:hidden;
  transition:border-color .25s,box-shadow .25s;
}
.panel::before{
  content:'';position:absolute;inset:0;
  border:1px solid transparent;
  clip-path:var(--clip);
  transition:border-color .3s;
  pointer-events:none;z-index:0;
}
.panel:hover{border-color:var(--cyan-mid);box-shadow:0 0 20px rgba(0,212,255,.06)}
.panel:hover::before{border-color:rgba(0,212,255,.18)}
.panel-title{
  font-size:8px;text-transform:uppercase;letter-spacing:1.5px;
  color:var(--cyan);font-weight:700;margin-bottom:10px;
  padding-bottom:6px;border-bottom:1px solid rgba(0,212,255,.1);
  display:flex;align-items:center;gap:6px;position:relative;z-index:1;
}
.panel-title .title-icon{font-size:12px}
.panel-body{position:relative;z-index:1}

/* ── Grid area assignments ── */
.panel-stadiums{grid-area:stadiums}
.panel-bracket{grid-area:bracket}
.panel-surebets{grid-area:surebets}
.panel-valuebets{grid-area:surebets;margin-top:0} /* stacked under surebets */
.panel-teams{grid-area:teams}
.panel-performance{grid-area:performance}
.panel-topodds{grid-area:topodds}

/* ═══════════ SVG CIRCUIT LINES ═══════════ */
.circuit-svg{
  position:absolute;inset:0;pointer-events:none;z-index:0;
  overflow:visible;
}
.circuit-line{
  fill:none;stroke:rgba(0,212,255,.12);
  stroke-width:1;stroke-dasharray:8 4;
  animation:circuitFlow 3s linear infinite;
}
.circuit-dot{
  fill:var(--cyan);
  filter:drop-shadow(0 0 4px rgba(0,212,255,.8));
  animation:circuitDotTravel 3s linear infinite;
}
@keyframes circuitFlow{to{stroke-dashoffset:-24}}
@keyframes circuitDotTravel{
  0%{offset-distance:0%}
  100%{offset-distance:100%}
}
.node-pulse{
  fill:var(--cyan);
  animation:nodePulse 2s ease-in-out infinite;
}
@keyframes nodePulse{0%,100%{r:3;opacity:.6}50%{r:5;opacity:1}}

/* ═══════════ BRACKET GRUPOS ═══════════ */
.bracket-grid{
  display:grid;
  grid-template-columns:repeat(4,1fr);
  gap:6px;
}
@media (max-width: 767px){.bracket-grid{grid-template-columns:repeat(2,1fr)}}
.group-card{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:6px;padding:6px 7px;cursor:pointer;
  transition:border-color .2s,box-shadow .2s,transform .15s;
  text-decoration:none;color:inherit;display:block;
  opacity:0;transform:translateY(8px);
  animation:bootIn .4s ease-out forwards;
}
.group-card:hover{border-color:var(--cyan);box-shadow:0 0 14px rgba(0,212,255,.1);transform:translateY(-1px)}
.group-card:nth-child(1){animation-delay:0s}
.group-card:nth-child(2){animation-delay:.03s}
.group-card:nth-child(3){animation-delay:.06s}
.group-card:nth-child(4){animation-delay:.09s}
.group-card:nth-child(5){animation-delay:.12s}
.group-card:nth-child(6){animation-delay:.15s}
.group-card:nth-child(7){animation-delay:.18s}
.group-card:nth-child(8){animation-delay:.21s}
.group-card:nth-child(9){animation-delay:.24s}
.group-card:nth-child(10){animation-delay:.27s}
.group-card:nth-child(11){animation-delay:.30s}
.group-card:nth-child(12){animation-delay:.33s}
.group-card:nth-child(13){animation-delay:.36s}
.group-card:nth-child(14){animation-delay:.39s}
.group-card:nth-child(15){animation-delay:.42s}
.group-card:nth-child(16){animation-delay:.45s}

@keyframes bootIn{
  from{opacity:0;transform:translateY(8px)}
  to{opacity:1;transform:translateY(0)}
}

.group-label{
  font-size:8px;font-weight:800;letter-spacing:1px;
  color:var(--cyan);margin-bottom:4px;font-family:var(--font-mono);
  border-bottom:1px solid rgba(0,212,255,.1);padding-bottom:3px;
}
.group-team{
  display:flex;align-items:center;gap:4px;
  font-size:10px;font-weight:600;color:var(--text-2);
  padding:1.5px 0;
}
.group-team .gt-flag{font-size:12px;flex-shrink:0;display:inline-block;transform-origin:left center;animation:miniFlagWave 2s ease-in-out infinite}
.group-team:nth-child(2) .gt-flag{animation-delay:0s}
.group-team:nth-child(3) .gt-flag{animation-delay:.15s}
.group-team:nth-child(4) .gt-flag{animation-delay:.3s}
@keyframes miniFlagWave{
  0%,100%{transform:rotate(0deg) skewX(0deg)}
  25%{transform:rotate(1.5deg) skewX(-1.5deg)}
  75%{transform:rotate(-1.5deg) skewX(1.5deg)}
}
.group-team .gt-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.group-team.eliminated{color:var(--text-4);text-decoration:line-through;opacity:.5}
.group-team.qualified{color:var(--green)}

/* ═══════════ STADIUM CARDS ═══════════ */
.stadium-list{display:flex;flex-direction:column;gap:5px;max-height:440px;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--border) transparent}
.stadium-mini{
  display:flex;align-items:center;gap:8px;
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:5px;padding:7px 8px;
  transition:border-color .15s;
}
.stadium-mini:hover{border-color:var(--cyan-mid)}
.stadium-mini .sm-flag{font-size:16px;flex-shrink:0}
.stadium-mini .sm-info{flex:1;min-width:0}
.stadium-mini .sm-name{font-size:10.5px;font-weight:700;color:var(--text-1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stadium-mini .sm-city{font-size:8.5px;color:var(--text-3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stadium-mini .sm-temp{font-size:14px;font-weight:700;color:var(--white);font-family:var(--font-mono);flex-shrink:0;text-align:right;min-width:40px}
.stadium-mini .sm-alt-warn{
  display:inline-block;padding:1px 5px;border-radius:6px;
  font-size:7px;font-weight:700;background:var(--red-dim);
  color:var(--red);margin-top:2px;
}

/* ═══════════ SUREBETS PANEL ═══════════ */
.surebet-list{display:flex;flex-direction:column;gap:4px}
.surebet-item{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.15);
  border-radius:5px;padding:8px 9px;
  text-decoration:none;color:inherit;display:block;
  transition:border-color .15s,box-shadow .15s;
}
.surebet-item:hover{border-color:rgba(0,255,136,.3);box-shadow:0 0 12px rgba(0,255,136,.06)}
.surebet-item .sb-teams{font-size:11px;font-weight:700;color:var(--text-1);margin-bottom:3px}
.surebet-item .sb-meta{display:flex;justify-content:space-between;align-items:center}
.surebet-item .sb-ret{font-size:15px;font-weight:800;color:var(--green);font-family:var(--font-mono)}
.surebet-item .sb-casas{font-size:8px;color:var(--text-3);text-align:right;max-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* ═══════════ VALUE BETS PANEL ═══════════ */
.value-list{display:flex;flex-direction:column;gap:4px}
.value-item{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.12);
  border-radius:5px;padding:7px 9px;
  text-decoration:none;color:inherit;display:block;
  transition:border-color .15s;
}
.value-item:hover{border-color:rgba(0,212,255,.25)}
.value-item .vb-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:2px}
.value-item .vb-team{font-size:10.5px;font-weight:700;color:var(--text-1)}
.value-item .vb-ev{font-size:13px;font-weight:800;color:var(--cyan);font-family:var(--font-mono)}
.value-item .vb-sub{font-size:8px;color:var(--text-3)}
.value-item .vb-sub span{color:var(--text-2)}

/* ═══════════ TEAMS GRID ═══════════ */
.teams-grid{
  display:grid;grid-template-columns:repeat(6,1fr);gap:4px;
  max-height:340px;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--border) transparent
}
@media (max-width: 767px){.teams-grid{grid-template-columns:repeat(3,1fr)}}
.team-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:4px;padding:5px 4px;text-align:center;cursor:pointer;
  transition:border-color .15s,transform .1s;
  text-decoration:none;color:inherit;display:flex;flex-direction:column;align-items:center;gap:2px;
}
.team-chip:hover{border-color:var(--cyan);transform:scale(1.04)}
.team-chip .tc-flag{font-size:18px;line-height:1}
.team-chip .tc-name{font-size:7.5px;font-weight:600;color:var(--text-2);line-height:1.1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%}

/* ═══════════ PERFORMANCE BARS ═══════════ */
.perf-list{display:flex;flex-direction:column;gap:4px}
.perf-row{display:flex;align-items:center;gap:6px}
.perf-rank{width:18px;text-align:right;font-size:9px;font-weight:700;color:var(--text-3);font-family:var(--font-mono);flex-shrink:0}
.perf-flag{font-size:12px;flex-shrink:0}
.perf-name{width:90px;font-size:9.5px;font-weight:600;color:var(--text-2);flex-shrink:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.perf-track{flex:1;height:16px;background:#1a1a28;border-radius:4px;overflow:hidden;border:1px solid var(--border)}
.perf-bar{
  height:100%;border-radius:3px;display:flex;align-items:center;
  padding-left:6px;font-size:8.5px;font-weight:700;color:#fff;
  font-family:var(--font-mono);transition:width .6s ease;
  min-width:fit-content;
}
.perf-pct{width:40px;text-align:right;font-size:10px;font-weight:700;color:var(--text-1);font-family:var(--font-mono);flex-shrink:0}

/* ═══════════ TOP ODDS ═══════════ */
.odds-mini-list{display:flex;flex-direction:column;gap:4px}
.odds-mini{
  display:flex;align-items:center;gap:6px;
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:4px;padding:6px 8px;
  text-decoration:none;color:inherit;
  transition:border-color .15s;
}
.odds-mini:hover{border-color:var(--cyan-mid)}
.odds-mini .om-teams{flex:1;min-width:0;font-size:9.5px;font-weight:600;color:var(--text-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.odds-mini .om-odds{font-size:12px;font-weight:700;color:var(--green);font-family:var(--font-mono);flex-shrink:0}

/* ═══════════ LOADING / EMPTY ═══════════ */
.loading-state{text-align:center;padding:20px;color:var(--text-4);font-size:10px}
.spinner-small{
  display:inline-block;width:16px;height:16px;
  border:1.5px solid var(--border);border-top-color:var(--cyan);
  border-radius:50%;animation:spin .6s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}
.empty-state{text-align:center;padding:14px;color:var(--text-4);font-size:9.5px}

/* ═══════════ MOBILE TABS ═══════════ */
@media (max-width: 767px){
  .mobile-tabs{display:flex;gap:4px;overflow-x:auto;padding:4px 0 8px;scrollbar-width:none}
  .mobile-tabs::-webkit-scrollbar{display:none}
  .tab-btn{
    flex-shrink:0;padding:6px 12px;border-radius:14px;
    border:1px solid var(--border);background:var(--bg-surface);
    color:var(--text-3);font-size:9.5px;font-weight:700;
    font-family:var(--font);cursor:pointer;transition:all .15s;
    text-transform:uppercase;letter-spacing:.5px;
  }
  .tab-btn.active{background:var(--cyan-dim);border-color:var(--cyan);color:var(--cyan)}
  .dashboard-grid > .panel{display:none}
  .dashboard-grid > .panel.active{display:block}
  .panel-bracket{display:block!important} /* bracket always visible */
}
@media (min-width: 768px){.mobile-tabs{display:none}}

/* ═══════════ FOOTER ═══════════ */
.footer{
  padding:16px 12px 24px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1600px;margin:0 auto;position:relative;z-index:1;
  font-size:9px;color:var(--text-3);
}
.footer a{color:var(--cyan);text-decoration:none}

/* ═══════════ STACKED PANELS (DERECHA) ═══════════ */
.panel-surebets-stack{display:flex;flex-direction:column;gap:10px;grid-area:surebets}
.panel-surebets-stack > .panel{margin:0}
</style>
</head>
<body>

<!-- ═══════ HEADER ═══════ -->
<header id="header">
  <div class="header-inner">
    <div class="header-title">⚽ MUNDIAL 2026 — SISTEMA DE ANÁLISIS TÁCTICO</div>
    <div class="header-links">
      <a href="/">← Partidos</a>
      <a href="/dashboard" class="active">Dashboard</a>
    </div>
  </div>
</header>

<!-- ═══════ MOBILE TABS ═══════ -->
<nav class="mobile-tabs" id="mobileTabs">
  <button class="tab-btn active" data-panel="panel-bracket">Bracket</button>
  <button class="tab-btn" data-panel="panel-surebets-stack">Surebets</button>
  <button class="tab-btn" data-panel="panel-stadiums">Estadios</button>
  <button class="tab-btn" data-panel="panel-teams">Equipos</button>
  <button class="tab-btn" data-panel="panel-performance">Rendimiento</button>
</nav>

<!-- ═══════ MAIN GRID ═══════ -->
<main id="main">
  <div class="dashboard-grid" id="dashboardGrid">

    <!-- ── ESTADIOS (izq arriba) ── -->
    <div class="panel panel-stadiums" id="panelStadiums">
      <div class="panel-title"><span class="title-icon">🏟️</span> Estadios · Clima · Altura</div>
      <div class="panel-body stadium-list" id="stadiumList">
        <div class="loading-state"><div class="spinner-small"></div> Cargando estadios…</div>
      </div>
    </div>

    <!-- ── BRACKET GRUPOS (centro) ── -->
    <div class="panel panel-bracket" id="panelBracket">
      <div class="panel-title"><span class="title-icon">🏆</span> Grupos Mundial · Fase Inicial</div>
      <div class="panel-body bracket-grid" id="bracketGrid">
        <div class="loading-state"><div class="spinner-small"></div> Cargando grupos…</div>
      </div>
    </div>

    <!-- ── SUREBETS + VALUE BETS (derecha) ── -->
    <div class="panel-surebets-stack" id="panelSurebetsStack">
      <div class="panel" id="panelSurebets">
        <div class="panel-title"><span class="title-icon">💎</span> Surebets Activos</div>
        <div class="panel-body surebet-list" id="surebetList">
          <div class="loading-state"><div class="spinner-small"></div> Buscando surebets…</div>
        </div>
      </div>
      <div class="panel" id="panelValueBets">
        <div class="panel-title"><span class="title-icon">📈</span> Value Bets EV+</div>
        <div class="panel-body value-list" id="valueList">
          <div class="loading-state"><div class="spinner-small"></div> Calculando EV…</div>
        </div>
      </div>
    </div>

    <!-- ── EQUIPOS (izq abajo) ── -->
    <div class="panel panel-teams" id="panelTeams">
      <div class="panel-title"><span class="title-icon">👥</span> Equipos · 48 Selecciones</div>
      <div class="panel-body teams-grid" id="teamsGrid">
        <div class="loading-state"><div class="spinner-small"></div> Cargando equipos…</div>
      </div>
    </div>

    <!-- ── RENDIMIENTO (abajo centro) ── -->
    <div class="panel panel-performance" id="panelPerformance">
      <div class="panel-title"><span class="title-icon">📊</span> Rendimiento · Top Favoritos</div>
      <div class="panel-body perf-list" id="perfList">
        <div class="loading-state"><div class="spinner-small"></div> Calculando rendimiento…</div>
      </div>
    </div>

    <!-- ── TOP CUOTAS (abajo derecha) ── -->
    <div class="panel panel-topodds" id="panelTopOdds">
      <div class="panel-title"><span class="title-icon">🏷️</span> Top Cuotas Ahora</div>
      <div class="panel-body odds-mini-list" id="oddsList">
        <div class="loading-state"><div class="spinner-small"></div> Cargando cuotas…</div>
      </div>
    </div>

  </div>
</main>

<footer class="footer">
  🔞 +18 · Juego responsable · Sitio informativo — no ejecuta apuestas ·
  <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
</footer>

<!-- ═══════ SVG CIRCUIT LINES ═══════ -->
<svg style="position:fixed;inset:0;pointer-events:none;z-index:0;width:100%;height:100%" id="circuitSvg">
  <defs>
    <filter id="glowLine">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
</svg>

<script>
/* ════════════════════════════════════════════════════
   DASHBOARD TÁCTICO — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG EMOJI ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

const COUNTRY_TO_FLAG_QUICK = {
  "Mexico":"🇲🇽","Netherlands":"🇳🇱","Senegal":"🇸🇳",
  "Canada":"🇨🇦","Denmark":"🇩🇰","Iran":"🇮🇷",
  "USA":"🇺🇸","Germany":"🇩🇪","Japan":"🇯🇵",
  "Argentina":"🇦🇷","Portugal":"🇵🇹","Morocco":"🇲🇦",
  "Brazil":"🇧🇷","Croatia":"🇭🇷","South Korea":"🇰🇷",
  "England":"🏴","Uruguay":"🇺🇾","Nigeria":"🇳🇬",
  "France":"🇫🇷","Colombia":"🇨🇴","Saudi Arabia":"🇸🇦",
  "Spain":"🇪🇸","Ecuador":"🇪🇨","Australia":"🇦🇺",
  "Italy":"🇮🇹","Chile":"🇨🇱","Egypt":"🇪🇬",
  "Belgium":"🇧🇪","Switzerland":"🇨🇭","Tunisia":"🇹🇳",
  "Austria":"🇦🇹","Serbia":"🇷🇸","Cameroon":"🇨🇲",
  "Scotland":"🏴","Poland":"🇵🇱","Algeria":"🇩🇿",
  "Sweden":"🇸🇪","Peru":"🇵🇪","Ivory Coast":"🇨🇮",
  "Turkey":"🇹🇷","Ukraine":"🇺🇦","Costa Rica":"🇨🇷",
  "Hungary":"🇭🇺","Paraguay":"🇵🇾","New Zealand":"🇳🇿",
  "Norway":"🇳🇴","Greece":"🇬🇷","DR Congo":"🇨🇩",
};

function flagFor(name) {
  if (!name) return '🏳️';
  if (COUNTRY_TO_FLAG_QUICK[name]) return COUNTRY_TO_FLAG_QUICK[name];
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

/* ── HELPERS ── */
function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}
function slugify(team) {
  if (!team) return '';
  return team.toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}
function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}
function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

/* ═══════════ DATA FETCHING ═══════════ */
async function fetchDashboard() {
  const resp = await fetch('/api/dashboard');
  return resp.json();
}
async function fetchMatchesDay() {
  const resp = await fetch('/api/mundial/hoy');
  return resp.json();
}

/* ═══════════ RENDER: BRACKET ═══════════ */
function renderBracket(bracket) {
  const grid = $('#bracketGrid');
  let h = '';
  bracket.forEach(g => {
    h += '<div class="group-card" data-grupo="' + g.grupo + '">';
    h += '<div class="group-label">GRUPO ' + g.grupo + '</div>';
    g.equipos.forEach(eq => {
      const slug = slugify(eq);
      h += '<div class="group-team" onclick="event.stopPropagation();window.location=\'/partido/' + slug + '-vs-\'">';
      h += '<span class="gt-flag">' + flagFor(eq) + '</span>';
      h += '<span class="gt-name">' + esc(eq) + '</span>';
      h += '</div>';
    });
    h += '</div>';
  });
  grid.innerHTML = h;
}

/* ═══════════ RENDER: STADIUMS ═══════════ */
function renderStadiums(stadiums) {
  const list = $('#stadiumList');
  let h = '';
  stadiums.forEach(s => {
    const alt = s.altitud_m;
    const temp = s.clima && s.clima.temp != null ? Math.round(s.clima.temp) + '°C' : '—';
    const warn = alt > 1000 ? '<span class="sm-alt-warn">⚠ ' + alt + 'm</span>' : '';
    h += '<div class="stadium-mini">';
    h += '<span class="sm-flag">🏟️</span>';
    h += '<div class="sm-info">';
    h += '<div class="sm-name">' + esc(s.nombre) + '</div>';
    h += '<div class="sm-city">' + esc(s.ciudad) + ', ' + esc(s.pais) + warn + '</div>';
    h += '</div>';
    h += '<span class="sm-temp">' + temp + '</span>';
    h += '</div>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: SUREBETS ═══════════ */
function renderSurebets(partidos) {
  const list = $('#surebetList');
  const allSurebets = [];
  partidos.forEach(p => {
    (p.surebets || []).forEach(sb => {
      allSurebets.push({partido:p, surebet:sb});
    });
  });
  allSurebets.sort((a,b) => (b.surebet.retorno_porcentaje||0) - (a.surebet.retorno_porcentaje||0));

  if (!allSurebets.length) {
    list.innerHTML = '<div class="empty-state">No se detectaron surebets ahora</div>';
    return;
  }
  let h = '';
  allSurebets.slice(0,8).forEach(item => {
    const p = item.partido;
    const sb = item.surebet;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="surebet-item">';
    h += '<div class="sb-teams">' + flagFor(p.equipo_local) + ' ' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' ' + flagFor(p.equipo_visitante) + '</div>';
    h += '<div class="sb-meta">';
    h += '<span class="sb-ret">💎 +' + fmtNum(sb.retorno_porcentaje,2) + '%</span>';
    h += '<span class="sb-casas">' + esc((sb.casas_usadas||[]).join(', ') || '—') + '</span>';
    h += '</div>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: VALUE BETS ═══════════ */
function renderValueBets(partidos) {
  const list = $('#valueList');
  const allVB = [];
  partidos.forEach(p => {
    (p.value_bets || []).forEach(vb => {
      allVB.push({partido:p, vb:vb});
    });
  });
  allVB.sort((a,b) => (b.vb.ev_porcentaje||0) - (a.vb.ev_porcentaje||0));

  if (!allVB.length) {
    list.innerHTML = '<div class="empty-state">No hay oportunidades EV+ ahora</div>';
    return;
  }
  let h = '';
  allVB.slice(0,5).forEach(item => {
    const p = item.partido;
    const vb = item.vb;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="value-item">';
    h += '<div class="vb-header">';
    h += '<span class="vb-team">' + esc(vb.resultado || '—') + ' @ ' + vb.cuota + '</span>';
    h += '<span class="vb-ev">+' + fmtNum(vb.ev_porcentaje,2) + '%</span>';
    h += '</div>';
    h += '<div class="vb-sub">' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' · <span>' + esc(vb.casa || '—') + '</span></div>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: TEAMS GRID ═══════════ */
function renderTeams(bracket) {
  const grid = $('#teamsGrid');
  const seen = new Set();
  const teams = [];
  bracket.forEach(g => {
    g.equipos.forEach(eq => {
      if (!seen.has(eq)) { seen.add(eq); teams.push(eq); }
    });
  });
  teams.sort();
  let h = '';
  teams.forEach(t => {
    const slug = slugify(t);
    h += '<a href="/partido/' + slug + '-vs-" class="team-chip">';
    h += '<span class="tc-flag">' + flagFor(t) + '</span>';
    h += '<span class="tc-name">' + esc(t) + '</span>';
    h += '</a>';
  });
  grid.innerHTML = h;
}

/* ═══════════ RENDER: PERFORMANCE ═══════════ */
function renderPerformance(partidos, continenteMap, continenteColors, continenteNames) {
  const list = $('#perfList');
  // Calcula probabilidad promedio de ganar de cuotas
  const teamProbs = {};
  partidos.forEach(p => {
    const probs = p.probabilidades_no_vig || {};
    [p.equipo_local, p.equipo_visitante].forEach(t => {
      if (!t) return;
      if (!teamProbs[t]) teamProbs[t] = {total:0,count:0};
      const prob = t === p.equipo_local ? (probs.local || 0) : (probs.visitante || 0);
      teamProbs[t].total += prob;
      teamProbs[t].count += 1;
    });
  });
  const ranked = Object.entries(teamProbs)
    .map(([name,data]) => ({name, avg:data.total/data.count}))
    .sort((a,b) => b.avg - a.avg)
    .slice(0,10);

  if (!ranked.length) {
    list.innerHTML = '<div class="empty-state">Sin datos de rendimiento disponibles</div>';
    return;
  }

  const max = ranked[0].avg;
  let h = '';
  ranked.forEach((t,i) => {
    const pct = Math.round(t.avg);
    const continent = continenteMap[t.name] || 'europe';
    const color = continenteColors[continent] || '#00d4ff';
    h += '<div class="perf-row">';
    h += '<span class="perf-rank">' + (i+1) + '</span>';
    h += '<span class="perf-flag">' + flagFor(t.name) + '</span>';
    h += '<span class="perf-name">' + esc(t.name) + '</span>';
    h += '<div class="perf-track"><div class="perf-bar" style="width:' + (max>0?(t.avg/max*100):0) + '%;background:linear-gradient(90deg,' + color + '88,' + color + ')">' + (pct>30?pct+'%':'') + '</div></div>';
    h += '<span class="perf-pct">' + pct + '%</span>';
    h += '</div>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: TOP ODDS ═══════════ */
function renderTopOdds(partidos) {
  const list = $('#oddsList');
  // Mejor cuota por partido (la más alta de las 3)
  const odds = [];
  partidos.forEach(p => {
    const mc = p.mejor_cuota || {};
    const best = Math.max(mc.local?.valor||0, mc.empate?.valor||0, mc.visitante?.valor||0);
    if (best > 0) odds.push({partido:p, best});
  });
  odds.sort((a,b) => b.best - a.best);

  if (!odds.length) {
    list.innerHTML = '<div class="empty-state">Sin cuotas disponibles</div>';
    return;
  }
  let h = '';
  odds.slice(0,8).forEach(o => {
    const p = o.partido;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="odds-mini">';
    h += '<span class="om-teams">' + flagFor(p.equipo_local) + ' ' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' ' + flagFor(p.equipo_visitante) + '</span>';
    h += '<span class="om-odds">' + o.best + '</span>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ CIRCUIT LINES ═══════════ */
function drawCircuitLines() {
  const svg = $('#circuitSvg');
  const bracket = $('#panelBracket');
  const stadiums = $('#panelStadiums');
  const surebets = $('#panelSurebetsStack');
  const teams = $('#panelTeams');
  const performance = $('#panelPerformance');
  const topOdds = $('#panelTopOdds');

  if (!bracket) return;

  const br = bracket.getBoundingClientRect();
  const cx = br.left + br.width/2;
  const cy = br.top + br.height/2;

  const panels = [
    {el:stadiums, side:'left', top:true},
    {el:surebets, side:'right', top:true},
    {el:teams, side:'left', top:false},
    {el:performance, side:'center', top:false},
    {el:topOdds, side:'right', top:false},
  ];

  let svgInner = '';
  panels.forEach(({el,side}) => {
    if (!el) return;
    const r = el.getBoundingClientRect();
    let tx, ty;
    if (side === 'left') { tx = r.right; ty = r.top + r.height/2; }
    else if (side === 'right') { tx = r.left; ty = r.top + r.height/2; }
    else { tx = r.left + r.width/2; ty = r.top; }

    svgInner += '<line x1="' + cx + '" y1="' + cy + '" x2="' + tx + '" y2="' + ty + '" class="circuit-line" filter="url(#glowLine)"/>';
    svgInner += '<circle cx="' + tx + '" cy="' + ty + '" r="3" class="node-pulse"/>';
  });
  // Node at bracket center
  svgInner += '<circle cx="' + cx + '" cy="' + cy + '" r="4" class="node-pulse" style="animation-delay:.5s"/>';

  svg.innerHTML = '<defs><filter id="glowLine"><feGaussianBlur stdDeviation="2" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>' + svgInner;
}

/* ═══════════ MOBILE TABS ═══════════ */
function initMobileTabs() {
  const tabs = $$('.tab-btn');
  tabs.forEach(btn => {
    btn.addEventListener('click', () => {
      tabs.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const panelId = btn.dataset.panel;
      $$('.dashboard-grid > .panel, .dashboard-grid > .panel-surebets-stack').forEach(p => {
        p.classList.remove('active');
      });
      const panel = document.getElementById(panelId);
      if (panel) panel.classList.add('active');
      // Always show bracket
      $('#panelBracket').classList.add('active');
    });
  });
}

/* ═══════════ INIT ═══════════ */
(async () => {
  try {
    const [dashData, matchData] = await Promise.all([
      fetchDashboard(),
      fetchMatchesDay(),
    ]);

    if (dashData.ok) {
      renderBracket(dashData.bracket);
      renderStadiums(dashData.stadiums);
      renderTeams(dashData.bracket);
    }

    if (matchData.ok && matchData.partidos) {
      renderSurebets(matchData.partidos);
      renderValueBets(matchData.partidos);
      renderTopOdds(matchData.partidos);
      if (dashData.ok) {
        renderPerformance(matchData.partidos, dashData.continente_map, dashData.continente_colors, dashData.continente_names);
      }
    }
  } catch(e) {
    console.error('Dashboard load error:', e);
  }

  initMobileTabs();

  // Redraw circuit lines on resize
  let resizeTimer;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(drawCircuitLines, 200);
  });
  setTimeout(drawCircuitLines, 600);
})();
</script>

</body>
</html>
````

## File: dashboard/templates/index.html
````html
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<meta name="description" content="Análisis de valor para el apostador chileno. Cuotas, probabilidades reales, surebets y EV+ del Mundial 2026. Información, sin afiliados.">
<title>Mundial 2026 — Análisis de Valor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   MUNDIAL 2026 — SOFASCORE/BETFAIR STYLE · DARK PRO
   Mobile-first · Clickable cards → /partido/{slug} · Day grouping
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-card:    #0e0e18;
  --bg-hover:   #111122;
  --bg-surface: #111119;
  --bg-input:   #151520;
  --border:     #1c1c2a;
  --border-sub: #151524;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.07);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.07);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, -apple-system, sans-serif;
  --font-mono:  'JetBrains Mono', 'Cascadia Code', monospace;
  --radius-sm:  8px;
  --radius:     10px;
  --radius-lg:  14px;
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:14px;line-height:1.5;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(ellipse at 15% 0%, rgba(0,212,255,.025) 0%, transparent 50%),
    radial-gradient(ellipse at 85% 100%, rgba(0,255,136,.02) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(0,212,255,.01) 0%, transparent 70%);
}

/* ═══════════ HEADER — fixed, glass ═══════════ */
#header{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.92);
  backdrop-filter:blur(18px) saturate(180%);
  -webkit-backdrop-filter:blur(18px) saturate(180%);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.header-inner{
  max-width:1400px;margin:0 auto;
  display:flex;align-items:center;justify-content:space-between;
  height:52px;gap:8px;
  padding:0 16px;
}
.header-left{
  display:flex;align-items:center;gap:7px;
  min-width:0;flex-shrink:0;
}
.brand-ring{
  width:30px;height:30px;border-radius:8px;
  background:linear-gradient(135deg, var(--cyan), #0090b0);
  display:flex;align-items:center;justify-content:center;
  font-size:14px;color:#0a0a0f;flex-shrink:0;
  box-shadow:0 0 16px rgba(0,212,255,.18);
  position:relative;
}
.brand-ring::after{
  content:'';position:absolute;inset:-2px;border-radius:10px;
  border:1px solid rgba(0,212,255,.25);pointer-events:none;
}
.brand-text{line-height:1.15}
.brand-text .bn{
  font-size:13px;font-weight:800;letter-spacing:-.2px;
  color:var(--white);white-space:nowrap;
}
.brand-text .bs{
  font-size:8.5px;color:var(--text-3);letter-spacing:.6px;
  text-transform:uppercase;white-space:nowrap;
  display:block;margin-top:-1px;
}

/* Search */
#searchWrap{flex:1;min-width:0;max-width:200px;position:relative}
#searchInput{
  width:100%;height:32px;border-radius:7px;
  background:var(--bg-input);border:1px solid var(--border);
  color:var(--text-1);font-size:11.5px;font-family:var(--font);
  padding:0 10px 0 30px;outline:none;
  transition:border-color .18s,box-shadow .18s;
}
#searchInput::placeholder{color:var(--text-3)}
#searchInput:focus{
  border-color:var(--cyan);
  box-shadow:0 0 0 3px rgba(0,212,255,.06);
}
.search-icon{
  position:absolute;left:10px;top:50%;transform:translateY(-50%);
  font-size:13px;color:var(--text-3);pointer-events:none;
}

/* Clock */
#clockWrap{
  flex-shrink:0;text-align:right;line-height:1.2;
  font-size:10px;color:var(--text-3);
}
#clockTime{font-size:15px;font-weight:700;color:var(--white);display:block;font-variant-numeric:tabular-nums;font-family:var(--font-mono)}
#clockDate{font-size:9px;color:var(--text-3)}
#clockLive{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  background:var(--green);margin-right:3px;vertical-align:middle;
  box-shadow:0 0 6px rgba(0,255,136,.5);
  animation:clockPulse 2s ease-in-out infinite;
}
@keyframes clockPulse{0%,100%{opacity:1}50%{opacity:.35}}

/* ═══════════ FILTER BAR ═══════════ */
#filterBar{
  position:fixed;top:52px;left:0;right:0;z-index:999;
  background:rgba(10,10,15,.90);
  backdrop-filter:blur(12px);
  -webkit-backdrop-filter:blur(12px);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.filter-inner{
  max-width:1400px;margin:0 auto;
  display:flex;gap:5px;overflow-x:auto;
  padding:8px 16px;
  scrollbar-width:none;
}
.filter-inner::-webkit-scrollbar{display:none}
.filter-btn{
  flex-shrink:0;padding:6px 16px;border-radius:18px;
  border:1px solid var(--border);background:var(--bg-card);
  color:var(--text-2);font-size:11.5px;font-weight:600;
  font-family:var(--font);cursor:pointer;
  transition:all .15s ease;white-space:nowrap;
  letter-spacing:.1px;user-select:none;
}
.filter-btn:hover{border-color:var(--cyan-mid);color:var(--text-1)}
.filter-btn.active{
  border-color:var(--cyan);color:var(--cyan);
  background:var(--cyan-dim);
  box-shadow:0 0 12px rgba(0,212,255,.07);
}
.filter-btn .dot{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  margin-right:4px;vertical-align:middle;
}
.filter-btn .dot.green{background:var(--green);box-shadow:0 0 5px rgba(0,255,136,.5)}
.filter-btn .dot.cyan{background:var(--cyan);box-shadow:0 0 5px rgba(0,212,255,.5)}

/* ═══════════ STATUS LINE ═══════════ */
#statusLine{
  position:fixed;top:90px;left:0;right:0;z-index:998;
  text-align:center;font-size:9.5px;color:var(--text-3);
  padding:4px 0;letter-spacing:.3px;
  background:rgba(10,10,15,.85);
  backdrop-filter:blur(8px);
  -webkit-backdrop-filter:blur(8px);
  transition:opacity .3s;
}
#statusLine .sdot{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  margin-right:4px;vertical-align:middle;
}
#statusLine .sdot.ok{background:var(--green);box-shadow:0 0 5px rgba(0,255,136,.4)}
#statusLine .sdot.err{background:var(--red);box-shadow:0 0 5px rgba(255,68,102,.4)}

/* ═══════════ MAIN ═══════════ */
#main{
  padding:116px 16px 32px;
  max-width:1400px;margin:0 auto;
  position:relative;z-index:1;
}

/* ── INTRO ── */
.intro{
  padding:8px 4px 16px;text-align:center;
}
.intro h2{font-size:18px;font-weight:700;margin-bottom:2px}
.intro p{font-size:11.5px;color:var(--text-3);max-width:360px;margin:0 auto}

/* ── LOADING ── */
.loading{
  display:flex;flex-direction:column;align-items:center;gap:12px;
  padding:48px 16px;color:var(--text-3);
}
.spinner{
  width:30px;height:30px;border:2.5px solid var(--border);
  border-top-color:var(--cyan);border-radius:50%;
  animation:spin .7s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}

/* ── EMPTY / ERROR ── */
.empty-state,.error-state{
  text-align:center;padding:36px 16px;color:var(--text-3);
}
.empty-icon{font-size:40px;margin-bottom:10px}
.empty-state h3{font-size:15px;color:var(--text-2);margin-bottom:4px;font-weight:600}
.empty-state p,.error-state p{font-size:12px}
.error-state{color:var(--red)}

/* ═══════════ DAY SEPARATOR ═══════════ */
.day-separator{
  display:flex;align-items:center;gap:10px;
  margin:18px 0 10px;padding:0 4px;
}
.day-separator .day-line{
  flex:1;height:1px;
  background:linear-gradient(90deg, transparent, var(--border), transparent);
}
.day-separator .day-label{
  font-size:10px;font-weight:700;color:var(--text-3);
  text-transform:uppercase;letter-spacing:1.2px;
  white-space:nowrap;
  padding:3px 10px;border-radius:12px;
  background:var(--bg-surface);border:1px solid var(--border);
}

/* ═══════════ MATCH CARD ═══════════ */
.match-card{
  background:var(--bg-card);
  border:1px solid var(--border);
  border-radius:var(--radius);overflow:hidden;
  margin-bottom:8px;cursor:pointer;
  transition:border-color .2s,box-shadow .2s,transform .12s;
  position:relative;
  text-decoration:none;color:inherit;display:block;
}
.match-card:hover{border-color:var(--border-glow, #2a2a44)}
.match-card.surebet-card{border-left:3px solid var(--green)}
.match-card.evplus-card{border-left:3px solid var(--cyan)}

/* ── COMPACT ROW (~80px) ── */
.card-compact{
  display:flex;align-items:center;gap:10px;
  padding:14px 14px;min-height:76px;
}
/* Time block */
.card-time{
  font-size:10px;color:var(--text-3);white-space:nowrap;
  min-width:42px;text-align:center;flex-shrink:0;line-height:1.25;
}
.card-time .tnum{
  font-size:16px;font-weight:700;color:var(--white);display:block;
  font-family:var(--font-mono);letter-spacing:-.5px;
}
.card-time .tdate{font-size:8.5px;text-transform:uppercase;letter-spacing:.3px}

/* Teams */
.card-teams{flex:1;min-width:0}
.card-teams .team{
  display:flex;align-items:center;gap:6px;
  font-size:13.5px;font-weight:700;line-height:1.35;
}
.card-teams .team .flag{font-size:16px;flex-shrink:0;line-height:1}
.card-teams .team .tname{
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
}
.card-teams .vs{
  font-size:8.5px;color:var(--text-4);font-weight:600;
  text-align:center;padding:1px 0;letter-spacing:.5px;
  text-transform:uppercase;
}

/* Probability micro-bars */
.card-probs{
  display:flex;flex-direction:column;gap:3px;flex-shrink:0;
  min-width:70px;max-width:100px;
}
.prob-micro{display:flex;align-items:center;gap:4px}
.prob-micro .track{
  flex:1;height:6px;background:#1a1a28;border-radius:3px;overflow:hidden;
}
.prob-micro .bar{height:100%;border-radius:3px;transition:width .55s ease}
.bar.local-bar{background:linear-gradient(90deg, #006080, var(--cyan))}
.bar.draw-bar{background:linear-gradient(90deg, #604000, #997300)}
.bar.away-bar{background:linear-gradient(90deg, #700028, var(--red))}
.prob-micro .pct{
  font-size:9px;font-weight:700;color:var(--text-2);width:28px;text-align:right;
  font-variant-numeric:tabular-nums;
}

/* Badges */
.card-badges{
  display:flex;flex-direction:column;gap:3px;flex-shrink:0;
}
.badge{
  display:inline-flex;align-items:center;gap:4px;
  padding:3px 7px;border-radius:10px;font-size:9px;
  font-weight:700;letter-spacing:.2px;white-space:nowrap;
}
.badge-surebet{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.25);
  color:var(--green);font-family:var(--font-mono);
}
.badge-ev{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.25);
  color:var(--cyan);font-family:var(--font-mono);
}

/* ── No matches ── */
.no-matches{
  text-align:center;padding:32px 16px;color:var(--text-3);font-size:12px;
}

/* ── Refresh bar ── */
.refresh-bar{
  display:flex;align-items:center;justify-content:center;gap:8px;
  padding:14px 0 4px;font-size:10px;color:var(--text-3);
}
.refresh-btn{
  background:var(--bg-card);border:1px solid var(--border);
  color:var(--cyan);padding:6px 14px;border-radius:6px;
  font-size:10px;font-weight:600;cursor:pointer;
  transition:all .15s;font-family:var(--font);
}
.refresh-btn:hover{border-color:var(--cyan);background:var(--cyan-dim)}

/* ═══════════ FOOTER ═══════════ */
.footer{
  padding:20px 16px 28px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1400px;margin:0 auto;position:relative;z-index:1;
}
.footer-badge{
  display:inline-flex;align-items:center;gap:6px;
  background:var(--red-dim);border:1px solid rgba(255,68,102,.18);
  border-radius:20px;padding:5px 14px;
  font-size:10px;font-weight:700;color:var(--red);
  margin-bottom:8px;letter-spacing:.3px;
}
.footer-text{font-size:9px;color:var(--text-3);line-height:1.7}
.footer-text a{color:var(--cyan);text-decoration:none}

/* ═══════════ RESPONSIVE ═══════════ */
@media (max-width: 767px){
  .header-inner{max-width:100%;padding:0 12px}
  .filter-inner{max-width:100%;padding:8px 12px}
  #main{max-width:100%;padding:116px 12px 32px}
  .footer{max-width:100%;padding:20px 12px 28px}
  #header{padding:0}
  #filterBar{padding:0}
}
@media (min-width: 480px){
  .card-compact{padding:14px 16px}
  .card-time .tnum{font-size:17px}
  .card-teams .team{font-size:14px}
}
@media (min-width: 768px){
  #header{padding:0}
  #filterBar{padding:0}
  .match-card{border-radius:var(--radius-lg)}
}

/* ═══════════ ANIMATIONS: FLAG WAVE ═══════════ */
.card-teams .team .flag {
  display: inline-block;
  transform-origin: left center;
  animation: flagWave 2s ease-in-out infinite;
}
.card-teams .team:nth-child(1) .flag { animation-delay: 0s; }
.card-teams .team:nth-child(3) .flag { animation-delay: 0.18s; }

@keyframes flagWave {
  0%, 100% { transform: rotate(0deg) skewX(0deg); }
  15%  { transform: rotate(2.5deg) skewX(-2deg); }
  35%  { transform: rotate(-1.5deg) skewX(1.5deg); }
  55%  { transform: rotate(1.8deg) skewX(-1.2deg); }
  75%  { transform: rotate(-2deg) skewX(2deg); }
}

/* ═══════════ ANIMATIONS: VS RETRO ═══════════ */
.card-teams .vs {
  display: inline-block;
  font-weight: 900;
  animation: vsPulse 1.5s ease-in-out infinite, vsGlow 3s step-end infinite;
}
@keyframes vsPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.3); }
}
@keyframes vsGlow {
  0%, 25%   { color: #00d4ff; text-shadow: 0 0 6px #00d4ff, 0 0 14px rgba(0,212,255,.6); }
  26%, 50%  { color: #00ff88; text-shadow: 0 0 6px #00ff88, 0 0 14px rgba(0,255,136,.6); }
  51%, 75%  { color: #ff4444; text-shadow: 0 0 6px #ff4444, 0 0 14px rgba(255,68,102,.6); }
  76%, 100% { color: #ffc400; text-shadow: 0 0 6px #ffc400, 0 0 14px rgba(255,196,0,.5); }
}
</style>
</head>
<body>

<!-- ═══════ HEADER ═══════ -->
<header id="header">
  <div class="header-inner">
    <div class="header-left">
      <div class="brand-ring">⚽</div>
      <div class="brand-text">
        <span class="bn">Mundial 2026</span>
        <span class="bs">Análisis de valor · Mundial 2026</span>
      </div>
    </div>
    <div id="searchWrap">
      <span class="search-icon">🔍</span>
      <input id="searchInput" type="search" placeholder="Buscar equipos…" autocomplete="off" enterkeyhint="search">
    </div>
    <div id="clockWrap">
      <span id="clockTime">--:--</span>
      <span id="clockDate">---</span>
    </div>
  </div>
</header>

<!-- ═══════ FILTER BAR ═══════ -->
<nav id="filterBar">
  <div class="filter-inner">
    <button class="filter-btn active" data-filter="todos">Todos</button>
    <button class="filter-btn" data-filter="surebets"><span class="dot green"></span> Surebets</button>
    <button class="filter-btn" data-filter="evplus"><span class="dot cyan"></span> EV+</button>
    <button class="filter-btn" data-filter="hoy">⚡ Hoy</button>
    <button class="filter-btn" data-filter="manana">📅 Mañana</button>
  </div>
</nav>

<!-- ═══════ STATUS ═══════ -->
<div id="statusLine"><span class="sdot ok"></span> <span id="statusText">conectando…</span></div>

<!-- ═══════ MAIN ═══════ -->
<main id="main">
  <div class="intro">
    <h2>Partidos del día</h2>
    <p>Cuotas, probabilidad real y análisis de valor. Información, sin afiliados.</p>
  </div>
  <div class="loading" id="loading">
    <div class="spinner"></div>
    <span>Cargando partidos…</span>
  </div>
</main>

<!-- ═══════ FOOTER ═══════ -->
<footer class="footer">
  <div class="footer-badge">🔞 +18 · Juego responsable</div>
  <div class="footer-text">
    Sitio informativo. No ejecuta apuestas ni tiene afiliados con casas.<br>
    Cuotas via The Odds API · Motor flifli · Probabilidades sin margen.<br>
    ¿Problemas con el juego? <strong>+56 2 2510 3067</strong> ·
    <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
  </div>
</footer>

<script>
/* ════════════════════════════════════════════════════
   MUNDIAL 2026 — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG EMOJI ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷","corea del norte":"🇰🇵",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴󠁧󠁢󠁳󠁣󠁴󠁿","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

function flagFor(name) {
  if (!name) return '🏳️';
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

/* ── HELPERS ── */
function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function nvl(v, d) { return (v == null || v === 0) ? d : v; }

function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}

function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

/* ── UTC → Santiago ── */
function toSantiago(iso) {
  if (!iso) return null;
  return new Date(iso + (iso.endsWith('Z') || iso.includes('+') ? '' : ''));
}

function fmtShort(date) {
  if (!date) return '—';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', hour12:false,
  });
}

function fmtDay(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'short', day:'numeric', month:'short',
  });
}

function fmtDayFull(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'long', day:'numeric', month:'long',
  });
}

function dateKey(date) {
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', year:'numeric', month:'2-digit', day:'2-digit',
  });
}

/* ═══════════ CLOCK (every second) ═══════════ */
function updateClock() {
  const now = new Date();
  const t = now.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', second:'2-digit', hour12:false,
  });
  const d = now.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'short', day:'numeric', month:'short',
  });
  $('#clockTime').innerHTML = '<span id="clockLive"></span>' + t;
  $('#clockDate').textContent = d;
}
updateClock();
setInterval(updateClock, 1000);

/* ═══════════ STATE ═══════════ */
let allMatches = [];
let currentFilter = 'todos';
let currentDay = 'hoy';

/* ═══════════ STATUS ═══════════ */
function setStatus(ok, msg) {
  const dot = $('#statusLine .sdot');
  const txt = $('#statusText');
  dot.className = 'sdot ' + (ok ? 'ok' : 'err');
  txt.textContent = msg;
}

/* ═══════════ DATA ═══════════ */
async function fetchMatches(dia) {
  const resp = await fetch('/api/mundial/hoy' + (dia ? '?dia=' + dia : ''));
  return resp.json();
}

async function loadDay(dia) {
  const main = $('#main');
  const loading = $('#loading');

  main.querySelectorAll('.match-card,.error-state,.empty-state,.refresh-bar,.no-matches,.day-separator')
    .forEach(el => el.remove());
  if (loading) loading.style.display = 'flex';

  setStatus(false, 'cargando…');

  try {
    const data = await fetchMatches(dia);
    if (loading) loading.style.display = 'none';

    if (!data.ok) {
      setStatus(false, 'error API');
      main.insertAdjacentHTML('beforeend',
        '<div class="error-state"><p>⚠️ ' + esc(data.error || 'Error desconocido') + '</p></div>');
      return [];
    }

    const count = data.partidos ? data.partidos.length : 0;
    setStatus(true, count + ' partido' + (count !== 1 ? 's' : ''));

    if (!count) {
      main.insertAdjacentHTML('beforeend',
        '<div class="empty-state"><div class="empty-icon">📅</div><h3>Sin partidos</h3><p>No hay encuentros programados para este día.</p></div>');
      return [];
    }

    data.partidos.sort((a, b) => {
      const da = toSantiago(a.comienza_en);
      const db = toSantiago(b.comienza_en);
      return (da ? da.getTime() : 0) - (db ? db.getTime() : 0);
    });

    let lastDayKey = null;
    data.partidos.forEach(p => {
      const date = toSantiago(p.comienza_en);
      const dk = date ? dateKey(date) : null;
      if (dk && dk !== lastDayKey) {
        main.insertAdjacentHTML('beforeend',
          '<div class="day-separator"><span class="day-line"></span><span class="day-label">' + fmtDayFull(date) + '</span><span class="day-line"></span></div>');
        lastDayKey = dk;
      }
      main.insertAdjacentHTML('beforeend', renderCard(p));
    });

    const updated = data.actualizado ? new Date(data.actualizado) : new Date();
    const ts = updated.toLocaleTimeString('es-CL', {hour:'2-digit', minute:'2-digit', timeZone:'America/Santiago'});
    main.insertAdjacentHTML('beforeend',
      '<div class="refresh-bar">Actualizado ' + ts + ' · <button class="refresh-btn" onclick="refreshData()">↻ Actualizar</button></div>');

    return data.partidos;

  } catch (e) {
    if (loading) loading.style.display = 'none';
    setStatus(false, 'sin conexión');
    main.insertAdjacentHTML('beforeend',
      '<div class="error-state"><p>🔌 Error de conexión: ' + esc(e.message) + '</p></div>');
    return [];
  }
}

/* ═══════════ SLUGIFY ═══════════ */
function slugify(team) {
  if (!team) return '';
  return team.toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

/* ═══════════ RENDER CARD ═══════════ */
function renderCard(p) {
  const probs = p.probabilidades_no_vig || {};
  const hasProbs = probs.local != null && probs.visitante != null;
  const surebets = p.surebets || [];
  const valueBets = p.value_bets || [];
  const hasSurebet = surebets.length > 0;
  const hasEV = valueBets.length > 0;

  let cls = 'match-card';
  if (hasSurebet) cls += ' surebet-card';
  else if (hasEV) cls += ' evplus-card';

  const date = toSantiago(p.comienza_en);
  const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);

  let h = '<a href="/partido/' + slug + '" class="' + cls + '">';

  // ── COMPACT ROW ──
  h += '<div class="card-compact">';

  // Time
  h += '<div class="card-time">';
  h += '<span class="tnum">' + fmtShort(date) + '</span>';
  h += '<span class="tdate">' + fmtDay(date) + '</span>';
  h += '</div>';

  // Teams
  h += '<div class="card-teams">';
  h += '<div class="team"><span class="flag">' + flagFor(p.equipo_local) + '</span><span class="tname">' + esc(p.equipo_local) + '</span></div>';
  h += '<div class="vs">vs</div>';
  h += '<div class="team"><span class="flag">' + flagFor(p.equipo_visitante) + '</span><span class="tname">' + esc(p.equipo_visitante) + '</span></div>';
  h += '</div>';

  // Probability micro-bars
  h += '<div class="card-probs">';
  if (hasProbs) {
    const outcomes = [
      {pct:probs.local,cls:'local-bar'},
    ];
    if (probs.empate != null) outcomes.push({pct:probs.empate,cls:'draw-bar'});
    outcomes.push({pct:probs.visitante,cls:'away-bar'});
    outcomes.forEach(o => {
      const pct = Math.round(o.pct || 0);
      h += '<div class="prob-micro"><div class="track"><div class="bar ' + o.cls + '" style="width:' + pct + '%"></div></div><span class="pct">' + pct + '%</span></div>';
    });
  } else {
    h += '<div style="font-size:10px;color:var(--text-3);text-align:center;padding:4px 0;">—</div>';
  }
  h += '</div>';

  // Badges
  h += '<div class="card-badges">';
  if (hasSurebet) {
    const sb = surebets[0];
    h += '<span class="badge badge-surebet">💎 +' + fmtNum(sb.retorno_porcentaje, 2) + '%</span>';
  }
  if (hasEV && valueBets.length > 0) {
    const best = valueBets.reduce((a,b) => (a.ev_porcentaje||0) > (b.ev_porcentaje||0) ? a : b);
    h += '<span class="badge badge-ev">📈 +' + fmtNum(best.ev_porcentaje, 2) + '%</span>';
  }
  h += '</div>';

  h += '</div>'; // card-compact

  h += '</a>'; // match-card
  return h;
}

/* ═══════════ FILTERING ═══════════ */
function applyFilter(filter) {
  currentFilter = filter;
  const cards = $$('.match-card', $('#main'));
  const searchVal = $('#searchInput').value.toLowerCase().trim();

  $$('.filter-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.filter === filter);
  });

  let visible = 0;
  let lastVisibleDay = null;

  cards.forEach(card => {
    const href = card.getAttribute('href') || '';
    // Find matching data from allMatches by checking team names in href
    const slugPart = href.replace('/partido/', '');
    const p = allMatches.find(m => {
      const mSlug = slugify(m.equipo_local) + '-vs-' + slugify(m.equipo_visitante);
      return mSlug === slugPart;
    });
    if (!p) { card.style.display = 'none'; return; }

    let show = true;

    if (searchVal) {
      const l = (p.equipo_local||'').toLowerCase();
      const v = (p.equipo_visitante||'').toLowerCase();
      if (!l.includes(searchVal) && !v.includes(searchVal)) show = false;
    }

    if (filter === 'surebets') {
      show = show && (p.surebets||[]).length > 0;
    } else if (filter === 'evplus') {
      show = show && (p.value_bets||[]).length > 0;
    }

    if (show) {
      card.style.display = '';
      visible++;
      lastVisibleDay = card;
    } else {
      card.style.display = 'none';
    }
  });

  const seps = $$('.day-separator', $('#main'));
  seps.forEach(sep => {
    let hasVisibleAfter = false;
    let el = sep.nextElementSibling;
    while (el) {
      if (el.classList.contains('day-separator')) break;
      if ((el.classList.contains('match-card') || el.tagName === 'A') && el.style.display !== 'none') {
        hasVisibleAfter = true; break;
      }
      el = el.nextElementSibling;
    }
    sep.style.display = hasVisibleAfter ? '' : 'none';
  });

  const existing = $('#main').querySelector('.no-matches');
  if (existing) existing.remove();
  if (visible === 0 && cards.length > 0) {
    let msg = 'No se encontraron partidos con este filtro.';
    if (filter === 'surebets') msg = 'No hay surebets disponibles ahora.';
    if (filter === 'evplus') msg = 'No hay oportunidades EV+ disponibles ahora.';
    $('#main').insertAdjacentHTML('beforeend', '<div class="no-matches">' + msg + '</div>');
  }
}

/* ═══════════ EVENTS ═══════════ */
$$('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const f = btn.dataset.filter;

    if (f === 'manana' && currentDay !== 'manana') {
      currentDay = 'manana';
      setLoading(true);
      loadDay('manana').then(m => {
        allMatches = m;
        applyFilter('manana');
        $('#main').querySelector('.intro h2').textContent = 'Partidos de mañana';
      });
    } else if (f === 'hoy' && currentDay !== 'hoy') {
      currentDay = 'hoy';
      setLoading(true);
      loadDay('hoy').then(m => {
        allMatches = m;
        applyFilter('hoy');
        $('#main').querySelector('.intro h2').textContent = 'Partidos del día';
      });
    } else if (f === 'todos' || f === 'surebets' || f === 'evplus') {
      applyFilter(f);
    } else if ((f === 'hoy' || f === 'manana') && currentDay === f) {
      refreshData();
    }
  });
});

let searchTimer;
$('#searchInput').addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => applyFilter(currentFilter), 150);
});

function setLoading(show) {
  const l = $('#loading');
  if (l) l.style.display = show ? 'flex' : 'none';
}

function refreshData() {
  setLoading(true);
  $$('.match-card', $('#main')).forEach(el => el.remove());
  const nm = $('#main').querySelector('.no-matches');
  if (nm) nm.remove();
  const rb = $('#main').querySelector('.refresh-bar');
  if (rb) rb.remove();
  $$('.day-separator', $('#main')).forEach(el => el.remove());

  loadDay(currentDay).then(m => {
    allMatches = m;
    if (currentFilter === 'surebets' || currentFilter === 'evplus') {
      applyFilter(currentFilter);
    }
  });
}

/* ═══════════ INIT ═══════════ */
loadDay('hoy').then(m => { allMatches = m; });
</script>

</body>
</html>
````

## File: dashboard/templates/partido.html
````html
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<meta name="description" content="Análisis completo del partido. Cuotas, probabilidades reales, surebets, EV+ y reseña experta.">
<title>Partido — Mundial 2026</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   PARTIDO — FULL MATCH PAGE · DARK PRO
   Mobile-first · #0a0a0f · #00d4ff / #00ff88
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-card:    #0e0e18;
  --bg-surface: #111119;
  --border:     #1c1c2a;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.07);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.07);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, sans-serif;
  --font-mono:  'JetBrains Mono', monospace;
  --radius-sm:  8px;
  --radius:     10px;
  --radius-lg:  14px;
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:14px;line-height:1.5;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(ellipse at 15% 0%, rgba(0,212,255,.025) 0%, transparent 50%),
    radial-gradient(ellipse at 85% 100%, rgba(0,255,136,.02) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(0,212,255,.01) 0%, transparent 70%);
}

/* ── TOP BAR ── */
#topBar{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.92);
  backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
  border-bottom:1px solid var(--border);
  padding:0 12px;height:52px;
  display:flex;align-items:center;
}
.back-btn{
  color:var(--cyan);text-decoration:none;font-size:13px;
  font-weight:600;display:flex;align-items:center;gap:4px;
  padding:6px 12px;border-radius:6px;transition:background .15s;
}
.back-btn:hover{background:var(--cyan-dim)}

/* ── MAIN ── */
#main{
  padding:68px 16px 32px;
  max-width:1400px;margin:0 auto;
  position:relative;z-index:1;
}

/* ── LOADING / ERROR ── */
.loading{
  display:flex;flex-direction:column;align-items:center;gap:12px;
  padding:48px 16px;color:var(--text-3);
}
.spinner{
  width:30px;height:30px;border:2.5px solid var(--border);
  border-top-color:var(--cyan);border-radius:50%;
  animation:spin .7s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}
.error-state{text-align:center;padding:36px 16px;color:var(--red);font-size:13px}

/* ═══════════ MATCH HEADER ═══════════ */
.match-header{
  background:var(--bg-card);border:1px solid var(--border);
  border-radius:var(--radius-lg);padding:20px 16px;
  text-align:center;margin-bottom:16px;
  position:relative;overflow:hidden;
}
.match-header::before{
  content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg, transparent, var(--cyan), transparent);
}
.header-flags{font-size:48px;line-height:1;margin-bottom:8px}
.header-teams{
  font-size:20px;font-weight:800;color:var(--white);
  letter-spacing:-.3px;margin-bottom:6px;
}
.header-vs{color:var(--text-4);font-size:11px;text-transform:uppercase;letter-spacing:1px;margin:0 6px}
.header-datetime{font-size:11.5px;color:var(--text-3);margin-bottom:10px}
.header-datetime .hdate{color:var(--text-2);font-weight:600}
.header-datetime .htime{color:var(--cyan);font-weight:700;font-family:var(--font-mono);margin-left:6px}

.header-badges{display:flex;justify-content:center;gap:8px;flex-wrap:wrap}
.badge-h{
  display:inline-flex;align-items:center;gap:4px;
  padding:4px 12px;border-radius:16px;font-size:10px;
  font-weight:700;letter-spacing:.3px;font-family:var(--font-mono);
}
.badge-h.surebet{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.25);
  color:var(--green);
}
.badge-h.ev{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.25);
  color:var(--cyan);
}

/* ═══════════ SECTIONS ═══════════ */
.section{
  background:var(--bg-card);border:1px solid var(--border);
  border-radius:var(--radius);padding:16px 14px;
  margin-bottom:10px;
}
.section-title{
  font-size:9px;text-transform:uppercase;letter-spacing:1.5px;
  color:var(--cyan);font-weight:700;margin-bottom:10px;
  padding-bottom:6px;border-bottom:1px solid rgba(0,212,255,.12);
  display:flex;align-items:center;gap:6px;
}

/* ── Expert review ── */
.expert-box{
  background:linear-gradient(135deg, rgba(0,212,255,.05), rgba(0,255,136,.03));
  border:1px solid rgba(0,212,255,.16);border-radius:var(--radius-sm);
  padding:14px 16px;position:relative;
}
.expert-box .ex-icon{
  font-size:10px;color:var(--cyan);font-weight:700;
  text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;
  display:block;
}
.expert-box .ex-text{
  font-size:13px;line-height:1.8;color:var(--text-2);
}
.expert-box .ex-text strong{color:var(--text-1);font-weight:700}

/* ── Odds table ── */
.odds-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.odds-table{width:100%;border-collapse:collapse;font-size:12px;min-width:280px}
.odds-table th{
  padding:7px 8px;text-align:left;font-weight:600;
  color:var(--text-3);font-size:8.5px;letter-spacing:.6px;
  text-transform:uppercase;border-bottom:1px solid var(--border);
}
.odds-table th.num{text-align:center}
.odds-table td{
  padding:8px;border-bottom:1px solid rgba(28,28,42,.4);
  color:var(--text-2);font-weight:500;font-variant-numeric:tabular-nums;
}
.odds-table td.num{text-align:center;font-weight:600}
.odds-table td.best{
  color:var(--green);font-weight:700;
  background:var(--green-dim);border-radius:3px;
  font-family:var(--font-mono);
}
.odds-table .casa-name{font-weight:600;color:var(--text-1)}

/* ── Prob bars ── */
.prob-row{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.prob-label{
  width:100px;font-size:11px;color:var(--text-2);font-weight:600;
  flex-shrink:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
}
.prob-track{
  flex:1;height:26px;background:#1a1a28;border-radius:6px;
  overflow:hidden;border:1px solid var(--border);
}
.prob-bar{
  height:100%;border-radius:5px;display:flex;align-items:center;
  padding-left:8px;font-size:11px;font-weight:700;color:#fff;
  transition:width .5s ease;
}
.prob-bar.local-bar{background:linear-gradient(90deg, #006080, var(--cyan))}
.prob-bar.draw-bar{background:linear-gradient(90deg, #604000, var(--yellow))}
.prob-bar.away-bar{background:linear-gradient(90deg, #700028, var(--red))}
.prob-pct{
  width:55px;text-align:right;font-size:13px;
  font-weight:700;color:var(--text-1);flex-shrink:0;
  font-family:var(--font-mono);
}
.prob-odds{font-size:8.5px;color:var(--text-3);display:block;font-weight:500}

/* ── Best odds chips ── */
.best-row{display:flex;gap:8px;flex-wrap:wrap}
.best-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:var(--radius-sm);padding:12px 14px;flex:1;min-width:100px;
}
.best-chip .chip-label{font-size:8.5px;text-transform:uppercase;letter-spacing:1px;color:var(--text-3);margin-bottom:4px}
.best-chip .chip-val{font-size:22px;font-weight:800;color:var(--green);font-family:var(--font-mono)}
.best-chip .chip-casa{font-size:9px;color:var(--text-3);margin-top:4px}

/* ── Over/Under ── */
.ou-row{display:flex;gap:6px;flex-wrap:wrap}
.ou-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:6px;padding:6px 10px;font-size:10px;
  font-variant-numeric:tabular-nums;
}
.ou-chip .oul{color:var(--text-3);font-weight:500}
.ou-chip .ouv{color:var(--text-1);font-weight:700;margin-left:5px}

/* ── Value / Surebet alerts ── */
.value-alert{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.16);
  border-radius:var(--radius-sm);padding:10px 14px;margin-bottom:6px;
  font-size:11px;
}
.value-alert strong{color:var(--cyan)}
.value-alert .vsub{color:var(--text-3);margin-top:4px;font-size:10px}

.surebet-alert{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.20);
  border-radius:var(--radius-sm);padding:10px 14px;margin-bottom:6px;
  font-size:11px;
}
.surebet-alert strong{color:var(--green)}
.surebet-alert .ssub{color:var(--text-3);margin-top:4px;font-size:10px}

/* ── Kelly table ── */
.kelly-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.kelly-table{
  width:100%;border-collapse:collapse;font-size:10px;margin-top:4px;min-width:360px;
}
.kelly-table th{
  padding:6px 5px;text-align:left;font-weight:600;
  color:var(--text-3);font-size:8px;text-transform:uppercase;
  letter-spacing:.5px;border-bottom:1px solid var(--border);
}
.kelly-table th.num{text-align:right}
.kelly-table td{
  padding:6px 5px;border-bottom:1px solid rgba(28,28,42,.35);
  color:var(--text-2);font-variant-numeric:tabular-nums;
}
.kelly-table td.num{text-align:right}
.kelly-table td.stake{color:var(--green);font-weight:600;font-family:var(--font-mono)}

/* ── Stadium + Weather card ── */
.stadium-section{background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:16px 14px;margin-bottom:10px}
.stadium-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.stadium-info{}
.stadium-climate{}
.stadium-name{font-size:15px;font-weight:800;color:var(--white);margin-bottom:2px}
.stadium-loc{font-size:11px;color:var(--text-2);margin-bottom:4px}
.stadium-cap{font-size:10px;color:var(--text-3);font-family:var(--font-mono);display:flex;align-items:center;gap:4px}
.altitude-badge{
  display:inline-flex;align-items:center;gap:4px;
  padding:3px 10px;border-radius:10px;font-size:9.5px;
  font-weight:700;letter-spacing:.3px;margin-top:6px;
  background:var(--yellow);color:#1a1a00;
}
.altitude-badge.warn{
  background:var(--red-dim);border:1px solid rgba(255,68,102,.25);
  color:var(--red);
}
.weather-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.weather-item{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:var(--radius-sm);padding:8px 10px;
  display:flex;flex-direction:column;gap:2px;
}
.weather-item .wi-icon{font-size:16px;line-height:1}
.weather-item .wi-val{font-size:16px;font-weight:700;color:var(--white);font-family:var(--font-mono)}
.weather-item .wi-label{font-size:8.5px;color:var(--text-3);text-transform:uppercase;letter-spacing:.6px}
.weather-desc{font-size:11px;color:var(--cyan);font-weight:600;margin-bottom:8px}
.weather-note{font-size:9px;color:#666;margin-top:4px;text-align:right;line-height:1.4}
.stadium-loading{text-align:center;padding:14px;font-size:11px;color:var(--text-4)}
@media (max-width: 480px){
  .stadium-grid{grid-template-columns:1fr}
  .weather-grid{grid-template-columns:1fr 1fr}
}

/* ── Placeholder sections ── */
.placeholder-section{
  background:var(--bg-card);border:1px dashed var(--border);
  border-radius:var(--radius);padding:20px 14px;
  margin-bottom:10px;text-align:center;
}
.placeholder-section .ph-icon{font-size:28px;margin-bottom:8px}
.placeholder-section .ph-title{font-size:12px;color:var(--text-3);font-weight:600}
.placeholder-section .ph-sub{font-size:10px;color:var(--text-4);margin-top:4px}

/* ── FOOTER ── */
.footer{
  padding:20px 16px 28px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1400px;margin:0 auto;position:relative;z-index:1;
}
.footer-badge{
  display:inline-flex;align-items:center;gap:6px;
  background:var(--red-dim);border:1px solid rgba(255,68,102,.18);
  border-radius:20px;padding:5px 14px;font-size:10px;
  font-weight:700;color:var(--red);margin-bottom:8px;letter-spacing:.3px;
}
.footer-text{font-size:9px;color:var(--text-3);line-height:1.7}
.footer-text a{color:var(--cyan);text-decoration:none}

@media (max-width: 767px){
  #main{max-width:100%;padding:68px 12px 32px}
  .match-header{padding:16px 12px}
  .header-teams{font-size:18px}
  .header-flags{font-size:40px}
  .section{padding:14px 10px}
}
@media (min-width: 480px){
  .match-header{padding:24px 20px}
  .header-teams{font-size:22px}
}

/* ═══════════ ANIMATIONS: FLAG WAVE ═══════════ */
.flag-wave {
  display: inline-block;
  transform-origin: left center;
  animation: flagWave 2s ease-in-out infinite;
}
.header-flags .flag-wave:nth-child(1) { animation-delay: 0s; }
.header-flags .flag-wave:nth-child(2) { animation-delay: 0.18s; }
.header-flags .flag-wave:nth-child(3) { animation-delay: 0.36s; }

@keyframes flagWave {
  0%, 100% { transform: rotate(0deg) skewX(0deg); }
  15%  { transform: rotate(2.5deg) skewX(-2deg); }
  35%  { transform: rotate(-1.5deg) skewX(1.5deg); }
  55%  { transform: rotate(1.8deg) skewX(-1.2deg); }
  75%  { transform: rotate(-2deg) skewX(2deg); }
}

/* ═══════════ ANIMATIONS: VS RETRO ═══════════ */
.header-vs {
  display: inline-block;
  font-weight: 900;
  animation: vsPulse 1.5s ease-in-out infinite, vsGlow 3s step-end infinite;
}
@keyframes vsPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.3); }
}
@keyframes vsGlow {
  0%, 25%   { color: #00d4ff; text-shadow: 0 0 6px #00d4ff, 0 0 14px rgba(0,212,255,.6); }
  26%, 50%  { color: #00ff88; text-shadow: 0 0 6px #00ff88, 0 0 14px rgba(0,255,136,.6); }
  51%, 75%  { color: #ff4444; text-shadow: 0 0 6px #ff4444, 0 0 14px rgba(255,68,102,.6); }
  76%, 100% { color: #ffc400; text-shadow: 0 0 6px #ffc400, 0 0 14px rgba(255,196,0,.5); }
}
</style>
</head>
<body>

<!-- ═══════ TOP BAR ═══════ -->
<div id="topBar">
  <a href="/" class="back-btn">← Volver a todos los partidos</a>
</div>

<!-- ═══════ MAIN ═══════ -->
<main id="main">
  <div class="loading" id="loading">
    <div class="spinner"></div>
    <span>Cargando análisis…</span>
  </div>
</main>

<!-- ═══════ FOOTER ═══════ -->
<footer class="footer" id="footer" style="display:none">
  <div class="footer-badge">🔞 +18 · Juego responsable</div>
  <div class="footer-text">
    Sitio informativo. No ejecuta apuestas ni tiene afiliados con casas.<br>
    Cuotas via The Odds API · Motor flifli · Probabilidades sin margen.<br>
    ¿Problemas con el juego? <strong>+56 2 2510 3067</strong> ·
    <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
  </div>
</footer>

<script>
/* ════════════════════════════════════════════════════
   PARTIDO — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴󠁧󠁢󠁳󠁣󠁴󠁿","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

function flagFor(name) {
  if (!name) return '🏳️';
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}

function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

function toSantiago(iso) {
  if (!iso) return null;
  return new Date(iso + (iso.endsWith('Z') || iso.includes('+') ? '' : ''));
}

function fmtShort(date) {
  if (!date) return '—';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', hour12:false,
  });
}

function fmtFullDate(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'long', day:'numeric', month:'long',
  });
}

/* ═══════════ DATA ═══════════ */
async function loadPartido() {
  const slug = window.location.pathname.replace('/partido/', '');
  const resp = await fetch('/api/partido/' + slug);
  return resp.json();
}

/* ═══════════ RENDER ═══════════ */
function renderPage(data) {
  const p = data.partido;
  const date = toSantiago(p.comienza_en);
  const probs = p.probabilidades_no_vig || {};
  const hasProbs = probs.local != null && probs.visitante != null;
  const surebets = p.surebets || [];
  const valueBets = p.value_bets || [];
  const hasSurebet = surebets.length > 0;
  const hasEV = valueBets.length > 0;
  const casas = p.casas || [];
  const mejores = p.mejor_cuota || {};
  const overUnder = p.over_under || [];

  let h = '';

  // ═══ MATCH HEADER ═══
  h += '<div class="match-header">';
  h += '<div class="header-flags"><span class="flag-wave">' + flagFor(p.equipo_local) + '</span> <span class="flag-wave">' + flagFor(p.equipo_visitante) + '</span></div>';
  h += '<div class="header-teams">' + esc(p.equipo_local) + ' <span class="header-vs">vs</span> ' + esc(p.equipo_visitante) + '</div>';
  if (date) {
    h += '<div class="header-datetime">';
    h += '<span class="hdate">' + fmtFullDate(date) + '</span>';
    h += '<span class="htime">' + fmtShort(date) + ' Santiago</span>';
    h += '</div>';
  }
  if (hasSurebet || hasEV) {
    h += '<div class="header-badges">';
    if (hasSurebet) {
      const sb = surebets[0];
      h += '<span class="badge-h surebet">💎 Surebet +' + fmtNum(sb.retorno_porcentaje,2) + '%</span>';
    }
    if (hasEV) {
      const best = valueBets.reduce((a,b)=>(a.ev_porcentaje||0)>(b.ev_porcentaje||0)?a:b);
      h += '<span class="badge-h ev">📈 EV+ +' + fmtNum(best.ev_porcentaje,2) + '%</span>';
    }
    h += '</div>';
  }
  h += '</div>';

  // ═══ ANÁLISIS EXPERTO ═══
  if (p.resena_experta && p.resena_experta.trim()) {
    h += '<div class="section">';
    h += '<div class="section-title">🧠 Análisis experto</div>';
    h += '<div class="expert-box">';
    h += '<span class="ex-icon">📋 Reseña profesional</span>';
    h += '<div class="ex-text">' + p.resena_experta + '</div>';
    h += '</div></div>';
  }

  // ═══ CUOTAS POR CASA ═══
  if (casas.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">🏷️ Cuotas por casa</div>';
    h += '<div class="odds-wrap"><table class="odds-table"><thead><tr>';
    h += '<th>Casa</th><th class="num">1</th><th class="num">X</th><th class="num">2</th>';
    h += '</tr></thead><tbody>';

    let bL=0,bE=0,bV=0;
    casas.forEach(c => {
      if ((c.local||0)>bL) bL=c.local||0;
      if ((c.empate||0)>bE) bE=c.empate||0;
      if ((c.visitante||0)>bV) bV=c.visitante||0;
    });

    casas.forEach(c => {
      h += '<tr>';
      h += '<td class="casa-name">' + esc(c.nombre) + '</td>';
      h += '<td class="num' + (c.local===bL && bL>0?' best':'') + '">' + fmtOdds(c.local) + '</td>';
      h += '<td class="num' + (c.empate===bE && bE>0?' best':'') + '">' + fmtOdds(c.empate) + '</td>';
      h += '<td class="num' + (c.visitante===bV && bV>0?' best':'') + '">' + fmtOdds(c.visitante) + '</td>';
      h += '</tr>';
    });
    h += '</tbody></table></div></div>';
  }

  // ═══ PROBABILIDADES REALES ═══
  if (hasProbs) {
    h += '<div class="section">';
    h += '<div class="section-title">📊 Probabilidad real (sin margen)</div>';
    const outcomes = [
      {label:esc(p.equipo_local), prob:probs.local, cls:'local-bar', odds:p.cuotas_promedio?.local},
    ];
    if (probs.empate != null) {
      outcomes.push({label:'Empate', prob:probs.empate, cls:'draw-bar', odds:p.cuotas_promedio?.empate});
    }
    outcomes.push({label:esc(p.equipo_visitante), prob:probs.visitante, cls:'away-bar', odds:p.cuotas_promedio?.visitante});

    outcomes.forEach(o => {
      if (o.prob == null) return;
      h += '<div class="prob-row">';
      h += '<span class="prob-label">' + o.label + '</span>';
      h += '<div class="prob-track"><div class="prob-bar ' + o.cls + '" style="width:' + o.prob + '%">' + (o.prob > 16 ? o.prob + '%' : '') + '</div></div>';
      h += '<span class="prob-pct">' + o.prob + '%<span class="prob-odds">' + (o.odds ? 'cuota ' + o.odds : '') + '</span></span>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ MEJOR CUOTA DISPONIBLE ═══
  if (mejores.local?.valor || mejores.empate?.valor || mejores.visitante?.valor) {
    h += '<div class="section">';
    h += '<div class="section-title">🏆 Mejor cuota disponible</div>';
    h += '<div class="best-row">';
    [
      {key:'local', label:esc(p.equipo_local), d:mejores.local},
      {key:'empate', label:'Empate', d:mejores.empate},
      {key:'visitante', label:esc(p.equipo_visitante), d:mejores.visitante},
    ].forEach(o => {
      if (!o.d?.valor) return;
      h += '<div class="best-chip">';
      h += '<div class="chip-label">' + o.label + '</div>';
      h += '<div class="chip-val">' + o.d.valor + '</div>';
      h += '<div class="chip-casa">🏠 ' + esc(o.d.casa || '—') + '</div>';
      h += '</div>';
    });
    h += '</div></div>';
  }

  // ═══ OVER/UNDER ═══
  if (overUnder && overUnder.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">⚽ Goles (Over/Under)</div>';
    h += '<div class="ou-row">';
    overUnder.slice(0,6).forEach(ou => {
      (ou.mercados||[]).forEach(m => {
        h += '<div class="ou-chip"><span class="oul">' + esc(ou.casa) + ' ' + m.nombre + ' ' + m.punto + '</span><span class="ouv">' + m.cuota + '</span></div>';
      });
    });
    h += '</div></div>';
  }

  // ═══ VALUE BETS ═══
  if (valueBets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">📈 Oportunidades de valor (EV+)</div>';
    valueBets.forEach(vb => {
      h += '<div class="value-alert">';
      h += '📈 <strong>' + (vb.resultado||'').toUpperCase() + '</strong> @ ' + vb.cuota + ' — EV <strong>+' + fmtNum(vb.ev_porcentaje,2) + '%</strong>';
      h += '<div class="vsub">Prob. real ' + fmtNum(vb.probabilidad_real,1) + '% · Kelly 25%: $' + (vb.stake_kelly||0).toLocaleString('es-CL') + ' · Ganancia est. $' + (vb.ganancia_esperada||0).toLocaleString('es-CL') + '</div>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ SUREBETS ═══
  if (surebets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">💎 Surebets detectadas</div>';
    surebets.forEach(sb => {
      h += '<div class="surebet-alert">';
      h += '💎 <strong>Surebet:</strong> Retorno <strong>+' + fmtNum(sb.retorno_porcentaje,2) + '%</strong>';
      h += '<div class="ssub">Margen ' + fmtNum(sb.margen,4) + ' · $10.000 → $' + (10000+(sb.retorno_estimado||0)).toLocaleString('es-CL') + ' · Casas: ' + (sb.casas_usadas||[]).join(', ') + '</div>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ KELLY STAKING ═══
  if (valueBets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">💰 Kelly Staking (fracción 25%)</div>';
    h += '<div class="kelly-wrap"><table class="kelly-table"><thead><tr>';
    h += '<th>Resultado</th><th class="num">Cuota</th><th class="num">EV%</th><th class="num">Prob. Real</th><th class="num">Stake ($)</th><th class="num">Ganancia Est.</th>';
    h += '</tr></thead><tbody>';
    valueBets.forEach(vb => {
      h += '<tr>';
      h += '<td>' + (vb.resultado||'').toUpperCase() + '</td>';
      h += '<td class="num">' + vb.cuota + '</td>';
      h += '<td class="num" style="color:var(--cyan)">+' + fmtNum(vb.ev_porcentaje,2) + '%</td>';
      h += '<td class="num">' + fmtNum(vb.probabilidad_real,1) + '%</td>';
      h += '<td class="num stake">$' + (vb.stake_kelly||0).toLocaleString('es-CL') + '</td>';
      h += '<td class="num">$' + (vb.ganancia_esperada||0).toLocaleString('es-CL') + '</td>';
      h += '</tr>';
    });
    h += '</tbody></table></div></div>';
  }

  // ═══ ESTADIO + CLIMA ═══
  const sc = p.estadio_clima;
  if (sc && sc.estadio) {
    h += '<div class="section">';
    h += '<div class="section-title">🏟️ Estadio · Clima · Altura</div>';

    h += '<div class="stadium-grid">';

    // ── Columna izquierda: info del estadio ──
    h += '<div class="stadium-info">';
    h += '<div class="stadium-name">🏟️ ' + esc(sc.estadio) + '</div>';
    h += '<div class="stadium-loc">📍 ' + esc(sc.ciudad) + ', ' + esc(sc.pais) + '</div>';
    if (sc.capacidad) {
      h += '<div class="stadium-cap">🪑 ' + Number(sc.capacidad).toLocaleString('es-CL') + ' espectadores</div>';
    }
    if (sc.altitud_m != null) {
      const alt = Number(sc.altitud_m);
      const isHigh = alt > 1000;
      h += '<div class="altitude-badge' + (isHigh ? ' warn' : '') + '">';
      h += (isHigh ? '⚠️ ' : '⛰️ ') + 'Altitud: ' + alt.toLocaleString('es-CL') + ' m';
      if (isHigh) h += ' — afecta el rendimiento físico';
      h += '</div>';
    }
    h += '</div>';

    // ── Columna derecha: clima ──
    h += '<div class="stadium-climate">';
    if (sc.descripcion) {
      h += '<div class="weather-desc">' + esc(sc.descripcion) + '</div>';
    } else {
      h += '<div class="weather-desc" style="color:var(--text-4)">Clima no disponible</div>';
    }
    h += '<div class="weather-grid">';

    const wItems = [
      {icon:'🌡️', val:sc.temp, unit:'°C', label:'Temperatura'},
      {icon:'🥵', val:sc.sensacion, unit:'°C', label:'Sensación'},
      {icon:'💧', val:sc.humedad, unit:'%', label:'Humedad'},
      {icon:'💨', val:sc.viento, unit:' km/h', label:'Viento'},
    ];

    wItems.forEach(w => {
      h += '<div class="weather-item">';
      h += '<span class="wi-icon">' + w.icon + '</span>';
      h += '<span class="wi-val">' + (w.val != null ? w.val + w.unit : '—') + '</span>';
      h += '<span class="wi-label">' + w.label + '</span>';
      h += '</div>';
    });

    h += '</div>';         // close weather-grid
    h += '<div class="weather-note">Condiciones actuales &middot; Horario del partido: ' + fmtShort(date) + ' Santiago</div>';
    h += '</div>';         // close stadium-climate
    h += '</div>';         // close stadium-grid
    h += '</div>';         // close section
  } else {
    h += '<div class="section">';
    h += '<div class="section-title">🏟️ Estadio · Clima · Altura</div>';
    h += '<div class="stadium-loading">Cargando datos del estadio...</div>';
    h += '</div>';
  }

  // ═══ PLACEHOLDER: PLANTEL ═══
  h += '<div class="placeholder-section">';
  h += '<div class="ph-icon">👥</div>';
  h += '<div class="ph-title">Plantel · Forma reciente</div>';
  h += '<div class="ph-sub">Próximamente — convocados, lesiones, últimos 5 partidos</div>';
  h += '</div>';

  // ═══ PLACEHOLDER: H2H ═══
  h += '<div class="placeholder-section">';
  h += '<div class="ph-icon">📜</div>';
  h += '<div class="ph-title">Head-to-head · Historial</div>';
  h += '<div class="ph-sub">Próximamente — enfrentamientos previos entre ambos equipos</div>';
  h += '</div>';

  return h;
}

/* ═══════════ INIT ═══════════ */
(async () => {
  const main = $('#main');
  const loading = $('#loading');
  const footer = $('#footer');

  try {
    const data = await loadPartido();
    if (!data.ok) {
      if (loading) loading.remove();
      main.innerHTML = '<div class="error-state"><p>⚠️ ' + esc(data.error || 'Error al cargar el partido') + '</p></div>';
      if (footer) footer.style.display = '';
      return;
    }

    const html = renderPage(data);
    if (loading) loading.style.display = 'none';
    main.innerHTML = html;
    if (footer) footer.style.display = '';

    // Update page title
    const p = data.partido;
    document.title = p.equipo_local + ' vs ' + p.equipo_visitante + ' — Mundial 2026';

  } catch (e) {
    if (loading) loading.remove();
    main.innerHTML = '<div class="error-state"><p>🔌 Error de conexión: ' + esc(e.message) + '</p></div>';
    if (footer) footer.style.display = '';
  }
})();
</script>

</body>
</html>
````

## File: dashboard/.repomixignore
````
# OPSEC: Evitar fuga de credenciales y variables de entorno
.env
*.pem
*.key
credentials.json
config/secrets.yaml

# Optimización de Contexto (Evitar token bloat)
.git/
.venv/
node_modules/
__pycache__/
*.log
*.sqlite3
*.db
````

## File: dashboard/main.py
````python
_local_env = os.path.join(os.path.dirname(__file__), ".env")
⋮----
_key = os.getenv("ODDS_API_KEY_PRIMARY")
⋮----
_app_state = {}
⋮----
@asynccontextmanager
async def lifespan(app: FastAPI)
⋮----
app = FastAPI(title="Hermes Betting Intelligence", lifespan=lifespan)
⋮----
# ── Slug helpers ─────────────────────────────────────────────────────────────
⋮----
def _slugify(text: str) -> str
⋮----
"""Normaliza texto a slug: minúsculas, sin tildes, guiones por espacios."""
⋮----
text = text.lower().strip()
text = unicodedata.normalize('NFD', text)
text = text.encode('ascii', 'ignore').decode('utf-8')
text = re.sub(r'[^a-z0-9]+', '-', text)
⋮----
def _partido_slug(partido: dict) -> str
⋮----
"""Genera el slug esperado para un partido: local-vs-visitante."""
local = _slugify(partido.get('home_team', ''))
visita = _slugify(partido.get('away_team', ''))
⋮----
_static = os.path.join(os.path.dirname(__file__), "static")
⋮----
# ── Demo data ─────────────────────────────────────────────────────────────────
⋮----
def _demo_data(equipos, deporte)
⋮----
demos = {
data = demos.get(deporte, demos["soccer"])
⋮----
filtrado = [p for p in data
⋮----
# ── Endpoints ─────────────────────────────────────────────────────────────────
⋮----
@app.get("/", response_class=HTMLResponse)
async def index(request: Request)
⋮----
# ── Partido individual: página completa con análisis ──────────────────────────
⋮----
@app.get("/partido/{slug}", response_class=HTMLResponse)
async def partido_detalle(request: Request, slug: str)
⋮----
"""Busca el partido por slug (local-vs-visitante), ejecuta todo el
    pipeline de análisis y renderiza templates/partido.html."""
⋮----
# Buscar partido por slug
encontrado = None
⋮----
encontrado = p
⋮----
analizado = analizar_partido(encontrado)
surebets = detectar_surebets(analizado)
value_bets = calcular_valor_esperado(analizado)
⋮----
resena = generar_resena_cacheada(analizado)
⋮----
# ── Armar datos para el template ──
tz = ZoneInfo("America/Santiago")
commence_str = analizado.get("comienza_en", "")
⋮----
commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
⋮----
commence_utc = commence_utc.replace(tzinfo=ZoneInfo("UTC"))
⋮----
commence_utc = None
⋮----
fecha_santiago = ""
hora_santiago = ""
⋮----
stgo = commence_utc.astimezone(tz)
fecha_santiago = stgo.strftime("%A %d de %B").capitalize()
hora_santiago = stgo.strftime("%H:%M")
⋮----
probs = analizado.get("probabilidades_no_vig", {})
mejores = analizado.get("mejor_cuota", {})
casas = analizado.get("casas", [])
⋮----
# Badge flags
has_surebet = len(surebets) > 0
has_ev = len(value_bets) > 0
⋮----
# Calcular best odds por casa
over_under = analizado.get("over_under", [])
⋮----
# ── Construir HTML simple sin Jinja2 (mismo enfoque que index.html) ──
⋮----
# ── API: datos completos de un partido ────────────────────────────────────────
⋮----
@app.get("/api/partido/{slug}")
async def api_partido_detalle(slug: str)
⋮----
"""Retorna JSON con análisis completo de un partido por slug."""
⋮----
# ── Estadio + clima ──
estadio_clima = get_stadium_weather(
⋮----
# ── Mundial 2026: partidos del día con análisis completo ─────────────────────
⋮----
@app.get("/api/mundial/hoy")
async def mundial_hoy(dia: str = Query(default="hoy", description="Día a consultar: 'hoy' o 'manana'"))
⋮----
"""Retorna los partidos del Mundial del día con análisis completo:
    cuotas promedio, probabilidades no-vig, mejor cuota por casa,
    surebets, value bets (EV+), y over/under.
    Parámetro 'dia': 'hoy' (default) o 'manana'."""
⋮----
# ── Determinar fecha target en zona Santiago ──
⋮----
ahora_santiago = datetime.now(tz).date()
⋮----
target_date = ahora_santiago + timedelta(days=1)
⋮----
target_date = ahora_santiago
⋮----
resultados = []
⋮----
commence_str = p.get("commence_time", "")
⋮----
# ── Convertir commence_time (UTC) a fecha Santiago ──
⋮----
commence_santiago = commence_utc.astimezone(tz).date()
⋮----
analizado = analizar_partido(p)
⋮----
analizado["value_bets"] = value_bets  # para que content_agent los vea
⋮----
@app.post("/api/consultar")
async def consultar(request: Request)
⋮----
body = await request.json()
prompt = body.get("prompt", "").strip()
⋮----
# ── Detección de intención: ¿pregunta conversacional o consulta de partido? ──
chat_resp = responder_chat(prompt)
⋮----
analisis = analizar_prompt(prompt)
deporte = analisis["deporte"]
equipos = analisis["equipos"]
⋮----
es_demo = False
⋮----
es_demo = True
partidos = _demo_data(equipos, deporte)
error = None
⋮----
es_soccer = deporte == "soccer"
⋮----
_clima_cache: dict = {}  # coords → clima (una llamada por ubicación única)
⋮----
# Modelo de goles solo tiene sentido en fútbol
⋮----
modelo = calcular_modelo_goles(analizado)
dist = generar_distribucion_goles(modelo["lambda_local"], modelo["lambda_visitante"])
modelo_completo = {**modelo, "distribucion": dist}
⋮----
modelo_completo = None
⋮----
analisis_pro = generar_analisis_profesional(analizado, modelo_completo or {}, value_bets, surebets)
⋮----
# ── Enriquecimiento contextual ──────────────────────────────────────
home_raw = p.get("home_team", "")
away_raw = p.get("away_team", "")
⋮----
info_local = obtener_info_equipo(home_raw)
info_visit = obtener_info_equipo(away_raw)
⋮----
# Clima: usar coordenadas del equipo local (estadio local)
clima = None
⋮----
ckey = f"{info_local['lat']},{info_local['lon']}"
⋮----
clima = _clima_cache[ckey]
⋮----
forma_local = obtener_forma_equipo(home_raw, limite=5)
forma_visit = obtener_forma_equipo(away_raw, limite=5)
⋮----
enriquecimiento = {
⋮----
respuesta = {
⋮----
@app.get("/api/historial")
async def historial()
⋮----
@app.get("/api/consulta/{consulta_id}")
async def consulta_detalle(consulta_id: int)
⋮----
data = obtener_consulta_por_id(consulta_id)
⋮----
@app.get("/api/stats")
async def stats()
⋮----
@app.get("/api/predicciones")
async def predicciones(limite: int = 30)
⋮----
@app.get("/api/scheduler/status")
async def scheduler_status()
⋮----
@app.post("/api/scheduler/predicciones")
async def trigger_predicciones()
⋮----
result = ejecutar_predicciones_ahora(_app_state)
⋮----
@app.post("/api/scheduler/resultados")
async def trigger_resultados()
⋮----
result = ejecutar_resultados_ahora(_app_state)
⋮----
@app.get("/api/health")
async def health()
⋮----
# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD TÁCTICO — HUD estilo videojuego militar/FIFA
⋮----
# ── Datos estáticos del bracket (48 equipos, 16 grupos A-P) ───────────────────
# Placeholder hasta el sorteo oficial. Organizado por confederación/ranking.
⋮----
BRACKET_GRUPOS = [
⋮----
# ── Equipos por continente para el panel de rendimiento ───────────────────────
⋮----
CONTINENTE_MAP = {
⋮----
CONTINENT_COLORS = {
⋮----
CONTINENT_NAMES_ES = {
⋮----
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request)
⋮----
"""Página del dashboard táctico HUD."""
⋮----
@app.get("/api/dashboard")
async def api_dashboard()
⋮----
"""Retorna datos agregados para el dashboard táctico:
    bracket, estadios con clima en vivo, y equipos."""
⋮----
# ── Estadios con clima en vivo ──
stadiums = []
⋮----
clima = obtener_clima(info["lat"], info["lon"])
````

## File: dashboard/repomix-output.xml
````xml
This file is a merged representation of the entire codebase, combined into a single document by Repomix.

<file_summary>
This section contains a summary of this file.

<purpose>
This file contains a packed representation of the entire repository's contents.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.
</purpose>

<file_format>
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  - File path as an attribute
  - Full contents of the file
</file_format>

<usage_guidelines>
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.
</usage_guidelines>

<notes>
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Files are sorted by Git change count (files with more changes are at the bottom)
</notes>

</file_summary>

<directory_structure>
engine/
  content_agent.py
  db_manager.py
  goals_model.py
  hermes_chat.py
  match_data_agent.py
  nlp_parser.py
  odds_analyzer.py
  professional_analyst.py
  scheduler.py
  scores_fetcher.py
  surebet.py
  team_info.py
templates/
  dashboard.html
  index.html
  partido.html
main.py
requirements.txt
run.sh
start.sh
text_SofaScore_Betfair_sports_betting_dashboard_UI_design_patterns_compact_match_cards_20260609_021201.json
</directory_structure>

<files>
This section contains the contents of the repository's files.

<file path="engine/content_agent.py">
"""
Content Agent — Reseñas expertas de partidos del Mundial 2026
=============================================================
Genera análisis en español neutro latinoamericano usando Groq API (llama-3.3-70b-versatile)
con caché SQLite para no gastar tokens por cada visita al sitio.

Jerarquía: este agente escribe solo la tabla `resenas`. Ningún otro agente
la toca. Comunicación vía SQLite compartido (constitution III).
"""

import os
import sqlite3
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

from engine.db_manager import DB_PATH


GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"
TZ_SANTIAGO = ZoneInfo("America/Santiago")


# ── DB helpers (tabla resenas) ────────────────────────────────────────────────

def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _asegurar_tabla():
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS resenas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partido_id TEXT NOT NULL,
                fecha TEXT NOT NULL,
                resena TEXT NOT NULL,
                creada_en TEXT NOT NULL,
                UNIQUE(partido_id, fecha)
            );
        """)


# ── Prompt builder ────────────────────────────────────────────────────────────

def _construir_prompt(partido: dict) -> str:
    """Arma el prompt en español profesional con todos los datos relevantes."""

    local = partido.get("equipo_local", "Local")
    visita = partido.get("equipo_visitante", "Visitante")
    probs = partido.get("probabilidades_no_vig", {})
    mejores = partido.get("mejor_cuota", {})
    surebet_margen = partido.get("surebet_margen")
    casas = partido.get("casas", [])

    # Count houses and detect Pinnacle
    num_casas = len(casas)
    pinnacle_odds = None
    for c in casas:
        if c.get("nombre", "").lower() == "pinnacle":
            pinnacle_odds = c
            break

    lineas = [
        f"Equipos: {local} vs {visita}",
        f"Casas de apuestas consultadas: {num_casas}",
        "",
        "Probabilidades sin margen (no-vig):",
        f"  {local}: {probs.get('local', 'N/D')}%",
        f"  Empate: {probs.get('empate', 'N/D')}%",
        f"  {visita}: {probs.get('visitante', 'N/D')}%",
        "",
        "Mejores cuotas por resultado:",
    ]

    for clave, equipo in [("local", local), ("empate", "Empate"), ("visitante", visita)]:
        entrada = mejores.get(clave)
        if entrada and entrada.get("valor"):
            lineas.append(f"  {equipo}: {entrada['valor']} ({entrada.get('casa', '?')})")
        else:
            lineas.append(f"  {equipo}: sin dato")

    # Pinnacle sharp line
    if pinnacle_odds:
        lineas.append("")
        lineas.append("Línea sharp de Pinnacle (referencia del mercado):")
        lineas.append(f"  {local}: {pinnacle_odds.get('local', 'N/D')}")
        lineas.append(f"  Empate: {pinnacle_odds.get('empate', 'N/D')}")
        lineas.append(f"  {visita}: {pinnacle_odds.get('visitante', 'N/D')}")

    if surebet_margen is not None and surebet_margen < 1.0:
        retorno_garantizado = round((1 - surebet_margen) * 100, 2)
        lineas.append("")
        lineas.append(f"¡HAY SUREBET! Margen de arbitraje: {retorno_garantizado}% de ganancia garantizada.")

    # Value bets
    value_bets = partido.get("value_bets", [])
    if value_bets:
        lineas.append("")
        lineas.append("Value bets detectadas (EV+):")
        for vb in value_bets:
            lineas.append(f"  {vb.get('resultado', '?')} en {vb.get('casa', '?')} "
                          f"(cuota {vb.get('cuota', '?')}, EV: {vb.get('ev', '?')}%)")

    # Recent form if available
    forma = partido.get("forma", {})
    if forma:
        lineas.append("")
        lineas.append("Forma reciente:")
        if forma.get("local"):
            lineas.append(f"  {local}: {forma['local']}")
        if forma.get("visitante"):
            lineas.append(f"  {visita}: {forma['visitante']}")

    datos = "\n".join(lineas)

    prompt = f"""Eres un periodista deportivo profesional. Escribes para un sitio serio de análisis de fútbol, dirigido a apostadores informados.

Tu tono es periodismo deportivo de primer nivel (estilo ESPN o AS América). Escribes en español neutro latinoamericano, SIN coloquialismos regionales de ningún país. Prohibido usar 'la raja', 'che', 'bacán', 'weon', 'ostia', 'boludo', 'tío', 'guay' ni ningún modismo regional.

Datos del partido:

{datos}

Redacta un análisis de MÁXIMO 4 oraciones con estos criterios:

1. Indica qué equipo parte como favorito según las probabilidades reales (sin margen), mencionando el porcentaje exacto y que proviene del consenso de {num_casas} casas de apuestas.
2. Si hay datos de Pinnacle (línea sharp), compara sus cuotas con el promedio del mercado general. Si no hay, omite esta comparación.
3. Si se detectó value bet: explica por qué el valor esperado (EV) es positivo usando los números exactos de cuota, probabilidad real y EV%.
4. Si se detectó surebet: menciona las casas específicas involucradas y el retorno garantizado exacto.
5. Si hay datos de forma reciente, intégralos en el análisis. Si no hay, omite ese aspecto por completo.

Reglas estrictas:
- Idioma: español neutro latinoamericano. Cero modismos regionales. Cero coloquialismos.
- Tono: periodismo deportivo profesional, sobrio y técnico. Sin relleno conversacional.
- Cada oración debe contener al menos un dato numérico concreto (porcentaje, cuota, EV).
- NO uses markdown, bullets, formato ni emojis. Solo texto corrido.
- NO inventes datos que no aparecen arriba. Si un dato no está disponible, omite esa oración.
- NO incluyas frases genéricas como "recuerde apostar con responsabilidad", introducciones ni despedidas.
- Responde ÚNICAMENTE con las oraciones del análisis, separadas por punto y seguido."""

    return prompt


# ── Public API ────────────────────────────────────────────────────────────────

def generar_resena(partido_analizado: dict) -> str:
    """
    Llama a Groq API con modelo llama-3.3-70b-versatile para generar
    una reseña experta en español neutro latinoamericano.

    Retorna 2-3 párrafos de análisis, o string vacío si Groq falla.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return ""

    prompt = _construir_prompt(partido_analizado)

    try:
        resp = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": GROQ_MODEL,
                "messages": [
                    {"role": "system", "content": "Eres un periodista deportivo profesional. Escribes en español neutro latinoamericano, con tono de periodismo deportivo serio (estilo ESPN o AS América). Reglas inquebrantables: (1) Sin coloquialismos regionales de ningún país — nada de 'la raja', 'che', 'bacán', 'weon', 'ostia', 'boludo', 'tío', 'guay', ni ningún otro modismo. (2) Solo datos numéricos concretos. (3) Sin relleno conversacional ni frases de relleno. (4) Sin markdown, sin emojis, solo texto corrido."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
                "max_completion_tokens": 500,
            },
            timeout=25,
        )

        if resp.status_code == 200:
            body = resp.json()
            choices = body.get("choices", [])
            if choices:
                resena = choices[0].get("message", {}).get("content", "").strip()
                return resena
        return ""

    except (requests.Timeout, requests.ConnectionError, Exception):
        return ""


def generar_resena_cacheada(partido_analizado: dict) -> str:
    """
    Busca la reseña en SQLite (tabla resenas, clave = partido_id + fecha).
    Si no existe o es de ayer, la genera con generar_resena() y la guarda.
    Así no se gastan tokens de Groq en cada visita al sitio.

    La clave de caché es: partido_id + fecha del partido en zona Santiago.
    """
    _asegurar_tabla()

    partido_id = partido_analizado.get("id", "")
    if not partido_id:
        return ""

    # Determinar fecha del partido en Santiago
    commence_str = partido_analizado.get("comienza_en", "")
    try:
        commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
        if commence_utc.tzinfo is None:
            from zoneinfo import ZoneInfo as _ZI
            commence_utc = commence_utc.replace(tzinfo=_ZI("UTC"))
    except (ValueError, TypeError):
        return ""

    fecha_santiago = commence_utc.astimezone(TZ_SANTIAGO).date()
    fecha_str = fecha_santiago.isoformat()

    hoy_santiago = datetime.now(TZ_SANTIAGO).date()

    # Buscar en caché
    with _conn() as c:
        row = c.execute(
            "SELECT resena, creada_en, fecha FROM resenas WHERE partido_id=? AND fecha=?",
            (partido_id, fecha_str),
        ).fetchone()

    if row:
        try:
            creada_fecha = datetime.fromisoformat(row["creada_en"]).date()
        except (ValueError, TypeError):
            creada_fecha = None

        # Regenerar solo si la reseña se creó antes de hoy
        if creada_fecha and creada_fecha >= hoy_santiago:
            return row["resena"]

    # Generar nueva reseña
    resena = generar_resena(partido_analizado)
    if not resena:
        return ""

    # Guardar en caché (insert or replace)
    ahora = datetime.now(TZ_SANTIAGO).isoformat()
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO resenas (partido_id, fecha, resena, creada_en) VALUES (?,?,?,?)",
            (partido_id, fecha_str, resena, ahora),
        )

    return resena
</file>

<file path="engine/db_manager.py">
import sqlite3
import json
from datetime import datetime

DB_PATH = "/home/administrator/projects/flifli/dashboard/data/dashboard.db"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS consultas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt TEXT NOT NULL,
                deporte TEXT,
                equipos TEXT,
                respuesta_json TEXT,
                fuente_datos TEXT
            );

            CREATE TABLE IF NOT EXISTS partidos_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_api TEXT UNIQUE,
                deporte TEXT,
                equipo_local TEXT,
                equipo_visitante TEXT,
                cuotas_json TEXT,
                timestamp_consulta TEXT
            );

            CREATE TABLE IF NOT EXISTS predicciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partido_id TEXT UNIQUE,
                deporte TEXT,
                liga TEXT,
                equipo_local TEXT NOT NULL,
                equipo_visitante TEXT NOT NULL,
                fecha_partido TEXT,
                cuotas_json TEXT,
                prob_local REAL,
                prob_empate REAL,
                prob_visitante REAL,
                prediccion TEXT,
                confianza REAL,
                goles_esperados_local REAL,
                goles_esperados_visitante REAL,
                analisis_json TEXT,
                resultado_real TEXT,
                goles_real_local INTEGER,
                goles_real_visitante INTEGER,
                acertada INTEGER,
                timestamp_prediccion TEXT NOT NULL,
                timestamp_resultado TEXT
            );

            CREATE TABLE IF NOT EXISTS accuracy_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                deporte TEXT NOT NULL,
                total INTEGER DEFAULT 0,
                aciertos INTEGER DEFAULT 0,
                fallidos INTEGER DEFAULT 0,
                UNIQUE(fecha, deporte)
            );

            CREATE TABLE IF NOT EXISTS team_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                equipo TEXT NOT NULL,
                deporte TEXT,
                rival TEXT,
                fecha TEXT,
                goles_favor INTEGER,
                goles_contra INTEGER,
                resultado TEXT,
                partido_id TEXT
            );
        """)


# ── Consultas (historial de chat) ────────────────────────────────────────────

def guardar_consulta(prompt, deporte, equipos, respuesta, fuente="API TheOdds"):
    with _conn() as c:
        c.execute(
            "INSERT INTO consultas (timestamp, prompt, deporte, equipos, respuesta_json, fuente_datos) VALUES (?,?,?,?,?,?)",
            (datetime.now().isoformat(), prompt, deporte, json.dumps(equipos),
             json.dumps(respuesta), fuente),
        )


def obtener_historial(limite=30):
    with _conn() as c:
        rows = c.execute(
            "SELECT id, timestamp, prompt, deporte, equipos FROM consultas ORDER BY id DESC LIMIT ?",
            (limite,)
        ).fetchall()
    return [{"id": r["id"], "timestamp": r["timestamp"], "prompt": r["prompt"],
             "deporte": r["deporte"],
             "equipos": json.loads(r["equipos"]) if r["equipos"] else []} for r in rows]


def obtener_consulta_por_id(consulta_id):
    with _conn() as c:
        row = c.execute("SELECT * FROM consultas WHERE id=?", (consulta_id,)).fetchone()
    if not row:
        return None
    return {
        "id": row["id"], "timestamp": row["timestamp"], "prompt": row["prompt"],
        "deporte": row["deporte"],
        "equipos": json.loads(row["equipos"]) if row["equipos"] else [],
        "respuesta": json.loads(row["respuesta_json"]) if row["respuesta_json"] else {},
        "fuente": row["fuente_datos"],
    }


# ── Predicciones del sistema ──────────────────────────────────────────────────

def guardar_prediccion(partido_id, deporte, liga, equipo_local, equipo_visitante,
                       fecha_partido, cuotas, prob_local, prob_empate, prob_visitante,
                       prediccion, confianza, goles_local, goles_visitante, analisis):
    with _conn() as c:
        c.execute("""
            INSERT OR IGNORE INTO predicciones
            (partido_id, deporte, liga, equipo_local, equipo_visitante, fecha_partido,
             cuotas_json, prob_local, prob_empate, prob_visitante, prediccion, confianza,
             goles_esperados_local, goles_esperados_visitante, analisis_json,
             timestamp_prediccion)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            partido_id, deporte, liga, equipo_local, equipo_visitante, fecha_partido,
            json.dumps(cuotas), prob_local, prob_empate, prob_visitante,
            prediccion, confianza, goles_local, goles_visitante,
            json.dumps(analisis) if isinstance(analisis, dict) else str(analisis),
            datetime.now().isoformat(),
        ))


def obtener_predicciones_pendientes():
    with _conn() as c:
        rows = c.execute("""
            SELECT id, partido_id, prediccion, equipo_local, equipo_visitante,
                   fecha_partido, deporte
            FROM predicciones WHERE acertada IS NULL
            ORDER BY timestamp_prediccion DESC LIMIT 200
        """).fetchall()
    return [dict(r) for r in rows]


def actualizar_resultado_prediccion(pred_id, resultado_real, goles_local, goles_visitante, acertada):
    now = datetime.now().isoformat()
    with _conn() as c:
        c.execute("""
            UPDATE predicciones
            SET resultado_real=?, goles_real_local=?, goles_real_visitante=?,
                acertada=?, timestamp_resultado=?
            WHERE id=?
        """, (resultado_real, goles_local, goles_visitante, acertada, now, pred_id))

        row = c.execute("SELECT deporte FROM predicciones WHERE id=?", (pred_id,)).fetchone()
        if row:
            dep = row["deporte"] or "soccer"
            fecha = now[:10]
            c.execute("""
                INSERT INTO accuracy_stats (fecha, deporte, total, aciertos, fallidos)
                VALUES (?,?,1,?,?)
                ON CONFLICT(fecha, deporte) DO UPDATE SET
                    total=total+1, aciertos=aciertos+?, fallidos=fallidos+?
            """, (fecha, dep, acertada, 1 - acertada, acertada, 1 - acertada))

        # Store team results for form tracking
        pred = c.execute(
            "SELECT equipo_local, equipo_visitante FROM predicciones WHERE id=?", (pred_id,)
        ).fetchone()
        if pred and goles_local is not None:
            local, visit = pred["equipo_local"], pred["equipo_visitante"]
            r_local = "W" if goles_local > goles_visitante else "L" if goles_local < goles_visitante else "D"
            r_visit = "W" if goles_visitante > goles_local else "L" if goles_visitante < goles_local else "D"
            c.execute("""
                INSERT INTO team_results (equipo, rival, fecha, goles_favor, goles_contra, resultado, partido_id)
                VALUES (?,?,?,?,?,?,?),(?,?,?,?,?,?,?)
            """, (local, visit, now[:10], goles_local, goles_visitante, r_local, pred_id,
                  visit, local, now[:10], goles_visitante, goles_local, r_visit, pred_id))


def obtener_forma_equipo(equipo, limite=5):
    with _conn() as c:
        rows = c.execute("""
            SELECT fecha, rival, goles_favor, goles_contra, resultado
            FROM team_results WHERE equipo=?
            ORDER BY fecha DESC LIMIT ?
        """, (equipo, limite)).fetchall()
    return [dict(r) for r in rows]


def obtener_stats_globales():
    with _conn() as c:
        g = c.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN acertada=1 THEN 1 ELSE 0 END) as aciertos,
                SUM(CASE WHEN acertada=0 THEN 1 ELSE 0 END) as fallidos,
                SUM(CASE WHEN acertada IS NULL THEN 1 ELSE 0 END) as pendientes
            FROM predicciones
        """).fetchone()

        por_dep = c.execute("""
            SELECT deporte,
                COUNT(*) as total,
                SUM(CASE WHEN acertada=1 THEN 1 ELSE 0 END) as aciertos
            FROM predicciones WHERE acertada IS NOT NULL
            GROUP BY deporte
        """).fetchall()

        tendencia = c.execute("""
            SELECT fecha, SUM(total) as t, SUM(aciertos) as a
            FROM accuracy_stats GROUP BY fecha ORDER BY fecha DESC LIMIT 30
        """).fetchall()

    total = g["total"] or 0
    aciertos = g["aciertos"] or 0
    fallidos = g["fallidos"] or 0
    pendientes = g["pendientes"] or 0
    pct = round(aciertos / (aciertos + fallidos) * 100, 1) if (aciertos + fallidos) > 0 else 0

    return {
        "total": total,
        "aciertos": aciertos,
        "fallidos": fallidos,
        "pendientes": pendientes,
        "porcentaje_global": pct,
        "por_deporte": [
            {"deporte": r["deporte"], "total": r["total"], "aciertos": r["aciertos"],
             "porcentaje": round(r["aciertos"] / r["total"] * 100, 1) if r["total"] else 0}
            for r in por_dep
        ],
        "tendencia": [
            {"fecha": r["fecha"], "total": r["t"], "aciertos": r["a"],
             "pct": round(r["a"] / r["t"] * 100, 1) if r["t"] else 0}
            for r in tendencia
        ],
    }


def obtener_predicciones_recientes(limite=30):
    with _conn() as c:
        rows = c.execute("""
            SELECT id, equipo_local, equipo_visitante, deporte, liga, fecha_partido,
                   prediccion, confianza, resultado_real, acertada, timestamp_prediccion,
                   prob_local, prob_empate, prob_visitante,
                   goles_esperados_local, goles_esperados_visitante,
                   goles_real_local, goles_real_visitante
            FROM predicciones ORDER BY timestamp_prediccion DESC LIMIT ?
        """, (limite,)).fetchall()
    return [dict(r) for r in rows]
</file>

<file path="engine/goals_model.py">
import math


def _poisson(lam, k):
    if lam <= 0 or k < 0:
        return 0.0
    return (lam ** k) * math.exp(-lam) / math.factorial(k)


def _prob_over(lam, threshold=2.5):
    cutoff = int(threshold)
    return 1.0 - sum(_poisson(lam, k) for k in range(cutoff + 1))


def _solve_lambda(over_prob, threshold=2.5):
    over_prob = min(0.92, max(0.08, over_prob))
    lo, hi = 0.01, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if _prob_over(mid, threshold) < over_prob:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def calcular_modelo_goles(partido_analizado):
    best_over, best_under = None, None
    for ou_entry in partido_analizado.get("over_under", []):
        for m in ou_entry.get("mercados", []):
            if m.get("punto") == 2.5:
                cuota = m.get("cuota", 0)
                if cuota > 1:
                    if m.get("nombre") == "Over":
                        if best_over is None or cuota > best_over:
                            best_over = cuota
                    elif m.get("nombre") == "Under":
                        if best_under is None or cuota > best_under:
                            best_under = cuota

    if best_over and best_under:
        inv_o, inv_u = 1.0 / best_over, 1.0 / best_under
        prob_over = inv_o / (inv_o + inv_u)
    elif best_over:
        prob_over = 1.0 / best_over
    else:
        prob_over = 0.52

    prob_over = min(0.92, max(0.08, prob_over))
    lambda_total = _solve_lambda(prob_over)

    probs = partido_analizado.get("probabilidades_no_vig", {})
    prob_local = probs.get("local") or 37.0
    prob_visit = probs.get("visitante") or 30.0
    total_p = prob_local + prob_visit if (prob_local + prob_visit) > 0 else 67.0

    share_raw = prob_local / total_p
    share_local = 0.7 * share_raw + 0.3 * 0.55
    share_local = min(0.72, max(0.38, share_local))

    lambda_local = round(lambda_total * share_local, 2)
    lambda_visit = round(lambda_total * (1 - share_local), 2)

    return {
        "lambda_total": round(lambda_total, 2),
        "lambda_local": lambda_local,
        "lambda_visitante": lambda_visit,
        "prob_over_2_5": round(prob_over * 100, 1),
        "prob_under_2_5": round((1 - prob_over) * 100, 1),
    }


def generar_distribucion_goles(lambda_local, lambda_visitante, max_g=5):
    local_dist = {k: round(_poisson(lambda_local, k) * 100, 2) for k in range(max_g + 1)}
    visit_dist = {k: round(_poisson(lambda_visitante, k) * 100, 2) for k in range(max_g + 1)}

    matrix = {}
    for i in range(max_g + 1):
        for j in range(max_g + 1):
            matrix[f"{i}-{j}"] = round(_poisson(lambda_local, i) * _poisson(lambda_visitante, j) * 100, 2)

    top_scores = sorted(matrix.items(), key=lambda x: x[1], reverse=True)[:6]

    prob_local_gana = round(sum(v for k, v in matrix.items()
                                if int(k.split("-")[0]) > int(k.split("-")[1])), 1)
    prob_empate_gol = round(sum(v for k, v in matrix.items()
                                if k.split("-")[0] == k.split("-")[1]), 1)
    prob_visit_gana = round(sum(v for k, v in matrix.items()
                                if int(k.split("-")[0]) < int(k.split("-")[1])), 1)

    return {
        "local_dist": local_dist,
        "visitante_dist": visit_dist,
        "matrix": matrix,
        "top_resultados": [{"marcador": k, "prob": v} for k, v in top_scores],
        "prob_local_gana_gol": prob_local_gana,
        "prob_empate_gol": prob_empate_gol,
        "prob_visita_gana_gol": prob_visit_gana,
        "resultado_mas_probable": top_scores[0][0] if top_scores else "1-1",
    }
</file>

<file path="engine/hermes_chat.py">
"""
Hermes Chat — Motor conversacional con base de conocimiento del sistema.
Responde preguntas sobre conceptos, métricas y funcionamiento de la app.
"""
import os
import re

# ── Base de conocimiento ───────────────────────────────────────────────────────

KB: dict[str, str] = {

"evitar": """🔴 **EVITAR** — La señal más conservadora de Hermes.

Aparece cuando el análisis estadístico detecta que **no hay ventaja real** en apostar a ese partido. Las cuotas del mercado reflejan correctamente las probabilidades reales y las casas no cometen errores explotables.

**¿Cuándo se activa?**
- EV (Valor Esperado) menor al 2%
- Probabilidad del favorito menor al 55%
- Sin discrepancias entre lo que estima el modelo y lo que ofrecen las casas

**¿Significa que el favorito va a perder?** No. Significa que apostar aquí no tiene ventaja estadística a largo plazo. Un apostador profesional solo entra cuando las probabilidades están a su favor — si no hay ventaja, no hay apuesta.

🧠 Regla de oro: EVITAR = el mercado ya lo sabe. No regales dinero.""",

"apostar": """🟢 **APOSTAR** — La señal más fuerte de Hermes.

Se activa cuando el sistema detecta una **oportunidad real de valor** — es decir, que las cuotas del mercado subestiman la probabilidad real de un resultado.

**¿Cuándo aparece?**
- EV positivo mayor al 5% (las casas están pagando más de lo que deberían)
- Probabilidad real del favorito mayor al 55%
- Consenso entre múltiples casas de apuestas

**¿Es garantía de ganar?** No existe tal cosa. APOSTAR significa que a largo plazo, si apuestas sistemáticamente en situaciones así, tendrás ganancia. Una apuesta individual puede perderse — el valor se demuestra en volumen.

📊 Stake sugerido: entre 1-5% del bankroll según el EV detectado.""",

"considerar": """🟡 **CONSIDERAR** — Señal intermedia de Hermes.

Hay indicios de ventaja pero no son lo suficientemente sólidos como para apostar con convicción. El mercado tiene una leve ineficiencia o el favorito tiene buena probabilidad pero la cuota no paga suficiente.

**¿Cuándo aparece?**
- EV entre 2-5%
- Favorito con probabilidad mayor al 62% aunque el EV sea bajo
- Situaciones donde monitorear el movimiento de cuotas puede revelar más

**Recomendación:** Si decides entrar, usa stake mínimo (1-2% bankroll) y revisa cómo se mueven las cuotas en las horas previas al partido. Un movimiento hacia tu selección confirma la ventaja.""",

"ev": """📊 **EV (Expected Value / Valor Esperado)**

El EV es el corazón del análisis profesional de apuestas. Mide cuánto ganarías (o perderías) en promedio por cada peso apostado a largo plazo.

**Fórmula:**
```
EV = (Probabilidad_real × Cuota) - 1
```

**Ejemplo:**
- Cuota ofrecida: 2.10 (implica 47.6% de probabilidad)
- Probabilidad real calculada: 55%
- EV = (0.55 × 2.10) - 1 = +15.5%

Eso significa que por cada $1.000 apostado, esperas ganar $155 a largo plazo.

**EV positivo = Value Bet = oportunidad.**
**EV negativo = las casas tienen ventaja = pierde a largo plazo.**

Hermes calcula el EV usando las probabilidades No-Vig vs las cuotas disponibles.""",

"surebet": """💎 **Surebet (Arbitraje deportivo)**

Un surebet es una situación donde las cuotas de diferentes casas permiten apostar en TODOS los resultados posibles y garantizar ganancia sin importar quién gane.

**¿Cómo es posible?**
Las casas de apuestas compiten entre sí y a veces sus márgenes generan una brecha explotable.

**Ejemplo:**
- Casa A paga 2.10 al Local
- Casa B paga 2.15 al Visitante
- Si la suma de (1/2.10 + 1/2.15) < 1.0, hay surebet

**En Hermes:**
Cuando detectas 💎 SUREBET, el sistema te muestra el % de retorno garantizado y cómo distribuir el capital entre las casas. Sin riesgo de perder.

⚠️ Atención: los surebets requieren actuar rápido — las cuotas cambian. También pueden llevar a limitación de cuenta si las casas detectan el patrón.""",

"poisson": """🔢 **Modelo de Goles Poisson**

Hermes usa la distribución de Poisson para modelar cuántos goles marcará cada equipo. Es el modelo estadístico más usado por analistas profesionales y quants de apuestas.

**¿Qué es lambda (λ)?**
Lambda es el promedio de goles esperados por equipo. Se calcula invirtiendo las cuotas Over/Under del mercado:
- λ_total: goles esperados del partido completo
- λ_local: porción de goles para el equipo local
- λ_visitante: porción para el visitante

**¿Para qué sirve?**
- Calcular la probabilidad exacta de cada marcador (1-0, 2-1, etc.)
- Estimar Over/Under 2.5 con mayor precisión que las cuotas brutas
- Detectar si el mercado Over/Under está mal priceado

**Ejemplo:**
Si λ_local = 1.5 y λ_visitante = 1.0, el marcador más probable es 1-0 (12%) seguido de 1-1 (12%).""",

"kelly": """📐 **Criterio de Kelly**

El Criterio de Kelly es una fórmula matemática para calcular el tamaño óptimo de apuesta que maximiza el crecimiento del bankroll a largo plazo.

**Fórmula Kelly completa:**
```
f* = (b × p - q) / b
```
- b = cuota decimal - 1
- p = probabilidad real de ganar
- q = probabilidad de perder (1 - p)

**En Hermes** se usa Kelly al 25% (fracción de Kelly) para ser más conservador y reducir la varianza:
```
Stake = (Kelly_completo × 0.25) × Bankroll
```

**¿Por qué 25%?** El Kelly completo puede ser agresivo y sufrir rachas malas dolorosas. El Kelly fraccionado protege el bankroll con menor varianza a cambio de crecimiento más lento pero más estable.""",

"no_vig": """⚖️ **Probabilidades No-Vig (Sin margen)**

Las casas de apuestas incluyen un margen (vig o juice) en sus cuotas para garantizar su ganancia. Las probabilidades brutas suman más del 100%.

**Ejemplo:**
- Cuota local 2.00 → implica 50%
- Cuota empate 3.50 → implica 28.6%
- Cuota visitante 3.80 → implica 26.3%
- **Total: 104.9%** — ese 4.9% es el margen de la casa

**No-Vig** elimina ese margen para ver las probabilidades REALES que el mercado asigna a cada resultado:
```
Prob_no_vig = (1/cuota) / suma_de_inversas
```

Hermes siempre muestra probabilidades No-Vig para que compares con tu propio modelo sin el sesgo de la casa.""",

"cuotas": """💹 **Cuotas (Odds) — Cómo leerlas**

Hermes usa cuotas en formato **decimal europeo** (el más intuitivo).

**¿Qué significa una cuota?**
La cuota es el multiplicador de tu apuesta si ganas.
- Cuota 2.50 → por $1.000 apostados ganas $2.500 (beneficio neto: $1.500)
- Cuota 1.20 → muy favorito, ganas $1.200 (beneficio: $200)
- Cuota 5.00 → gran outsider, ganas $5.000 (beneficio: $4.000)

**Mejor cuota:**
Hermes muestra en 🟢 verde la mejor cuota disponible entre todas las casas consultadas. Siempre apuesta en la casa que mejor paga.

**Cuota promedio:**
Promedio entre todas las casas — útil para calcular probabilidades de mercado.""",

"scheduler": """⏰ **Scheduler Automático**

Hermes tiene dos jobs automáticos que corren todos los días sin que hagas nada:

**📅 07:00 (hora Santiago)**
Descarga todos los partidos del día para las ligas configuradas → calcula predicciones automáticas → las guarda en la base de datos para tracking.

**📊 23:00 (hora Santiago)**
Busca los resultados reales de los partidos del día → los compara con las predicciones guardadas → actualiza la tabla de aciertos/fallos → aprende.

**¿Cómo ver el historial?**
Tab "Predicciones" → muestra todas las predicciones con su resultado real y si acertó o no.

**Ejecutar manualmente:**
En el tab "Sistema" puedes forzar ambos jobs cuando quieras. Útil si quieres actualizar datos sin esperar.""",

"forma": """📊 **Forma reciente del equipo**

La sección "Forma Reciente" muestra los últimos 5 resultados de cada equipo con chips de color:
- 🟢 **W** = Victoria
- 🟡 **D** = Empate
- 🔴 **L** = Derrota

**¿De dónde vienen estos datos?**
El sistema aprende con el tiempo. Cada noche a las 23:00 el scheduler verifica los resultados reales y los guarda. Al principio estará vacío — se va llenando solo con el uso.

**¿Por qué importa la forma?**
Un equipo en racha ganadora tiene factores psicológicos y físicos a favor. El modelo Poisson base no captura esto — la forma es información adicional cualitativa.""",

"estadio_clima": """🏟️ **Estadio, Clima y Altitud**

Hermes muestra información contextual clave que las casas de apuestas a menudo ignoran:

**Altitud:**
La altitud afecta el rendimiento físico de equipos no adaptados. El caso extremo es Cobresal en El Salvador (2.600 msnm) — los rivales visitantes siempre sufren en los primeros 45 minutos. Hermes marca ⚠️ cuando la altitud supera 1.500m.

**Clima:**
Temperatura, viento y humedad afectan el estilo de juego. Un partido con viento >40 km/h reduce los centros y el juego aéreo — impacta directamente el marcador.

**Ventaja local:**
% histórico de victorias del equipo en su estadio. Hermes lo cruza con las probabilidades del mercado para detectar si el mercado está subestimando la ventaja de jugar en casa.""",

"como_funciona": """⚡ **Cómo funciona Hermes Betting Intelligence**

Soy Hermes — tu analista profesional de apuestas deportivas. Así es mi flujo:

**1. Consultas en lenguaje natural**
Escribe lo que necesitas: "Colo-Colo hoy", "partidos NBA", "quien gana Real Madrid", "primera chilena de hoy".

**2. Datos en tiempo real**
Consulto TheOddsAPI v4 con cuotas de múltiples casas (Pinnacle, Bet365, Betway, Unibet y más). Caché de 30 minutos para no gastar créditos.

**3. Análisis automático**
Para cada partido calculo:
- Probabilidades No-Vig (reales sin margen)
- Modelo Poisson de goles (solo fútbol)
- Value Bets con EV positivo
- Surebets entre casas
- Señal: APOSTAR / CONSIDERAR / EVITAR

**4. Contexto enriquecido**
Estadio, ciudad, altitud, clima en tiempo real, forma reciente del equipo.

**5. Aprendizaje automático**
A las 07:00 genero predicciones diarias. A las 23:00 verifico resultados y aprendo. El tab "Predicciones" muestra el historial de aciertos.

💬 **Puedes preguntarme cualquier cosa aquí mismo** sobre lo que te muestro.""",

"ayuda": """💡 **¿En qué te puedo ayudar?**

Puedo hacer dos tipos de cosas:

**🔍 Análisis de partidos:**
- "Colo-Colo partidos de hoy"
- "Real Madrid vs Barcelona análisis"
- "Partidos de la Premier League"
- "Lakers NBA pronostico"
- "Primera chilena de hoy"

**💬 Explicarte cualquier concepto:**
- "¿Qué significa EVITAR?"
- "¿Cómo funciona el modelo Poisson?"
- "¿Qué es un surebet?"
- "¿Cómo se calcula el EV?"
- "¿Para qué sirve Kelly?"
- "¿Qué es No-Vig?"
- "¿Cómo funciona el scheduler?"

También puedes preguntarme sobre cualquier métrica o cuadro que veas en pantalla. ¡Dispara!""",
}

# ── Patrones de intención ─────────────────────────────────────────────────────

_QUESTION_PATTERNS = [
    r"qu[eé]\s+(significa|quiere\s+decir|es|son|fue|hace|muestra|indica)",
    r"c[oó]mo\s+(funciona|se\s+calcula|se\s+usa|lo\s+uso|interpreto|leer?)",
    r"para\s+qu[eé]\s+sirve",
    r"explic[a-z]*",
    r"no\s+entiendo",
    r"ayuda[m]?[e]?",
    r"qu[eé]\s+puedo\s+(preguntar|hacer|pedir|consultar)",
    r"qu[eé]\s+puedes\s+(hacer|decirme|mostrarme)",
    r"por\s+qu[eé]\s+(dice|marca|muestra|aparece|sale|apareci[oó])",
    r"cu[aá]ndo\s+(aparece|se\s+activa|marca)",
    r"qu[eé]\s+significa\s+(el\s+)?(rojo|verde|amarillo|cuadro|badge|señal)",
    r"\?$",   # cualquier cosa que termine en ?
]

_CONCEPT_MAP: dict[str, list[str]] = {
    "evitar":        ["evitar", "rojo", "señal roja", "cuadro rojo", "no apostar", "por qué evitar"],
    "apostar":       ["apostar", "verde", "señal verde", "cuadro verde"],
    "considerar":    ["considerar", "amarillo", "señal amarilla"],
    "ev":            ["ev", "valor esperado", "value bet", "ev positivo", "ev+", "expected value"],
    "surebet":       ["surebet", "sure bet", "arbitraje", "arb", "apuesta segura", "garantizado", "garantizada"],
    "poisson":       ["poisson", "distribución", "goles esperados", "lambda", "modelo goles", "modelo de goles"],
    "kelly":         ["kelly", "criterio kelly", "stake kelly", "fracción kelly"],
    "no_vig":        ["no vig", "novig", "sin margen", "probabilidad real", "prob real", "sin vig"],
    "cuotas":        ["cuota", "cuotas", "odds", "decimal", "cómo leer cuota"],
    "scheduler":     ["scheduler", "predicciones automáticas", "job", "automático", "07:00", "23:00", "horario"],
    "forma":         ["forma", "últimos partidos", "ultimos partidos", "historial", "racha", "w d l"],
    "estadio_clima": ["estadio", "clima", "altitud", "temperatura", "ventaja local", "viento", "altura"],
    "como_funciona": ["cómo funciona", "como funciona", "cómo usar", "como usar", "cómo te uso",
                      "como te uso", "qué puedo", "que puedo", "cómo usas", "como usas"],
    "ayuda":         ["ayuda", "help", "que haces", "qué haces", "menu", "opciones", "comandos"],
}


def _is_conversational(texto: str) -> bool:
    t = texto.lower().strip()
    for pat in _QUESTION_PATTERNS:
        if re.search(pat, t):
            return True
    for concept_keywords in _CONCEPT_MAP.values():
        for kw in concept_keywords:
            if kw in t and len(t) < 80:  # frase corta + concepto = pregunta
                return True
    return False


def _find_topic(texto: str) -> str | None:
    t = texto.lower()
    for topic, keywords in _CONCEPT_MAP.items():
        for kw in keywords:
            if kw in t:
                return topic
    return None


def _try_claude_chat(texto: str, contexto_extra: str = "") -> str | None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        system = (
            "Eres Hermes, el asistente experto de Hermes Betting Intelligence. "
            "Responde en español. Sé claro, directo y útil. Máximo 200 palabras. "
            "Usa formato markdown con **negritas** para términos clave. "
            "El usuario está en la app de análisis de apuestas deportivas.\n\n"
            "CONCEPTOS DEL SISTEMA:\n"
            "- Señales: APOSTAR (🟢 EV>5%, prob>55%), CONSIDERAR (🟡 EV 2-5%), EVITAR (🔴 sin ventaja)\n"
            "- EV = (prob_real × cuota) - 1 — mide ventaja esperada\n"
            "- No-Vig = probabilidades sin margen de casa\n"
            "- Surebet = apostar todos los resultados y ganar sin importar el marcador\n"
            "- Poisson = modelo estadístico de goles esperados (solo fútbol)\n"
            "- Kelly 25% = fórmula de tamaño óptimo de apuesta\n"
            "- Scheduler: predicciones 07:00, resultados 23:00 (hora Santiago)\n"
            f"{contexto_extra}"
        )
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=350,
            system=system,
            messages=[{"role": "user", "content": texto}],
        )
        return response.content[0].text
    except Exception:
        return None


def responder_chat(texto: str) -> dict:
    """
    Devuelve {"tipo": "chat", "respuesta": "..."} si es pregunta conversacional,
    o None si debe procesarse como consulta de partido.
    """
    if not _is_conversational(texto):
        return None

    topic = _find_topic(texto)

    # Intentar con Claude si está disponible
    claude_resp = _try_claude_chat(texto)
    if claude_resp:
        return {"tipo": "chat", "respuesta": claude_resp, "fuente": "claude-ai"}

    # Fallback: base de conocimiento
    if topic and topic in KB:
        return {"tipo": "chat", "respuesta": KB[topic], "fuente": "knowledge-base"}

    # Respuesta genérica de ayuda
    return {"tipo": "chat", "respuesta": KB["ayuda"], "fuente": "knowledge-base"}
</file>

<file path="engine/match_data_agent.py">
"""
match_data_agent.py — Estadios del Mundial 2026 + Clima en vivo

Combina datos estáticos de los 16 estadios del Mundial 2026 con clima en
tiempo real vía OpenWeather. Cachea todo en SQLite para no saturar APIs.

Etiqueta: estadio + clima + altura
"""

import os
import json
import sqlite3
import unicodedata
from datetime import datetime
import requests

# ── DB path (misma base de datos del dashboard) ───────────────────────────────
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "dashboard.db"
)

# ── Claves de API ────────────────────────────────────────────────────────────
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

# ── TTL de caché ─────────────────────────────────────────────────────────────
MATCH_DATA_TTL = 24 * 3600   # 24 horas (no cambia durante el torneo)
CLIMA_TTL = 2 * 3600         # 2 horas

# ═══════════════════════════════════════════════════════════════════════════════
# PASO 1 — Diccionario estático de los 16 estadios del Mundial 2026
# ═══════════════════════════════════════════════════════════════════════════════

ESTADIOS_WC2026 = {
    "MetLife Stadium": {
        "ciudad": "East Rutherford, NJ",
        "pais": "USA",
        "lat": 40.8128,
        "lon": -74.0742,
        "capacidad": 82500,
        "altitud_m": 3,
    },
    "SoFi Stadium": {
        "ciudad": "Los Ángeles, CA",
        "pais": "USA",
        "lat": 33.9534,
        "lon": -118.3392,
        "capacidad": 70240,
        "altitud_m": 80,
    },
    "AT&T Stadium": {
        "ciudad": "Arlington, TX",
        "pais": "USA",
        "lat": 32.7480,
        "lon": -97.0930,
        "capacidad": 80000,
        "altitud_m": 180,
    },
    "Arrowhead Stadium": {
        "ciudad": "Kansas City, MO",
        "pais": "USA",
        "lat": 39.0489,
        "lon": -94.4839,
        "capacidad": 76000,
        "altitud_m": 265,
    },
    "Bank of America Stadium": {
        "ciudad": "Charlotte, NC",
        "pais": "USA",
        "lat": 35.2258,
        "lon": -80.8529,
        "capacidad": 75000,
        "altitud_m": 230,
    },
    "Levi's Stadium": {
        "ciudad": "Santa Clara, CA",
        "pais": "USA",
        "lat": 37.4033,
        "lon": -121.9694,
        "capacidad": 68500,
        "altitud_m": 17,
    },
    "Lincoln Financial Field": {
        "ciudad": "Filadelfia, PA",
        "pais": "USA",
        "lat": 39.9008,
        "lon": -75.1675,
        "capacidad": 69800,
        "altitud_m": 12,
    },
    "Gillette Stadium": {
        "ciudad": "Foxborough, MA",
        "pais": "USA",
        "lat": 42.0909,
        "lon": -71.2643,
        "capacidad": 65800,
        "altitud_m": 18,
    },
    "Hard Rock Stadium": {
        "ciudad": "Miami, FL",
        "pais": "USA",
        "lat": 25.9580,
        "lon": -80.2389,
        "capacidad": 65000,
        "altitud_m": 3,
    },
    "Empower Field at Mile High": {
        "ciudad": "Denver, CO",
        "pais": "USA",
        "lat": 39.7439,
        "lon": -105.0201,
        "capacidad": 76125,
        "altitud_m": 1609,
    },
    "Lumen Field": {
        "ciudad": "Seattle, WA",
        "pais": "USA",
        "lat": 47.5952,
        "lon": -122.3316,
        "capacidad": 68740,
        "altitud_m": 9,
    },
    "BC Place": {
        "ciudad": "Vancouver, BC",
        "pais": "Canadá",
        "lat": 49.2768,
        "lon": -123.1118,
        "capacidad": 54500,
        "altitud_m": 3,
    },
    "BMO Field": {
        "ciudad": "Toronto, ON",
        "pais": "Canadá",
        "lat": 43.6333,
        "lon": -79.4187,
        "capacidad": 45000,
        "altitud_m": 100,
    },
    "Estadio Azteca": {
        "ciudad": "Ciudad de México",
        "pais": "México",
        "lat": 19.3029,
        "lon": -99.1505,
        "capacidad": 87500,
        "altitud_m": 2240,
    },
    "Estadio BBVA": {
        "ciudad": "Monterrey",
        "pais": "México",
        "lat": 25.6693,
        "lon": -100.2466,
        "capacidad": 51000,
        "altitud_m": 538,
    },
    "Estadio Akron": {
        "ciudad": "Guadalajara",
        "pais": "México",
        "lat": 20.6869,
        "lon": -103.4667,
        "capacidad": 49850,
        "altitud_m": 1545,
    },
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def _conn():
    """Conexión SQLite con row_factory."""
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _init_tables():
    """Crea las tablas de caché si no existen."""
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS match_data (
                partido_id TEXT NOT NULL,
                estadio_json TEXT NOT NULL,
                fecha_consulta TEXT NOT NULL,
                PRIMARY KEY (partido_id)
            );

            CREATE TABLE IF NOT EXISTS clima_cache (
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                clima_json TEXT NOT NULL,
                fecha_consulta TEXT NOT NULL,
                PRIMARY KEY (lat, lon)
            );
        """)


def _normalizar(texto: str) -> str:
    """Normaliza texto para comparación fuzzy: sin tildes, minúsculas."""
    if not texto:
        return ""
    t = texto.lower().strip()
    t = unicodedata.normalize("NFD", t)
    t = t.encode("ascii", "ignore").decode("utf-8")
    return t


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 2 — obtener_datos_partido (heurística equipo→estadio + caché SQLite)
# ═══════════════════════════════════════════════════════════════════════════════

# ── Clasificación de selecciones por confederación ────────────────────────────
# Nombres normalizados (múltiples variantes en español e inglés).

EQUIPOS_CONCACAF_HOSTS = {
    "mexico", "méxico",
    "usa", "united states", "estados unidos", "eeuu", "ee.uu.",
    "canada", "canadá",
}

EQUIPOS_EUROPA = {
    "alemania", "germany", "francia", "france", "españa", "spain",
    "inglaterra", "england", "italia", "italy", "portugal",
    "paises bajos", "netherlands", "holanda", "belgica", "belgium",
    "croacia", "croatia", "suiza", "switzerland", "dinamarca", "denmark",
    "serbia", "polonia", "poland", "ucrania", "ukraine", "austria",
    "hungria", "hungary", "escocia", "scotland", "noruega", "norway",
    "suecia", "sweden", "grecia", "greece", "republica checa",
    "czech republic", "chequia", "turquia", "turkey", "rumania", "romania",
    "eslovaquia", "slovakia", "eslovenia", "slovenia", "gales", "wales",
    # variantes normalizadas (sin tilde, para _normalizar)
    "espana",
}

EQUIPOS_SUDAMERICA = {
    "argentina", "brasil", "brazil", "uruguay", "colombia",
    "chile", "peru", "perú", "ecuador", "paraguay", "bolivia",
    "venezuela",
}

EQUIPOS_AFRICA = {
    "marruecos", "morocco", "senegal", "senegal", "nigeria",
    "egipto", "egypt", "ghana", "camerun", "cameroon", "camerún",
    "costa de marfil", "ivory coast", "cote d'ivoire", "tunez", "tunisia",
    "túnez", "argelia", "algeria", "sudafrica", "south africa",
    "mali", "burkina faso", "congo", "rdc", "rd congo",
}

EQUIPOS_ASIA = {
    "japon", "japan", "japón", "corea del sur", "south korea",
    "arabia saudita", "saudi arabia", "iran", "irán",
    "australia", "qatar", "emiratos arabes unidos", "uae",
    "uzbekistan", "uzbekistán", "china", "irak", "iraq",
    "jordania", "jordan", "oman", "omán", "bahrein", "bahrain",
    "tailandia", "thailand", "vietnam", "indonesia",
}

# ── Heurística de equipo → estadio ────────────────────────────────────────────

def _determinar_estadio(equipo_local: str, equipo_visitante: str) -> str:
    """
    Determina el estadio del Mundial 2026 según los equipos enfrentados.

    Reglas (en orden de prioridad):
      1. México presente        → Estadio Azteca
      2. USA / Estados Unidos   → AT&T Stadium
      3. Canadá                 → BC Place
      4. Default (resto)        → MetLife Stadium
         (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)

    El estadio retornado es una clave de ESTADIOS_WC2026.
    """
    norm_local = _normalizar(equipo_local)
    norm_visita = _normalizar(equipo_visitante)
    ambos = {norm_local, norm_visita}

    # 1. México → Azteca
    if ambos & {"mexico", "méxico"}:
        return "Estadio Azteca"

    # 2. USA → AT&T Stadium
    if ambos & {"usa", "united states", "estados unidos", "eeuu", "ee.uu."}:
        return "AT&T Stadium"

    # 3. Canadá → BC Place
    if ambos & {"canada", "canadá"}:
        return "BC Place"

    # 4. Default (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)
    return "MetLife Stadium"


# ── Caché SQLite ──────────────────────────────────────────────────────────────

def _cache_match_data_get(partido_id: str) -> dict | None:
    """Lee datos de estadio desde caché SQLite si no expiraron."""
    with _conn() as c:
        row = c.execute(
            "SELECT estadio_json, fecha_consulta FROM match_data WHERE partido_id=?",
            (partido_id,),
        ).fetchone()
    if not row:
        return None
    ts = datetime.fromisoformat(row["fecha_consulta"])
    if (datetime.now() - ts).total_seconds() > MATCH_DATA_TTL:
        return None
    return json.loads(row["estadio_json"])


def _cache_match_data_set(partido_id: str, data: dict):
    """Guarda datos de estadio en caché SQLite."""
    now = datetime.now().isoformat()
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO match_data (partido_id, estadio_json, fecha_consulta) VALUES (?,?,?)",
            (partido_id, json.dumps(data, ensure_ascii=False), now),
        )


def obtener_datos_partido(equipo_local: str, equipo_visitante: str) -> dict | None:
    """
    Obtiene datos del estadio para un partido del Mundial 2026.

    Usa una heurística equipo→estadio basada en el calendario publicado
    del Mundial 2026 (no depende de APIs externas). Cachea en SQLite 24h.

    Retorna dict con keys: nombre, ciudad, pais, lat, lon, capacidad, altitud_m
    o None si el estadio no está en ESTADIOS_WC2026.
    """
    _init_tables()
    partido_id = f"{_normalizar(equipo_local)}_vs_{_normalizar(equipo_visitante)}"

    # ── 1. Caché ──
    cached = _cache_match_data_get(partido_id)
    if cached:
        return cached

    # ── 2. Determinar estadio por heurística ──
    nombre_estadio = _determinar_estadio(equipo_local, equipo_visitante)

    if nombre_estadio not in ESTADIOS_WC2026:
        return None

    data = ESTADIOS_WC2026[nombre_estadio]
    estadio_encontrado = {"nombre": nombre_estadio, **data}

    # ── 3. Cachear y retornar ──
    _cache_match_data_set(partido_id, estadio_encontrado)
    return estadio_encontrado


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 3 — obtener_clima (OpenWeather + caché SQLite 2h)
# ═══════════════════════════════════════════════════════════════════════════════

def _cache_clima_get(lat: float, lon: float) -> dict | None:
    """Lee clima desde caché SQLite si no expiró."""
    with _conn() as c:
        row = c.execute(
            "SELECT clima_json, fecha_consulta FROM clima_cache WHERE lat=? AND lon=?",
            (round(lat, 4), round(lon, 4)),
        ).fetchone()
    if not row:
        return None
    ts = datetime.fromisoformat(row["fecha_consulta"])
    if (datetime.now() - ts).total_seconds() > CLIMA_TTL:
        return None
    return json.loads(row["clima_json"])


def _cache_clima_set(lat: float, lon: float, data: dict):
    """Guarda clima en caché SQLite."""
    now = datetime.now().isoformat()
    rlat = round(lat, 4)
    rlon = round(lon, 4)
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO clima_cache (lat, lon, clima_json, fecha_consulta) VALUES (?,?,?,?)",
            (rlat, rlon, json.dumps(data, ensure_ascii=False), now),
        )


def obtener_clima(lat: float, lon: float) -> dict | None:
    """
    Obtiene clima actual vía OpenWeather.

    GET https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={KEY}&units=metric&lang=es

    Retorna dict con: temp (°C), sensacion_termica, descripcion, humedad_pct, viento_kmh,
    o None en caso de error o sin API key.
    """
    if not OPENWEATHER_API_KEY:
        return None

    _init_tables()

    # ── Caché ──
    cached = _cache_clima_get(lat, lon)
    if cached:
        return cached

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric",
            "lang": "es",
        }
        resp = requests.get(url, params=params, timeout=8)
        if resp.status_code != 200:
            return None

        raw = resp.json()
        main = raw.get("main", {})
        wind = raw.get("wind", {})
        weather_list = raw.get("weather", [])

        descripcion = weather_list[0].get("description", "Desconocido") if weather_list else "Desconocido"
        # Capitalizar primera letra
        descripcion = descripcion[0].upper() + descripcion[1:] if descripcion else "Desconocido"

        # Convertir viento de m/s a km/h
        viento_ms = wind.get("speed", 0)
        viento_kmh = round(viento_ms * 3.6, 1)

        result = {
            "temp": main.get("temp"),
            "sensacion_termica": main.get("feels_like"),
            "descripcion": descripcion,
            "humedad_pct": main.get("humidity"),
            "viento_kmh": viento_kmh,
        }

        _cache_clima_set(lat, lon, result)
        return result

    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 4 — get_stadium_weather (combinación)
# ═══════════════════════════════════════════════════════════════════════════════

def get_stadium_weather(equipo_local: str, equipo_visitante: str) -> dict | None:
    """
    Combina datos del estadio con clima en vivo.

    Args:
        equipo_local: nombre del equipo local
        equipo_visitante: nombre del equipo visitante

    Returns:
        dict: {
            estadio, ciudad, pais, capacidad, altitud_m,
            temp, sensacion, descripcion, humedad, viento
        }
        o None si no se encuentra el estadio.
    """
    estadio_data = obtener_datos_partido(equipo_local, equipo_visitante)
    if not estadio_data:
        return None

    lat = estadio_data.get("lat")
    lon = estadio_data.get("lon")

    clima_data = obtener_clima(lat, lon) if lat is not None and lon is not None else None

    result = {
        "estadio": estadio_data.get("nombre", ""),
        "ciudad": estadio_data.get("ciudad", ""),
        "pais": estadio_data.get("pais", ""),
        "capacidad": estadio_data.get("capacidad"),
        "altitud_m": estadio_data.get("altitud_m"),
        "temp": clima_data.get("temp") if clima_data else None,
        "sensacion": clima_data.get("sensacion_termica") if clima_data else None,
        "descripcion": clima_data.get("descripcion") if clima_data else None,
        "humedad": clima_data.get("humedad_pct") if clima_data else None,
        "viento": clima_data.get("viento_kmh") if clima_data else None,
    }

    return result
</file>

<file path="engine/nlp_parser.py">
import re

EQUIPOS_FUTBOL = {
    "colo colo": "Colo-Colo", "colocolo": "Colo-Colo",
    "universidad de chile": "Universidad de Chile", "la u": "Universidad de Chile", "udechile": "Universidad de Chile",
    "universidad catolica": "Universidad Católica", "la catolica": "Universidad Católica", "uc": "Universidad Católica",
    "cobresal": "Cobresal", "palestino": "Palestino",
    "real madrid": "Real Madrid", "madrid": "Real Madrid",
    "barcelona": "FC Barcelona", "barça": "FC Barcelona", "fc barcelona": "FC Barcelona",
    "manchester city": "Manchester City", "man city": "Manchester City", "mancity": "Manchester City",
    "manchester united": "Manchester United", "man united": "Manchester United", "manu": "Manchester United",
    "liverpool": "Liverpool", "arsenal": "Arsenal",
    "chelsea": "Chelsea", "tottenham": "Tottenham",
    "bayern munich": "Bayern Munich", "bayern": "Bayern Munich",
    "borussia dortmund": "Borussia Dortmund", "dortmund": "Borussia Dortmund",
    "psg": "Paris Saint-Germain", "paris saint germain": "Paris Saint-Germain",
    "juventus": "Juventus", "inter de milan": "Inter Milan", "inter": "Inter Milan",
    "ac milan": "AC Milan", "milan": "AC Milan",
    "atletico madrid": "Atlético Madrid", "atletico": "Atlético Madrid",
    "sevilla": "Sevilla", "valencia": "Valencia",
    "ajax": "Ajax", "porto": "Porto", "benfica": "Benfica",
    "celtic": "Celtic", "rangers": "Rangers",
    "flamengo": "Flamengo", "palmeiras": "Palmeiras", "river plate": "River Plate", "boca juniors": "Boca Juniors",
}

EQUIPOS_TENIS = {
    "carlos alcaraz": "Alcaraz", "alcaraz": "Alcaraz",
    "jannik sinner": "Sinner", "sinner": "Sinner",
    "novak djokovic": "Djokovic", "djokovic": "Djokovic",
    "rafael nadal": "Nadal", "nadal": "Nadal",
    "daniil medvedev": "Medvedev", "medvedev": "Medvedev",
    "alexander zverev": "Zverev", "zverev": "Zverev",
    "holger rune": "Rune", "rune": "Rune",
}

EQUIPOS_BASKET = {
    "lakers": "Los Angeles Lakers", "la lakers": "Los Angeles Lakers",
    "warriors": "Golden State Warriors", "golden state": "Golden State Warriors",
    "celtics": "Boston Celtics", "boston celtics": "Boston Celtics",
    "bulls": "Chicago Bulls", "chicago bulls": "Chicago Bulls",
    "heat": "Miami Heat", "miami heat": "Miami Heat",
    "bucks": "Milwaukee Bucks", "milwaukee bucks": "Milwaukee Bucks",
    "nuggets": "Denver Nuggets", "denver nuggets": "Denver Nuggets",
    "76ers": "Philadelphia 76ers", "philadelphia": "Philadelphia 76ers",
    "spurs": "San Antonio Spurs", "san antonio": "San Antonio Spurs",
    "mavericks": "Dallas Mavericks", "dallas mavericks": "Dallas Mavericks",
    "suns": "Phoenix Suns", "phoenix suns": "Phoenix Suns",
    "cavaliers": "Cleveland Cavaliers", "cleveland": "Cleveland Cavaliers",
    "knicks": "New York Knicks", "ny knicks": "New York Knicks",
    "clippers": "LA Clippers", "la clippers": "LA Clippers",
}

SPORT_KEYWORDS = {
    "futbol": "soccer", "fútbol": "soccer", "football": "soccer", "soccer": "soccer",
    "chile": "soccer", "liga": "soccer", "premier": "soccer", "la liga": "soccer",
    "tenis": "tennis", "tennis": "tennis",
    "basquet": "basketball", "basquetbol": "basketball", "basketball": "basketball", "nba": "basketball",
}


def extraer_deporte(texto):
    texto_lower = texto.lower()
    for keyword, sport in SPORT_KEYWORDS.items():
        if keyword in texto_lower:
            return sport
    return "soccer"


def extraer_equipos(texto):
    texto_lower = texto.lower()
    equipos_encontrados = []

    todos_equipos = {**EQUIPOS_FUTBOL, **EQUIPOS_TENIS, **EQUIPOS_BASKET}
    sorted_keys = sorted(todos_equipos.keys(), key=len, reverse=True)

    for key in sorted_keys:
        if key in texto_lower:
            equipos_encontrados.append(todos_equipos[key])

    return equipos_encontrados


def analizar_prompt(texto):
    deporte = extraer_deporte(texto)
    equipos = extraer_equipos(texto)

    es_pregunta_general = any(p in texto.lower() for p in [
        "que juega", "cuando juega", "partidos de hoy",
        "informacion", "dame info", "probabilidad",
        "quien gana", "va a ganar", "pronostico",
    ])

    return {
        "texto_original": texto,
        "deporte": deporte,
        "equipos": equipos,
        "es_pregunta_general": es_pregunta_general,
    }
</file>

<file path="engine/odds_analyzer.py">
import requests
import os
import time

API_BASE = "https://api.the-odds-api.com/v4"
CACHE_TTL = 1800  # 30 minutos — conserva créditos

_key_index = 0
_cache: dict = {}  # {liga: {"ts": float, "data": list}}


def get_api_key():
    global _key_index
    keys = [k for k in [
        os.getenv("ODDS_API_KEY_PRIMARY"),
        os.getenv("ODDS_API_KEY_SECONDARY"),
        os.getenv("ODDS_API_KEY_TERTIARY"),
        os.getenv("ODDS_API_KEY_QUATERNARY"),
    ] if k]
    if not keys:
        return None
    key = keys[_key_index % len(keys)]
    _key_index = (_key_index + 1) % len(keys)
    return key


def _cache_get(liga: str):
    entry = _cache.get(liga)
    if entry and (time.time() - entry["ts"]) < CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(liga: str, data: list):
    _cache[liga] = {"ts": time.time(), "data": data}


LIGAS_POR_DEPORTE = {
    "mundial": ["soccer_fifa_world_cup"],
    "soccer": ["soccer_fifa_world_cup"],
    "tennis": ["tennis_atp_paris", "tennis_atp_rome", "tennis_atp_madrid", "tennis_wta"],
    "basketball": ["basketball_nba", "basketball_euroleague"],
}


def calcular_no_vig(cuotas):
    total_inversa = sum(1 / c for c in cuotas if c and c > 0)
    if total_inversa <= 0:
        return [0] * len(cuotas)
    return [(1 / c) / total_inversa * 100 if c and c > 0 else 0 for c in cuotas]


def buscar_partidos(equipos, deporte="soccer"):
    api_key = get_api_key()
    if not api_key:
        return None, "API key de TheOdds no configurada"

    ligas = LIGAS_POR_DEPORTE.get(deporte, LIGAS_POR_DEPORTE["soccer"])
    todos_partidos = []

    for liga in ligas:
        # Devuelve datos en caché si son frescos (ahorra créditos)
        cached = _cache_get(liga)
        if cached is not None:
            partidos_liga = cached
        else:
            url = f"{API_BASE}/sports/{liga}/odds"
            params = {
                "apiKey": api_key,
                "regions": "eu",
                "markets": "h2h,totals",
                "oddsFormat": "decimal",
                "dateFormat": "iso",
            }
            try:
                resp = requests.get(url, params=params, timeout=8)
                if resp.status_code == 401:
                    return None, "API key inválida o expirada"
                if resp.status_code == 422:
                    continue  # Liga sin eventos activos
                if resp.status_code == 200:
                    partidos_liga = resp.json()
                    _cache_set(liga, partidos_liga)
                else:
                    continue
            except requests.Timeout:
                continue
            except requests.ConnectionError:
                return None, "Sin conexión a internet o API bloqueada"
            except Exception:
                continue

        for partido in partidos_liga:
            equipos_partido = [
                partido.get("home_team", "").lower(),
                partido.get("away_team", "").lower(),
            ]
            coincide = any(e.lower() in " ".join(equipos_partido) for e in equipos) if equipos else True
            if coincide or not equipos:
                todos_partidos.append(partido)

    if not todos_partidos:
        return None, "demo"

    return todos_partidos, None


def analizar_partido(partido):
    resultado = {
        "id": partido.get("id"),
        "deporte": partido.get("sport_key", "desconocido"),
        "liga": partido.get("sport_title", "Desconocida"),
        "equipo_local": partido.get("home_team", "Local"),
        "equipo_visitante": partido.get("away_team", "Visitante"),
        "comienza_en": partido.get("commence_time", ""),
        "casas": [],
        "cuotas_promedio": {"local": None, "empate": None, "visitante": None},
        "probabilidades_no_vig": {"local": None, "empate": None, "visitante": None},
        "over_under": [],
        "mejor_cuota": {"local": None, "empate": None, "visitante": None},
        "surebet_margen": None,
    }

    bookmakers = partido.get("bookmakers", [])
    todas_cuotas_local = []
    todas_cuotas_empate = []
    todas_cuotas_visitante = []
    mejor_local = {"valor": 0, "casa": ""}
    mejor_empate = {"valor": 0, "casa": ""}
    mejor_visitante = {"valor": 0, "casa": ""}

    for bm in bookmakers:
        casa = bm.get("title", "Desconocida")
        cuotas_h2h = {}
        cuotas_totals = {}
        for mercado in bm.get("markets", []):
            key = mercado.get("key", "")
            for apuesta in mercado.get("outcomes", []):
                nombre = apuesta.get("name", "")
                precio = apuesta.get("price", 0)
                if key == "h2h":
                    cuotas_h2h[nombre] = precio
                elif key == "totals" and apuesta.get("point"):
                    cuotas_totals.setdefault("totals", []).append({
                        "punto": apuesta.get("point"),
                        "nombre": nombre,
                        "cuota": precio,
                    })

        if cuotas_h2h:
            local_odds = cuotas_h2h.get(partido.get("home_team"))
            empate_odds = cuotas_h2h.get("Draw")
            visitante_odds = cuotas_h2h.get(partido.get("away_team"))
            resultado["casas"].append({
                "nombre": casa,
                "local": local_odds,
                "empate": empate_odds,
                "visitante": visitante_odds,
            })
            if local_odds:
                todas_cuotas_local.append(local_odds)
                if local_odds > mejor_local["valor"]:
                    mejor_local = {"valor": local_odds, "casa": casa}
            if empate_odds:
                todas_cuotas_empate.append(empate_odds)
                if empate_odds > mejor_empate["valor"]:
                    mejor_empate = {"valor": empate_odds, "casa": casa}
            if visitante_odds:
                todas_cuotas_visitante.append(visitante_odds)
                if visitante_odds > mejor_visitante["valor"]:
                    mejor_visitante = {"valor": visitante_odds, "casa": casa}

        if cuotas_totals.get("totals"):
            resultado["over_under"].append({"casa": casa, "mercados": cuotas_totals["totals"]})

    if todas_cuotas_local:
        resultado["cuotas_promedio"]["local"] = round(sum(todas_cuotas_local) / len(todas_cuotas_local), 2)
    if todas_cuotas_empate:
        resultado["cuotas_promedio"]["empate"] = round(sum(todas_cuotas_empate) / len(todas_cuotas_empate), 2)
    if todas_cuotas_visitante:
        resultado["cuotas_promedio"]["visitante"] = round(sum(todas_cuotas_visitante) / len(todas_cuotas_visitante), 2)

    resultado["mejor_cuota"]["local"] = {"valor": mejor_local["valor"] or None, "casa": mejor_local["casa"]}
    resultado["mejor_cuota"]["empate"] = {"valor": mejor_empate["valor"] or None, "casa": mejor_empate["casa"]}
    resultado["mejor_cuota"]["visitante"] = {"valor": mejor_visitante["valor"] or None, "casa": mejor_visitante["casa"]}

    campos_no_vig = []
    probs_cuotas = []
    for campo, cuota_prom in resultado["cuotas_promedio"].items():
        if cuota_prom:
            probs_cuotas.append(cuota_prom)
            campos_no_vig.append(campo)

    if probs_cuotas:
        probs = calcular_no_vig(probs_cuotas)
        for campo, prob in zip(campos_no_vig, probs):
            resultado["probabilidades_no_vig"][campo] = round(prob, 1)

    cuotas_arb = [v["valor"] for v in [
        resultado["mejor_cuota"]["local"],
        resultado["mejor_cuota"]["empate"],
        resultado["mejor_cuota"]["visitante"],
    ] if v.get("valor")]
    if len(cuotas_arb) >= 2:
        resultado["surebet_margen"] = round(sum(1 / c for c in cuotas_arb), 4)

    return resultado
</file>

<file path="engine/professional_analyst.py">
import os


def _signal(ev_pct, prob_fav):
    if ev_pct >= 5 and prob_fav >= 55:
        return "APOSTAR", "🟢"
    if ev_pct >= 2 or prob_fav >= 62:
        return "CONSIDERAR", "🟡"
    return "EVITAR", "🔴"


def _es_soccer(partido: dict) -> bool:
    dep = partido.get("deporte", "")
    return "soccer" in dep or "football" in dep


def generar_analisis_profesional(partido, modelo_goles, value_bets, surebets):
    ai = _try_claude(partido, modelo_goles, value_bets, surebets)
    if ai:
        return ai
    return _analisis_reglas(partido, modelo_goles, value_bets, surebets)


def _try_claude(partido, modelo_goles, value_bets, surebets):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        local = partido["equipo_local"]
        visitante = partido["equipo_visitante"]
        probs = partido["probabilidades_no_vig"]
        mg = modelo_goles
        vb_str = (", ".join(f"{v['resultado'].upper()} EV+{v['ev_porcentaje']}%@{v['cuota']}"
                            for v in value_bets) if value_bets else "Ninguno")
        sb_str = f"Sí — retorno {surebets[0]['retorno_porcentaje']}%" if surebets else "No"
        prompt = (
            f"Eres Hermes, analista experto en apuestas deportivas. Analiza con máximo 200 palabras.\n\n"
            f"Partido: {local} vs {visitante} | Liga: {partido.get('liga','?')}\n"
            f"Probs reales (No-Vig): {local} {probs.get('local')}% | Empate {probs.get('empate')}% | {visitante} {probs.get('visitante')}%\n"
            f"Goles esperados (Poisson): {local} {mg.get('lambda_local')} | {visitante} {mg.get('lambda_visitante')} | Total {mg.get('lambda_total')}\n"
            f"Over 2.5: {mg.get('prob_over_2_5')}% | Under 2.5: {mg.get('prob_under_2_5')}%\n"
            f"Value Bets: {vb_str} | Surebet: {sb_str}\n"
            f"Casas consultadas: {len(partido.get('casas', []))}\n\n"
            f"Responde con 4 párrafos cortos: "
            f"1) Favorito y consenso de mercado, "
            f"2) Expectativa de goles y marcador más probable, "
            f"3) Oportunidades de valor detectadas, "
            f"4) RECOMENDACIÓN FINAL con señal explícita APOSTAR/CONSIDERAR/EVITAR y por qué."
        )
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=450,
            messages=[{"role": "user", "content": prompt}]
        )
        texto = response.content[0].text
        probs_dict = partido.get("probabilidades_no_vig", {})
        prob_fav = max((probs_dict.get("local") or 0), (probs_dict.get("visitante") or 0))
        best_ev = max((v.get("ev_porcentaje", 0) for v in value_bets), default=0)
        signal, signal_icon = _signal(best_ev, prob_fav)
        if "APOSTAR" in texto.upper():
            signal, signal_icon = "APOSTAR", "🟢"
        elif "EVITAR" in texto.upper():
            signal, signal_icon = "EVITAR", "🔴"
        elif "CONSIDERAR" in texto.upper():
            signal, signal_icon = "CONSIDERAR", "🟡"
        return {
            "texto": texto, "fuente": "claude-ai",
            "signal": signal, "signal_icon": signal_icon,
            "mejor_apuesta": max(value_bets, key=lambda x: x.get("ev_porcentaje", 0)) if value_bets else None,
            "tiene_surebet": bool(surebets),
        }
    except Exception:
        return None


def _analisis_reglas(partido, modelo_goles, value_bets, surebets):
    soccer = _es_soccer(partido)
    local = partido["equipo_local"]
    visitante = partido["equipo_visitante"]
    probs = partido["probabilidades_no_vig"]
    mejores = partido["mejor_cuota"]
    num_casas = len(partido.get("casas", []))

    prob_local = probs.get("local") or 0
    prob_empate = probs.get("empate") or 0
    prob_visit = probs.get("visitante") or 0

    if prob_local > prob_visit + 5:
        favorito, prob_fav = local, prob_local
        cuota_fav = ((mejores.get("local") or {}).get("valor") 
                      if isinstance(mejores.get("local"), dict) 
                      else mejores.get("local"))
    elif prob_visit > prob_local + 5:
        favorito, prob_fav = visitante, prob_visit
        cuota_fav = ((mejores.get("visitante") or {}).get("valor")
                      if isinstance(mejores.get("visitante"), dict)
                      else mejores.get("visitante"))
    else:
        favorito, prob_fav, cuota_fav = None, max(prob_local, prob_visit), None

    best_vb = (max(value_bets, key=lambda x: x.get("ev_porcentaje", 0))
               if value_bets else None)
    best_ev = best_vb.get("ev_porcentaje", 0) if best_vb else 0
    signal, signal_icon = _signal(best_ev, prob_fav)

    parts = []

    if favorito:
        fuerza = "dominante" if prob_fav > 60 else "moderado"
        empate_txt = (f" Empate cotiza {prob_empate:.1f}% — el mercado lo descarta parcialmente."
                      if soccer and prob_empate else "")
        parts.append(
            f"**Favorito de mercado: {favorito}** con {prob_fav:.1f}% de probabilidad real (sin margen). "
            f"Consenso {fuerza} en {num_casas} casas de apuestas. "
            f"Cuota óptima disponible: {cuota_fav}.{empate_txt}"
        )
    else:
        if soccer:
            parts.append(
                f"**Partido equilibrado**: {local} {prob_local:.1f}% vs {visitante} {prob_visit:.1f}%. "
                f"El mercado ({num_casas} casas) no favorece claramente a ningún equipo. "
                f"Empate con peso importante ({prob_empate:.1f}%) — típico de rivales emparejados."
            )
        else:
            parts.append(
                f"**Duelo parejo**: {local} {prob_local:.1f}% vs {visitante} {prob_visit:.1f}%. "
                f"Mercado ({num_casas} casas) sin favorito claro — diferencia mínima entre rivales."
            )

    # Modelo de goles solo para fútbol
    if soccer and modelo_goles:
        lam_t = modelo_goles.get("lambda_total", 2.2)
        lam_l = modelo_goles.get("lambda_local", 1.2)
        lam_v = modelo_goles.get("lambda_visitante", 1.0)
        prob_over = modelo_goles.get("prob_over_2_5", 52)
        if lam_t > 2.8:
            tipo = "alto voltaje ofensivo — Over recomendable"
        elif lam_t < 1.8:
            tipo = "duelo cerrado y defensivo — Under favorecido"
        else:
            tipo = "producción de goles equilibrada"
        parts.append(
            f"**Modelo Poisson:** {lam_t:.1f} goles esperados totales ({tipo}). "
            f"{local} proyecta {lam_l:.1f} goles, {visitante} {lam_v:.1f} goles. "
            f"Over 2.5 al {prob_over:.1f}% de probabilidad. "
            f"Mercados de totales {'favorecen Over' if prob_over > 55 else 'favorecen Under' if prob_over < 45 else 'neutros'}."
        )

    if surebets:
        sb = surebets[0]
        parts.append(
            f"**💎 SUREBET DETECTADO:** Retorno garantizado {sb['retorno_porcentaje']}% "
            f"distribuido entre {', '.join(sb['casas_usadas'])}. "
            f"$10.000 invertidos → ${sb['retorno_estimado']:,.0f} garantizados sin riesgo."
        )
    elif best_vb:
        parts.append(
            f"**Value Bet:** {best_vb['resultado'].upper()} @ {best_vb['cuota']} con EV +{best_vb['ev_porcentaje']}%. "
            f"La prob. real ({best_vb['probabilidad_real']}%) supera la implícita en cuota. "
            f"Stake Kelly 25%: ${best_vb.get('stake_kelly', 0):,.0f} sobre bankroll de $100k."
        )
    else:
        parts.append(
            "**Análisis de valor:** Sin value bet evidente en mercados 1X2. "
            "El mercado está eficientemente priceado. "
            "Explorar hándicap asiático o mercados de goles puede revelar oportunidades."
        )

    if signal == "APOSTAR" and best_vb:
        parts.append(
            f"**{signal_icon} RECOMENDACIÓN: APOSTAR** — Valor estadístico real en "
            f"{best_vb['resultado'].upper()} @ {best_vb['cuota']} con EV +{best_vb['ev_porcentaje']}%. "
            f"Stake máximo sugerido: {min(5.0, best_ev / 2):.1f}% del bankroll."
        )
    elif signal == "CONSIDERAR":
        ref = f"{favorito}" if favorito else "mercados alternativos"
        parts.append(
            f"**{signal_icon} RECOMENDACIÓN: CONSIDERAR** — Hay indicios de ventaja pero no son decisivos. "
            f"Si apostas, hazlo en {ref} con stake conservador (1-2% bankroll). "
            f"Monitorea movimiento de cuotas antes del partido."
        )
    else:
        parts.append(
            f"**🔴 RECOMENDACIÓN: EVITAR** — Sin ventaja estadística clara en los mercados disponibles. "
            "Las cuotas reflejan correctamente las probabilidades. Riesgo supera beneficio. "
            "Busca un partido con mejor relación valor/riesgo."
        )

    return {
        "texto": "\n\n".join(parts),
        "fuente": "reglas",
        "signal": signal,
        "signal_icon": signal_icon,
        "mejor_apuesta": best_vb,
        "tiene_surebet": bool(surebets),
    }
</file>

<file path="engine/scheduler.py">
import logging
from datetime import datetime

log = logging.getLogger("hermes.scheduler")
_scheduler = None
_last_run = {"predicciones": None, "resultados": None}


def iniciar_scheduler(app_state):
    global _scheduler
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        log.warning("APScheduler no disponible — scheduler desactivado")
        return None

    if _scheduler and _scheduler.running:
        return _scheduler

    _scheduler = BackgroundScheduler(timezone="America/Santiago")

    _scheduler.add_job(
        lambda: _job_predicciones(app_state),
        CronTrigger(hour=7, minute=0),
        id="predicciones_diarias",
        replace_existing=True,
        misfire_grace_time=3600,
    )
    _scheduler.add_job(
        lambda: _job_resultados(app_state),
        CronTrigger(hour=23, minute=0),
        id="actualizar_resultados",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    _scheduler.start()
    log.info("Scheduler iniciado — predicciones 07:00 | resultados 23:00 (Santiago)")
    return _scheduler


def detener_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)


def ejecutar_predicciones_ahora(app_state):
    return _job_predicciones(app_state)


def ejecutar_resultados_ahora(app_state):
    return _job_resultados(app_state)


def estado_scheduler():
    global _scheduler
    jobs = []
    if _scheduler and _scheduler.running:
        for job in _scheduler.get_jobs():
            next_run = job.next_run_time
            jobs.append({
                "id": job.id,
                "next_run": next_run.isoformat() if next_run else None,
            })
    return {
        "activo": bool(_scheduler and _scheduler.running),
        "jobs": jobs,
        "ultima_prediccion": _last_run["predicciones"],
        "ultimo_resultado": _last_run["resultados"],
    }


def _job_predicciones(app_state):
    global _last_run
    log.info(f"[JOB] Predicciones diarias — {datetime.now().isoformat()}")
    try:
        from engine.odds_analyzer import buscar_partidos, analizar_partido, LIGAS_POR_DEPORTE
        from engine.surebet import detectar_surebets, calcular_valor_esperado
        from engine.goals_model import calcular_modelo_goles
        from engine.professional_analyst import generar_analisis_profesional
        from engine.db_manager import guardar_prediccion

        count = 0
        for deporte in LIGAS_POR_DEPORTE:
            partidos, err = buscar_partidos([], deporte)
            if err or not partidos:
                continue
            for p in partidos[:15]:
                try:
                    analizado = analizar_partido(p)
                    surebets = detectar_surebets(analizado)
                    value_bets = calcular_valor_esperado(analizado)
                    modelo = calcular_modelo_goles(analizado)
                    analisis = generar_analisis_profesional(analizado, modelo, value_bets, surebets)

                    probs = analizado.get("probabilidades_no_vig", {})
                    prediccion = max(["local", "empate", "visitante"],
                                     key=lambda k: probs.get(k) or 0)

                    guardar_prediccion(
                        partido_id=analizado["id"],
                        deporte=deporte,
                        liga=analizado.get("liga"),
                        equipo_local=analizado["equipo_local"],
                        equipo_visitante=analizado["equipo_visitante"],
                        fecha_partido=analizado.get("comienza_en"),
                        cuotas={"probs": probs, "mejor": analizado.get("mejor_cuota")},
                        prob_local=probs.get("local"),
                        prob_empate=probs.get("empate"),
                        prob_visitante=probs.get("visitante"),
                        prediccion=prediccion,
                        confianza=probs.get(prediccion),
                        goles_local=modelo.get("lambda_local"),
                        goles_visitante=modelo.get("lambda_visitante"),
                        analisis=analisis,
                    )
                    count += 1
                except Exception as e:
                    log.debug(f"Error en partido: {e}")

        _last_run["predicciones"] = datetime.now().isoformat()
        msg = f"{count} predicciones guardadas"
        log.info(f"[JOB] {msg}")
        return {"ok": True, "mensaje": msg, "count": count}
    except Exception as e:
        log.error(f"[JOB] Error predicciones: {e}")
        return {"ok": False, "error": str(e)}


def _job_resultados(app_state):
    global _last_run
    log.info(f"[JOB] Actualización de resultados — {datetime.now().isoformat()}")
    try:
        from engine.scores_fetcher import obtener_resultados_recientes
        from engine.db_manager import obtener_predicciones_pendientes, actualizar_resultado_prediccion

        pendientes = obtener_predicciones_pendientes()
        if not pendientes:
            _last_run["resultados"] = datetime.now().isoformat()
            return {"ok": True, "mensaje": "Sin predicciones pendientes", "actualizados": 0}

        resultados = obtener_resultados_recientes(dias=3)
        res_map = {r["id"]: r for r in resultados}

        actualizados = 0
        for pred in pendientes:
            pid = pred.get("partido_id")
            if pid in res_map:
                r = res_map[pid]
                acertada = 1 if r["resultado"] == pred.get("prediccion") else 0
                actualizar_resultado_prediccion(
                    pred_id=pred["id"],
                    resultado_real=r["resultado"],
                    goles_local=r["score_local"],
                    goles_visitante=r["score_visitante"],
                    acertada=acertada,
                )
                actualizados += 1

        _last_run["resultados"] = datetime.now().isoformat()
        msg = f"{actualizados}/{len(pendientes)} resultados actualizados"
        log.info(f"[JOB] {msg}")
        return {"ok": True, "mensaje": msg, "actualizados": actualizados}
    except Exception as e:
        log.error(f"[JOB] Error resultados: {e}")
        return {"ok": False, "error": str(e)}
</file>

<file path="engine/scores_fetcher.py">
import requests
import os
import time

API_BASE = "https://api.the-odds-api.com/v4"
_cache: dict = {}
CACHE_TTL = 3600

LIGAS = [
    "soccer_chile_campeonato", "soccer_spain_la_liga", "soccer_epl",
    "soccer_italy_serie_a", "soccer_uefa_champs_league", "soccer_germany_bundesliga",
    "soccer_france_ligue_one", "soccer_argentina_primera",
    "basketball_nba", "tennis_atp_french_open",
]


def obtener_resultados_recientes(dias=2):
    api_key = os.getenv("ODDS_API_KEY_PRIMARY")
    if not api_key:
        return []

    resultados = []
    for liga in LIGAS:
        key = f"{liga}_{dias}"
        if key in _cache and time.time() - _cache[key]["ts"] < CACHE_TTL:
            resultados.extend(_cache[key]["data"])
            continue
        try:
            resp = requests.get(
                f"{API_BASE}/sports/{liga}/scores",
                params={"apiKey": api_key, "daysFrom": dias, "dateFormat": "iso"},
                timeout=10,
            )
            if resp.status_code == 200:
                parsed = _parsear(resp.json())
                _cache[key] = {"ts": time.time(), "data": parsed}
                resultados.extend(parsed)
        except Exception:
            continue

    return resultados


def _parsear(eventos):
    out = []
    for ev in eventos:
        if not ev.get("completed"):
            continue
        scores = ev.get("scores") or []
        score_map = {}
        for s in scores:
            try:
                score_map[s["name"]] = int(s["score"])
            except (KeyError, ValueError):
                pass

        local = ev.get("home_team", "")
        visitante = ev.get("away_team", "")
        sl = score_map.get(local)
        sv = score_map.get(visitante)
        if sl is None or sv is None:
            continue

        if sl > sv:
            resultado = "local"
        elif sv > sl:
            resultado = "visitante"
        else:
            resultado = "empate"

        out.append({
            "id": ev.get("id"),
            "deporte": ev.get("sport_key"),
            "liga": ev.get("sport_title"),
            "equipo_local": local,
            "equipo_visitante": visitante,
            "score_local": sl,
            "score_visitante": sv,
            "resultado": resultado,
            "fecha": ev.get("commence_time"),
        })
    return out
</file>

<file path="engine/surebet.py">
def detectar_surebets(partido_analizado):
    if not partido_analizado:
        return []

    casas = partido_analizado.get("casas", [])
    if not casas:
        return []

    # Global best odds per outcome across ALL bookmakers (O(n) instead of O(n²))
    mejor = {
        "local": {"valor": 0.0, "casa": ""},
        "empate": {"valor": 0.0, "casa": ""},
        "visitante": {"valor": 0.0, "casa": ""},
    }
    for casa in casas:
        for key in ("local", "empate", "visitante"):
            val = casa.get(key) or 0.0
            if val > mejor[key]["valor"]:
                mejor[key] = {"valor": val, "casa": casa["nombre"]}

    activas = [(k, v) for k, v in mejor.items() if v["valor"] > 0]
    if len(activas) < 2:
        return []

    margen = sum(1.0 / v["valor"] for _, v in activas)
    if margen >= 1.0:
        return []

    retorno = round((1.0 / margen - 1) * 100, 2)
    inversion = 10000
    casas_usadas = list(dict.fromkeys(v["casa"] for _, v in activas))
    stakes = [round(inversion / v["valor"] / margen, 2) for _, v in activas]

    return [{
        "tipo": "Surebet" if margen < 0.99 else "Margen Bajo",
        "margen": round(margen, 4),
        "retorno_porcentaje": retorno,
        "retorno_estimado": round(inversion * retorno / 100, 2),
        "casas_usadas": casas_usadas,
        "cuotas": {k: v["valor"] for k, v in mejor.items() if v["valor"] > 0},
        "stakes_sugeridos": stakes,
        "inversion_total": inversion,
    }]


def calcular_valor_esperado(partido_analizado, bankroll=100000):
    if not partido_analizado:
        return []

    ops = []
    probs = partido_analizado.get("probabilidades_no_vig", {})
    mejores = partido_analizado.get("mejor_cuota", {})

    for resultado in ("local", "empate", "visitante"):
        prob = probs.get(resultado)
        mejor = mejores.get(resultado)
        cuota = mejor.get("valor") if isinstance(mejor, dict) else mejor
        if not prob or not cuota or cuota <= 1:
            continue
        ev = round((cuota * prob / 100 - 1) * 100, 2)
        if ev > 2:
            stake_kelly = round((cuota * prob / 100 - 1) / (cuota - 1) * bankroll * 0.25, 2)
            ops.append({
                "resultado": resultado,
                "cuota": cuota,
                "probabilidad_real": prob,
                "ev_porcentaje": ev,
                "stake_kelly": max(0, stake_kelly),
                "ganancia_esperada": round(stake_kelly * ev / 100, 2),
            })

    return ops
</file>

<file path="engine/team_info.py">
import requests
import time

_weather_cache: dict = {}
_WEATHER_TTL = 3600

WEATHER_DESC = {
    0: "☀️ Despejado", 1: "🌤 Mayorm. despejado", 2: "⛅ Parcialmente nublado",
    3: "☁️ Nublado", 45: "🌫 Niebla", 48: "🌫 Niebla con escarcha",
    51: "🌦 Llovizna leve", 53: "🌧 Llovizna", 55: "🌧 Llovizna intensa",
    61: "🌧 Lluvia leve", 63: "🌧 Lluvia moderada", 65: "⛈ Lluvia intensa",
    71: "🌨 Nevada leve", 73: "❄️ Nevada", 75: "❄️ Nevada intensa",
    80: "🌦 Chubascos", 81: "🌧 Chubascos moderados", 82: "⛈ Chubascos fuertes",
    95: "⛈ Tormenta", 96: "⛈ Tormenta con granizo", 99: "⛈ Tormenta severa",
}

EQUIPOS_INFO: dict = {
    # ── Chile ─────────────────────────────────────────────────────────────────
    "colo-colo": {
        "nombre_oficial": "Club Social y Deportivo Colo-Colo",
        "estadio": "Estadio Monumental David Arellano", "capacidad": 47347,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 540, "lat": -33.4614, "lon": -70.6093,
        "ventaja_local_pct": 62,
        "colores": "Blanco y Negro",
        "hinchada": "El Cacique — mayor fanbase de Chile",
    },
    "universidad de chile": {
        "nombre_oficial": "Club Universidad de Chile",
        "estadio": "Estadio Nacional Julio Martínez Prádanos", "capacidad": 48665,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 520, "lat": -33.4640, "lon": -70.6093,
        "ventaja_local_pct": 58,
        "colores": "Azul y Rojo",
        "hinchada": "La U — segundo más popular de Chile",
    },
    "universidad católica": {
        "nombre_oficial": "Club Deportivo Universidad Católica",
        "estadio": "Estadio San Carlos de Apoquindo", "capacidad": 14000,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 800, "lat": -33.3845, "lon": -70.5545,
        "ventaja_local_pct": 60,
        "colores": "Azul y Blanco",
        "hinchada": "Los Cruzados",
    },
    "cobresal": {
        "nombre_oficial": "Club de Deportes Cobresal",
        "estadio": "Estadio El Cobre", "capacidad": 5000,
        "ciudad": "El Salvador", "pais": "Chile",
        "altitud_m": 2600, "lat": -26.2606, "lon": -69.6461,
        "ventaja_local_pct": 72,
        "colores": "Naranja y Negro",
        "hinchada": "Ventaja altitudinal extrema (2.600 msnm) — rivales siempre afectados",
    },
    "o'higgins": {
        "nombre_oficial": "Club Deportivo O'Higgins",
        "estadio": "Estadio El Teniente", "capacidad": 21000,
        "ciudad": "Rancagua", "pais": "Chile",
        "altitud_m": 520, "lat": -34.1640, "lon": -70.7420,
        "ventaja_local_pct": 58,
        "colores": "Rojo y Blanco",
        "hinchada": "Los Rancagüinos",
    },
    "palestino": {
        "nombre_oficial": "Club Deportivo Palestino",
        "estadio": "Estadio Municipal La Cisterna", "capacidad": 8000,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 530, "lat": -33.5276, "lon": -70.6550,
        "ventaja_local_pct": 57,
        "colores": "Rojo, Blanco y Verde",
        "hinchada": "La Árabe",
    },
    "audax italiano": {
        "nombre_oficial": "Audax Italiano La Florida",
        "estadio": "Estadio Bicentenario La Florida", "capacidad": 12500,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 560, "lat": -33.5148, "lon": -70.5671,
        "ventaja_local_pct": 56,
        "colores": "Verde y Blanco",
        "hinchada": "Los Itálicos",
    },
    "huachipato": {
        "nombre_oficial": "Club Deportivo Huachipato",
        "estadio": "Estadio CAP", "capacidad": 20000,
        "ciudad": "Talcahuano", "pais": "Chile",
        "altitud_m": 10, "lat": -36.6153, "lon": -73.0983,
        "ventaja_local_pct": 58,
        "colores": "Azul y Rojo",
        "hinchada": "Los Siderúrgicos",
    },
    "deportes iquique": {
        "nombre_oficial": "Deportes Iquique",
        "estadio": "Estadio Cavancha", "capacidad": 9000,
        "ciudad": "Iquique", "pais": "Chile",
        "altitud_m": 12, "lat": -20.2182, "lon": -70.1553,
        "ventaja_local_pct": 57,
        "colores": "Azul y Blanco",
        "hinchada": "Los Dragones Celestiales",
    },
    # ── España ────────────────────────────────────────────────────────────────
    "real madrid": {
        "nombre_oficial": "Real Madrid Club de Fútbol",
        "estadio": "Estadio Santiago Bernabéu", "capacidad": 81044,
        "ciudad": "Madrid", "pais": "España",
        "altitud_m": 667, "lat": 40.4531, "lon": -3.6883,
        "ventaja_local_pct": 68,
        "colores": "Blanco",
        "hinchada": "Madridismo — más de 95M seguidores globales",
    },
    "fc barcelona": {
        "nombre_oficial": "Futbol Club Barcelona",
        "estadio": "Estadio Olímpico Lluís Companys", "capacidad": 55926,
        "ciudad": "Barcelona", "pais": "España",
        "altitud_m": 5, "lat": 41.3650, "lon": 2.1532,
        "ventaja_local_pct": 65,
        "colores": "Azulgrana",
        "hinchada": "Culés — más de 90M seguidores globales",
    },
    "atletico de madrid": {
        "nombre_oficial": "Club Atlético de Madrid",
        "estadio": "Estadio Metropolitano Civitas", "capacidad": 68456,
        "ciudad": "Madrid", "pais": "España",
        "altitud_m": 625, "lat": 40.4361, "lon": -3.5995,
        "ventaja_local_pct": 63,
        "colores": "Rojo y Blanco",
        "hinchada": "Los Colchoneros",
    },
    "sevilla": {
        "nombre_oficial": "Sevilla FC",
        "estadio": "Estadio Ramón Sánchez-Pizjuán", "capacidad": 42714,
        "ciudad": "Sevilla", "pais": "España",
        "altitud_m": 9, "lat": 37.3840, "lon": -5.9706,
        "ventaja_local_pct": 62,
        "colores": "Blanco y Rojo",
        "hinchada": "Los Nervionenses",
    },
    "villarreal": {
        "nombre_oficial": "Villarreal CF",
        "estadio": "Estadio de La Cerámica", "capacidad": 23500,
        "ciudad": "Villarreal", "pais": "España",
        "altitud_m": 40, "lat": 39.9447, "lon": -0.1022,
        "ventaja_local_pct": 60,
        "colores": "Amarillo",
        "hinchada": "El Submarino Amarillo",
    },
    # ── Inglaterra ────────────────────────────────────────────────────────────
    "manchester city": {
        "nombre_oficial": "Manchester City FC",
        "estadio": "Etihad Stadium", "capacidad": 53400,
        "ciudad": "Manchester", "pais": "Inglaterra",
        "altitud_m": 38, "lat": 53.4831, "lon": -2.2004,
        "ventaja_local_pct": 70,
        "colores": "Azul Cielo",
        "hinchada": "Citizens",
    },
    "arsenal": {
        "nombre_oficial": "Arsenal FC",
        "estadio": "Emirates Stadium", "capacidad": 60704,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 20, "lat": 51.5549, "lon": -0.1084,
        "ventaja_local_pct": 65,
        "colores": "Rojo y Blanco",
        "hinchada": "Gunners",
    },
    "liverpool": {
        "nombre_oficial": "Liverpool FC",
        "estadio": "Anfield", "capacidad": 61276,
        "ciudad": "Liverpool", "pais": "Inglaterra",
        "altitud_m": 17, "lat": 53.4308, "lon": -2.9608,
        "ventaja_local_pct": 68,
        "colores": "Rojo",
        "hinchada": "Reds — You'll Never Walk Alone",
    },
    "chelsea": {
        "nombre_oficial": "Chelsea FC",
        "estadio": "Stamford Bridge", "capacidad": 40173,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 8, "lat": 51.4816, "lon": -0.1909,
        "ventaja_local_pct": 62,
        "colores": "Azul",
        "hinchada": "Blues",
    },
    "manchester united": {
        "nombre_oficial": "Manchester United FC",
        "estadio": "Old Trafford", "capacidad": 74310,
        "ciudad": "Manchester", "pais": "Inglaterra",
        "altitud_m": 41, "lat": 53.4631, "lon": -2.2913,
        "ventaja_local_pct": 63,
        "colores": "Rojo",
        "hinchada": "Red Devils",
    },
    "tottenham hotspur": {
        "nombre_oficial": "Tottenham Hotspur FC",
        "estadio": "Tottenham Hotspur Stadium", "capacidad": 62850,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 14, "lat": 51.6042, "lon": -0.0664,
        "ventaja_local_pct": 60,
        "colores": "Blanco",
        "hinchada": "Spurs",
    },
    "newcastle united": {
        "nombre_oficial": "Newcastle United FC",
        "estadio": "St. James' Park", "capacidad": 52305,
        "ciudad": "Newcastle", "pais": "Inglaterra",
        "altitud_m": 54, "lat": 54.9756, "lon": -1.6217,
        "ventaja_local_pct": 63,
        "colores": "Blanco y Negro",
        "hinchada": "Toon Army",
    },
    # ── Italia ────────────────────────────────────────────────────────────────
    "juventus": {
        "nombre_oficial": "Juventus FC",
        "estadio": "Allianz Stadium", "capacidad": 41507,
        "ciudad": "Turín", "pais": "Italia",
        "altitud_m": 239, "lat": 45.1096, "lon": 7.6412,
        "ventaja_local_pct": 66,
        "colores": "Blanco y Negro",
        "hinchada": "Bianconeri",
    },
    "inter milan": {
        "nombre_oficial": "FC Internazionale Milano",
        "estadio": "Stadio Giuseppe Meazza (San Siro)", "capacidad": 75923,
        "ciudad": "Milán", "pais": "Italia",
        "altitud_m": 122, "lat": 45.4781, "lon": 9.1240,
        "ventaja_local_pct": 63,
        "colores": "Azul y Negro",
        "hinchada": "Nerazzurri",
    },
    "ac milan": {
        "nombre_oficial": "AC Milan",
        "estadio": "Stadio Giuseppe Meazza (San Siro)", "capacidad": 75923,
        "ciudad": "Milán", "pais": "Italia",
        "altitud_m": 122, "lat": 45.4781, "lon": 9.1240,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Negro",
        "hinchada": "Rossoneri",
    },
    "napoli": {
        "nombre_oficial": "SSC Napoli",
        "estadio": "Stadio Diego Armando Maradona", "capacidad": 54726,
        "ciudad": "Nápoles", "pais": "Italia",
        "altitud_m": 17, "lat": 40.8279, "lon": 14.1931,
        "ventaja_local_pct": 65,
        "colores": "Azul",
        "hinchada": "Azzurri Partenopei",
    },
    "roma": {
        "nombre_oficial": "AS Roma",
        "estadio": "Stadio Olimpico", "capacidad": 70634,
        "ciudad": "Roma", "pais": "Italia",
        "altitud_m": 20, "lat": 41.9341, "lon": 12.4547,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Amarillo",
        "hinchada": "Giallorossi",
    },
    # ── Alemania ──────────────────────────────────────────────────────────────
    "bayern munich": {
        "nombre_oficial": "FC Bayern München",
        "estadio": "Allianz Arena", "capacidad": 75024,
        "ciudad": "Múnich", "pais": "Alemania",
        "altitud_m": 521, "lat": 48.2188, "lon": 11.6248,
        "ventaja_local_pct": 73,
        "colores": "Rojo y Blanco",
        "hinchada": "Die Roten",
    },
    "borussia dortmund": {
        "nombre_oficial": "Borussia Dortmund",
        "estadio": "Signal Iduna Park", "capacidad": 81365,
        "ciudad": "Dortmund", "pais": "Alemania",
        "altitud_m": 86, "lat": 51.4926, "lon": 7.4518,
        "ventaja_local_pct": 67,
        "colores": "Amarillo y Negro",
        "hinchada": "Die Schwarzgelben — Yellow Wall",
    },
    "bayer leverkusen": {
        "nombre_oficial": "Bayer 04 Leverkusen",
        "estadio": "BayArena", "capacidad": 30210,
        "ciudad": "Leverkusen", "pais": "Alemania",
        "altitud_m": 51, "lat": 51.0386, "lon": 6.9858,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Negro",
        "hinchada": "Die Werkself",
    },
    # ── Francia ───────────────────────────────────────────────────────────────
    "paris saint-germain": {
        "nombre_oficial": "Paris Saint-Germain FC",
        "estadio": "Parc des Princes", "capacidad": 47929,
        "ciudad": "París", "pais": "Francia",
        "altitud_m": 35, "lat": 48.8414, "lon": 2.2530,
        "ventaja_local_pct": 70,
        "colores": "Azul, Rojo y Blanco",
        "hinchada": "Les Parisiens",
    },
    "olympique marseille": {
        "nombre_oficial": "Olympique de Marseille",
        "estadio": "Stade Vélodrome", "capacidad": 67394,
        "ciudad": "Marsella", "pais": "Francia",
        "altitud_m": 0, "lat": 43.2699, "lon": 5.3956,
        "ventaja_local_pct": 65,
        "colores": "Blanco y Azul",
        "hinchada": "Les Phocéens",
    },
    # ── Portugal ──────────────────────────────────────────────────────────────
    "benfica": {
        "nombre_oficial": "Sport Lisboa e Benfica",
        "estadio": "Estádio da Luz", "capacidad": 64642,
        "ciudad": "Lisboa", "pais": "Portugal",
        "altitud_m": 86, "lat": 38.7526, "lon": -9.1846,
        "ventaja_local_pct": 66,
        "colores": "Rojo y Blanco",
        "hinchada": "As Águias",
    },
    "porto": {
        "nombre_oficial": "FC Porto",
        "estadio": "Estádio do Dragão", "capacidad": 50033,
        "ciudad": "Porto", "pais": "Portugal",
        "altitud_m": 70, "lat": 41.1617, "lon": -8.5836,
        "ventaja_local_pct": 65,
        "colores": "Azul y Blanco",
        "hinchada": "Os Dragões",
    },
    # ── Argentina ─────────────────────────────────────────────────────────────
    "boca juniors": {
        "nombre_oficial": "Club Atlético Boca Juniors",
        "estadio": "Estadio Alberto J. Armando (La Bombonera)", "capacidad": 54000,
        "ciudad": "Buenos Aires", "pais": "Argentina",
        "altitud_m": 25, "lat": -34.6346, "lon": -58.3648,
        "ventaja_local_pct": 72,
        "colores": "Azul y Amarillo",
        "hinchada": "La 12 — La Bombonera no tiembla, late",
    },
    "river plate": {
        "nombre_oficial": "Club Atlético River Plate",
        "estadio": "Estadio Monumental Antonio Vespucio Liberti", "capacidad": 84567,
        "ciudad": "Buenos Aires", "pais": "Argentina",
        "altitud_m": 25, "lat": -34.5452, "lon": -58.4492,
        "ventaja_local_pct": 68,
        "colores": "Blanco y Rojo",
        "hinchada": "Los Millonarios",
    },
    # ── NBA ───────────────────────────────────────────────────────────────────
    "los angeles lakers": {
        "nombre_oficial": "Los Angeles Lakers",
        "estadio": "Crypto.com Arena", "capacidad": 19379,
        "ciudad": "Los Ángeles", "pais": "EE.UU.",
        "altitud_m": 71, "lat": 34.0430, "lon": -118.2673,
        "ventaja_local_pct": 60,
        "colores": "Púrpura y Dorado",
        "hinchada": "Laker Nation",
    },
    "boston celtics": {
        "nombre_oficial": "Boston Celtics",
        "estadio": "TD Garden", "capacidad": 19156,
        "ciudad": "Boston", "pais": "EE.UU.",
        "altitud_m": 9, "lat": 42.3662, "lon": -71.0621,
        "ventaja_local_pct": 62,
        "colores": "Verde y Blanco",
        "hinchada": "Celtic Pride",
    },
    "golden state warriors": {
        "nombre_oficial": "Golden State Warriors",
        "estadio": "Chase Center", "capacidad": 18064,
        "ciudad": "San Francisco", "pais": "EE.UU.",
        "altitud_m": 4, "lat": 37.7680, "lon": -122.3877,
        "ventaja_local_pct": 63,
        "colores": "Azul y Dorado",
        "hinchada": "Dub Nation",
    },
    "miami heat": {
        "nombre_oficial": "Miami Heat",
        "estadio": "Kaseya Center", "capacidad": 19600,
        "ciudad": "Miami", "pais": "EE.UU.",
        "altitud_m": 3, "lat": 25.7814, "lon": -80.1870,
        "ventaja_local_pct": 60,
        "colores": "Rojo, Negro y Blanco",
        "hinchada": "Heat Nation",
    },
}

ALIASES: dict = {
    # Barcelona
    "barça": "fc barcelona", "barca": "fc barcelona", "barcelona": "fc barcelona",
    # Madrid
    "madrid": "real madrid",
    "atletico": "atletico de madrid", "atleti": "atletico de madrid",
    # England
    "man city": "manchester city", "city": "manchester city",
    "man united": "manchester united", "united": "manchester united", "man utd": "manchester united",
    "spurs": "tottenham hotspur", "tottenham": "tottenham hotspur",
    "newcastle": "newcastle united",
    # Italy
    "milan": "ac milan", "inter": "inter milan",
    # Germany
    "bayern": "bayern munich", "dortmund": "borussia dortmund", "bvb": "borussia dortmund",
    "leverkusen": "bayer leverkusen",
    # France
    "psg": "paris saint-germain", "marseille": "olympique marseille",
    # Chile
    "u de chile": "universidad de chile", "la u": "universidad de chile",
    "u católica": "universidad católica", "la católica": "universidad católica", "católica": "universidad católica",
    "la u": "universidad de chile",
    # Argentina
    "boca": "boca juniors", "river": "river plate",
    # NBA
    "lakers": "los angeles lakers", "celtics": "boston celtics",
    "warriors": "golden state warriors", "heat": "miami heat",
}


def obtener_info_equipo(nombre: str) -> dict | None:
    if not nombre:
        return None
    key = nombre.lower().strip()
    if key in EQUIPOS_INFO:
        return EQUIPOS_INFO[key]
    if key in ALIASES:
        return EQUIPOS_INFO.get(ALIASES[key])
    # Partial match
    for k in EQUIPOS_INFO:
        if k in key or key in k:
            return EQUIPOS_INFO[k]
    return None


def obtener_clima(lat: float, lon: float) -> dict | None:
    cache_key = f"{round(lat,2)},{round(lon,2)}"
    cached = _weather_cache.get(cache_key)
    if cached and (time.time() - cached["ts"]) < _WEATHER_TTL:
        return cached["data"]

    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m"
            "&wind_speed_unit=kmh&timezone=auto"
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code != 200:
            return None
        raw = resp.json().get("current", {})
        code = raw.get("weather_code", 0)
        result = {
            "descripcion": WEATHER_DESC.get(code, "Desconocido"),
            "temperatura_c": raw.get("temperature_2m"),
            "viento_kmh": raw.get("wind_speed_10m"),
            "humedad_pct": raw.get("relative_humidity_2m"),
        }
        _weather_cache[cache_key] = {"ts": time.time(), "data": result}
        return result
    except Exception:
        return None
</file>

<file path="templates/dashboard.html">
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<title>Mundial 2026 — HUD Táctico</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   MUNDIAL 2026 — HUD TÁCTICO · DARK MILITARY PRO
   Grid 3-columnas · Paneles hexagonales · Neón
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-panel:   #0d0d1a;
  --bg-surface: #111122;
  --border:     #1c1c2e;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.06);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.06);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, -apple-system, sans-serif;
  --font-mono:  'JetBrains Mono', 'Cascadia Code', monospace;
  --clip:       polygon(8px 0, calc(100% - 8px) 0, 100% 8px, 100% calc(100% - 8px), calc(100% - 8px) 100%, 8px 100%, 0 calc(100% - 8px), 0 8px);
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:13px;line-height:1.45;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}

/* ── DOT GRID BACKGROUND ── */
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background-image: radial-gradient(rgba(0,212,255,.04) 0.8px, transparent 0.8px);
  background-size: 24px 24px;
}

/* ── SCANLINE OVERLAY ── */
body::after{
  content:'';position:fixed;inset:0;z-index:9999;pointer-events:none;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0,0,0,.03) 2px,
    rgba(0,0,0,.03) 4px
  );
  opacity:.4;
}

/* ═══════════ HEADER ═══════════ */
#header{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.94);
  backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.header-inner{
  max-width:1600px;margin:0 auto;
  display:flex;align-items:center;justify-content:space-between;
  height:48px;gap:12px;padding:0 8px;
}
.header-title{
  font-size:11px;font-weight:800;letter-spacing:2px;
  color:var(--cyan);text-transform:uppercase;
  font-family:var(--font-mono);
  text-shadow:0 0 12px rgba(0,212,255,.3);
}
.header-links{display:flex;gap:8px;align-items:center}
.header-links a{
  color:var(--text-3);text-decoration:none;font-size:10px;
  font-weight:600;padding:4px 10px;border-radius:4px;
  transition:all .15s;letter-spacing:.4px;
  border:1px solid transparent;
}
.header-links a:hover{color:var(--cyan);border-color:var(--border)}
.header-links a.active{color:var(--cyan);border-color:rgba(0,212,255,.25);background:var(--cyan-dim)}
.live-dot{
  display:inline-block;width:7px;height:7px;border-radius:50%;
  background:var(--green);margin-right:6px;
  box-shadow:0 0 8px rgba(0,255,136,.6);
  animation:liveDotPulse 1.5s ease-in-out infinite;
}
@keyframes liveDotPulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.7)}}

/* ═══════════ MAIN GRID ═══════════ */
#main{
  padding:60px 12px 32px;
  max-width:1600px;margin:0 auto;
  position:relative;z-index:1;
}
.dashboard-grid{
  display:grid;
  grid-template-columns:280px 1fr 300px;
  grid-template-rows:auto auto;
  gap:10px;
  grid-template-areas:
    "stadiums bracket surebets"
    "teams    performance topodds";
}
@media (max-width: 1199px){
  .dashboard-grid{
    grid-template-columns:1fr 1fr;
    grid-template-areas:
      "bracket bracket"
      "stadiums surebets"
      "teams topodds"
      "performance performance";
  }
}
@media (max-width: 767px){
  #main{padding:56px 6px 24px}
  .dashboard-grid{grid-template-columns:1fr;gap:8px}
  .dashboard-grid > *{grid-area:unset!important}
  .header-title{font-size:9px;letter-spacing:1px}
}

/* ═══════════ PANELS ═══════════ */
.panel{
  background:var(--bg-panel);
  border:1px solid var(--border);
  clip-path:var(--clip);
  padding:14px 12px;
  position:relative;
  overflow:hidden;
  transition:border-color .25s,box-shadow .25s;
}
.panel::before{
  content:'';position:absolute;inset:0;
  border:1px solid transparent;
  clip-path:var(--clip);
  transition:border-color .3s;
  pointer-events:none;z-index:0;
}
.panel:hover{border-color:var(--cyan-mid);box-shadow:0 0 20px rgba(0,212,255,.06)}
.panel:hover::before{border-color:rgba(0,212,255,.18)}
.panel-title{
  font-size:8px;text-transform:uppercase;letter-spacing:1.5px;
  color:var(--cyan);font-weight:700;margin-bottom:10px;
  padding-bottom:6px;border-bottom:1px solid rgba(0,212,255,.1);
  display:flex;align-items:center;gap:6px;position:relative;z-index:1;
}
.panel-title .title-icon{font-size:12px}
.panel-body{position:relative;z-index:1}

/* ── Grid area assignments ── */
.panel-stadiums{grid-area:stadiums}
.panel-bracket{grid-area:bracket}
.panel-surebets{grid-area:surebets}
.panel-valuebets{grid-area:surebets;margin-top:0} /* stacked under surebets */
.panel-teams{grid-area:teams}
.panel-performance{grid-area:performance}
.panel-topodds{grid-area:topodds}

/* ═══════════ SVG CIRCUIT LINES ═══════════ */
.circuit-svg{
  position:absolute;inset:0;pointer-events:none;z-index:0;
  overflow:visible;
}
.circuit-line{
  fill:none;stroke:rgba(0,212,255,.12);
  stroke-width:1;stroke-dasharray:8 4;
  animation:circuitFlow 3s linear infinite;
}
.circuit-dot{
  fill:var(--cyan);
  filter:drop-shadow(0 0 4px rgba(0,212,255,.8));
  animation:circuitDotTravel 3s linear infinite;
}
@keyframes circuitFlow{to{stroke-dashoffset:-24}}
@keyframes circuitDotTravel{
  0%{offset-distance:0%}
  100%{offset-distance:100%}
}
.node-pulse{
  fill:var(--cyan);
  animation:nodePulse 2s ease-in-out infinite;
}
@keyframes nodePulse{0%,100%{r:3;opacity:.6}50%{r:5;opacity:1}}

/* ═══════════ BRACKET GRUPOS ═══════════ */
.bracket-grid{
  display:grid;
  grid-template-columns:repeat(4,1fr);
  gap:6px;
}
@media (max-width: 767px){.bracket-grid{grid-template-columns:repeat(2,1fr)}}
.group-card{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:6px;padding:6px 7px;cursor:pointer;
  transition:border-color .2s,box-shadow .2s,transform .15s;
  text-decoration:none;color:inherit;display:block;
  opacity:0;transform:translateY(8px);
  animation:bootIn .4s ease-out forwards;
}
.group-card:hover{border-color:var(--cyan);box-shadow:0 0 14px rgba(0,212,255,.1);transform:translateY(-1px)}
.group-card:nth-child(1){animation-delay:0s}
.group-card:nth-child(2){animation-delay:.03s}
.group-card:nth-child(3){animation-delay:.06s}
.group-card:nth-child(4){animation-delay:.09s}
.group-card:nth-child(5){animation-delay:.12s}
.group-card:nth-child(6){animation-delay:.15s}
.group-card:nth-child(7){animation-delay:.18s}
.group-card:nth-child(8){animation-delay:.21s}
.group-card:nth-child(9){animation-delay:.24s}
.group-card:nth-child(10){animation-delay:.27s}
.group-card:nth-child(11){animation-delay:.30s}
.group-card:nth-child(12){animation-delay:.33s}
.group-card:nth-child(13){animation-delay:.36s}
.group-card:nth-child(14){animation-delay:.39s}
.group-card:nth-child(15){animation-delay:.42s}
.group-card:nth-child(16){animation-delay:.45s}

@keyframes bootIn{
  from{opacity:0;transform:translateY(8px)}
  to{opacity:1;transform:translateY(0)}
}

.group-label{
  font-size:8px;font-weight:800;letter-spacing:1px;
  color:var(--cyan);margin-bottom:4px;font-family:var(--font-mono);
  border-bottom:1px solid rgba(0,212,255,.1);padding-bottom:3px;
}
.group-team{
  display:flex;align-items:center;gap:4px;
  font-size:10px;font-weight:600;color:var(--text-2);
  padding:1.5px 0;
}
.group-team .gt-flag{font-size:12px;flex-shrink:0;display:inline-block;transform-origin:left center;animation:miniFlagWave 2s ease-in-out infinite}
.group-team:nth-child(2) .gt-flag{animation-delay:0s}
.group-team:nth-child(3) .gt-flag{animation-delay:.15s}
.group-team:nth-child(4) .gt-flag{animation-delay:.3s}
@keyframes miniFlagWave{
  0%,100%{transform:rotate(0deg) skewX(0deg)}
  25%{transform:rotate(1.5deg) skewX(-1.5deg)}
  75%{transform:rotate(-1.5deg) skewX(1.5deg)}
}
.group-team .gt-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.group-team.eliminated{color:var(--text-4);text-decoration:line-through;opacity:.5}
.group-team.qualified{color:var(--green)}

/* ═══════════ STADIUM CARDS ═══════════ */
.stadium-list{display:flex;flex-direction:column;gap:5px;max-height:440px;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--border) transparent}
.stadium-mini{
  display:flex;align-items:center;gap:8px;
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:5px;padding:7px 8px;
  transition:border-color .15s;
}
.stadium-mini:hover{border-color:var(--cyan-mid)}
.stadium-mini .sm-flag{font-size:16px;flex-shrink:0}
.stadium-mini .sm-info{flex:1;min-width:0}
.stadium-mini .sm-name{font-size:10.5px;font-weight:700;color:var(--text-1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stadium-mini .sm-city{font-size:8.5px;color:var(--text-3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stadium-mini .sm-temp{font-size:14px;font-weight:700;color:var(--white);font-family:var(--font-mono);flex-shrink:0;text-align:right;min-width:40px}
.stadium-mini .sm-alt-warn{
  display:inline-block;padding:1px 5px;border-radius:6px;
  font-size:7px;font-weight:700;background:var(--red-dim);
  color:var(--red);margin-top:2px;
}

/* ═══════════ SUREBETS PANEL ═══════════ */
.surebet-list{display:flex;flex-direction:column;gap:4px}
.surebet-item{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.15);
  border-radius:5px;padding:8px 9px;
  text-decoration:none;color:inherit;display:block;
  transition:border-color .15s,box-shadow .15s;
}
.surebet-item:hover{border-color:rgba(0,255,136,.3);box-shadow:0 0 12px rgba(0,255,136,.06)}
.surebet-item .sb-teams{font-size:11px;font-weight:700;color:var(--text-1);margin-bottom:3px}
.surebet-item .sb-meta{display:flex;justify-content:space-between;align-items:center}
.surebet-item .sb-ret{font-size:15px;font-weight:800;color:var(--green);font-family:var(--font-mono)}
.surebet-item .sb-casas{font-size:8px;color:var(--text-3);text-align:right;max-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* ═══════════ VALUE BETS PANEL ═══════════ */
.value-list{display:flex;flex-direction:column;gap:4px}
.value-item{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.12);
  border-radius:5px;padding:7px 9px;
  text-decoration:none;color:inherit;display:block;
  transition:border-color .15s;
}
.value-item:hover{border-color:rgba(0,212,255,.25)}
.value-item .vb-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:2px}
.value-item .vb-team{font-size:10.5px;font-weight:700;color:var(--text-1)}
.value-item .vb-ev{font-size:13px;font-weight:800;color:var(--cyan);font-family:var(--font-mono)}
.value-item .vb-sub{font-size:8px;color:var(--text-3)}
.value-item .vb-sub span{color:var(--text-2)}

/* ═══════════ TEAMS GRID ═══════════ */
.teams-grid{
  display:grid;grid-template-columns:repeat(6,1fr);gap:4px;
  max-height:340px;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--border) transparent
}
@media (max-width: 767px){.teams-grid{grid-template-columns:repeat(3,1fr)}}
.team-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:4px;padding:5px 4px;text-align:center;cursor:pointer;
  transition:border-color .15s,transform .1s;
  text-decoration:none;color:inherit;display:flex;flex-direction:column;align-items:center;gap:2px;
}
.team-chip:hover{border-color:var(--cyan);transform:scale(1.04)}
.team-chip .tc-flag{font-size:18px;line-height:1}
.team-chip .tc-name{font-size:7.5px;font-weight:600;color:var(--text-2);line-height:1.1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%}

/* ═══════════ PERFORMANCE BARS ═══════════ */
.perf-list{display:flex;flex-direction:column;gap:4px}
.perf-row{display:flex;align-items:center;gap:6px}
.perf-rank{width:18px;text-align:right;font-size:9px;font-weight:700;color:var(--text-3);font-family:var(--font-mono);flex-shrink:0}
.perf-flag{font-size:12px;flex-shrink:0}
.perf-name{width:90px;font-size:9.5px;font-weight:600;color:var(--text-2);flex-shrink:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.perf-track{flex:1;height:16px;background:#1a1a28;border-radius:4px;overflow:hidden;border:1px solid var(--border)}
.perf-bar{
  height:100%;border-radius:3px;display:flex;align-items:center;
  padding-left:6px;font-size:8.5px;font-weight:700;color:#fff;
  font-family:var(--font-mono);transition:width .6s ease;
  min-width:fit-content;
}
.perf-pct{width:40px;text-align:right;font-size:10px;font-weight:700;color:var(--text-1);font-family:var(--font-mono);flex-shrink:0}

/* ═══════════ TOP ODDS ═══════════ */
.odds-mini-list{display:flex;flex-direction:column;gap:4px}
.odds-mini{
  display:flex;align-items:center;gap:6px;
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:4px;padding:6px 8px;
  text-decoration:none;color:inherit;
  transition:border-color .15s;
}
.odds-mini:hover{border-color:var(--cyan-mid)}
.odds-mini .om-teams{flex:1;min-width:0;font-size:9.5px;font-weight:600;color:var(--text-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.odds-mini .om-odds{font-size:12px;font-weight:700;color:var(--green);font-family:var(--font-mono);flex-shrink:0}

/* ═══════════ LOADING / EMPTY ═══════════ */
.loading-state{text-align:center;padding:20px;color:var(--text-4);font-size:10px}
.spinner-small{
  display:inline-block;width:16px;height:16px;
  border:1.5px solid var(--border);border-top-color:var(--cyan);
  border-radius:50%;animation:spin .6s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}
.empty-state{text-align:center;padding:14px;color:var(--text-4);font-size:9.5px}

/* ═══════════ MOBILE TABS ═══════════ */
@media (max-width: 767px){
  .mobile-tabs{display:flex;gap:4px;overflow-x:auto;padding:4px 0 8px;scrollbar-width:none}
  .mobile-tabs::-webkit-scrollbar{display:none}
  .tab-btn{
    flex-shrink:0;padding:6px 12px;border-radius:14px;
    border:1px solid var(--border);background:var(--bg-surface);
    color:var(--text-3);font-size:9.5px;font-weight:700;
    font-family:var(--font);cursor:pointer;transition:all .15s;
    text-transform:uppercase;letter-spacing:.5px;
  }
  .tab-btn.active{background:var(--cyan-dim);border-color:var(--cyan);color:var(--cyan)}
  .dashboard-grid > .panel{display:none}
  .dashboard-grid > .panel.active{display:block}
  .panel-bracket{display:block!important} /* bracket always visible */
}
@media (min-width: 768px){.mobile-tabs{display:none}}

/* ═══════════ FOOTER ═══════════ */
.footer{
  padding:16px 12px 24px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1600px;margin:0 auto;position:relative;z-index:1;
  font-size:9px;color:var(--text-3);
}
.footer a{color:var(--cyan);text-decoration:none}

/* ═══════════ STACKED PANELS (DERECHA) ═══════════ */
.panel-surebets-stack{display:flex;flex-direction:column;gap:10px;grid-area:surebets}
.panel-surebets-stack > .panel{margin:0}
</style>
</head>
<body>

<!-- ═══════ HEADER ═══════ -->
<header id="header">
  <div class="header-inner">
    <div class="header-title">⚽ MUNDIAL 2026 — SISTEMA DE ANÁLISIS TÁCTICO</div>
    <div class="header-links">
      <a href="/">← Partidos</a>
      <a href="/dashboard" class="active">Dashboard</a>
    </div>
  </div>
</header>

<!-- ═══════ MOBILE TABS ═══════ -->
<nav class="mobile-tabs" id="mobileTabs">
  <button class="tab-btn active" data-panel="panel-bracket">Bracket</button>
  <button class="tab-btn" data-panel="panel-surebets-stack">Surebets</button>
  <button class="tab-btn" data-panel="panel-stadiums">Estadios</button>
  <button class="tab-btn" data-panel="panel-teams">Equipos</button>
  <button class="tab-btn" data-panel="panel-performance">Rendimiento</button>
</nav>

<!-- ═══════ MAIN GRID ═══════ -->
<main id="main">
  <div class="dashboard-grid" id="dashboardGrid">

    <!-- ── ESTADIOS (izq arriba) ── -->
    <div class="panel panel-stadiums" id="panelStadiums">
      <div class="panel-title"><span class="title-icon">🏟️</span> Estadios · Clima · Altura</div>
      <div class="panel-body stadium-list" id="stadiumList">
        <div class="loading-state"><div class="spinner-small"></div> Cargando estadios…</div>
      </div>
    </div>

    <!-- ── BRACKET GRUPOS (centro) ── -->
    <div class="panel panel-bracket" id="panelBracket">
      <div class="panel-title"><span class="title-icon">🏆</span> Grupos Mundial · Fase Inicial</div>
      <div class="panel-body bracket-grid" id="bracketGrid">
        <div class="loading-state"><div class="spinner-small"></div> Cargando grupos…</div>
      </div>
    </div>

    <!-- ── SUREBETS + VALUE BETS (derecha) ── -->
    <div class="panel-surebets-stack" id="panelSurebetsStack">
      <div class="panel" id="panelSurebets">
        <div class="panel-title"><span class="title-icon">💎</span> Surebets Activos</div>
        <div class="panel-body surebet-list" id="surebetList">
          <div class="loading-state"><div class="spinner-small"></div> Buscando surebets…</div>
        </div>
      </div>
      <div class="panel" id="panelValueBets">
        <div class="panel-title"><span class="title-icon">📈</span> Value Bets EV+</div>
        <div class="panel-body value-list" id="valueList">
          <div class="loading-state"><div class="spinner-small"></div> Calculando EV…</div>
        </div>
      </div>
    </div>

    <!-- ── EQUIPOS (izq abajo) ── -->
    <div class="panel panel-teams" id="panelTeams">
      <div class="panel-title"><span class="title-icon">👥</span> Equipos · 48 Selecciones</div>
      <div class="panel-body teams-grid" id="teamsGrid">
        <div class="loading-state"><div class="spinner-small"></div> Cargando equipos…</div>
      </div>
    </div>

    <!-- ── RENDIMIENTO (abajo centro) ── -->
    <div class="panel panel-performance" id="panelPerformance">
      <div class="panel-title"><span class="title-icon">📊</span> Rendimiento · Top Favoritos</div>
      <div class="panel-body perf-list" id="perfList">
        <div class="loading-state"><div class="spinner-small"></div> Calculando rendimiento…</div>
      </div>
    </div>

    <!-- ── TOP CUOTAS (abajo derecha) ── -->
    <div class="panel panel-topodds" id="panelTopOdds">
      <div class="panel-title"><span class="title-icon">🏷️</span> Top Cuotas Ahora</div>
      <div class="panel-body odds-mini-list" id="oddsList">
        <div class="loading-state"><div class="spinner-small"></div> Cargando cuotas…</div>
      </div>
    </div>

  </div>
</main>

<footer class="footer">
  🔞 +18 · Juego responsable · Sitio informativo — no ejecuta apuestas ·
  <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
</footer>

<!-- ═══════ SVG CIRCUIT LINES ═══════ -->
<svg style="position:fixed;inset:0;pointer-events:none;z-index:0;width:100%;height:100%" id="circuitSvg">
  <defs>
    <filter id="glowLine">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
</svg>

<script>
/* ════════════════════════════════════════════════════
   DASHBOARD TÁCTICO — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG EMOJI ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

const COUNTRY_TO_FLAG_QUICK = {
  "Mexico":"🇲🇽","Netherlands":"🇳🇱","Senegal":"🇸🇳",
  "Canada":"🇨🇦","Denmark":"🇩🇰","Iran":"🇮🇷",
  "USA":"🇺🇸","Germany":"🇩🇪","Japan":"🇯🇵",
  "Argentina":"🇦🇷","Portugal":"🇵🇹","Morocco":"🇲🇦",
  "Brazil":"🇧🇷","Croatia":"🇭🇷","South Korea":"🇰🇷",
  "England":"🏴","Uruguay":"🇺🇾","Nigeria":"🇳🇬",
  "France":"🇫🇷","Colombia":"🇨🇴","Saudi Arabia":"🇸🇦",
  "Spain":"🇪🇸","Ecuador":"🇪🇨","Australia":"🇦🇺",
  "Italy":"🇮🇹","Chile":"🇨🇱","Egypt":"🇪🇬",
  "Belgium":"🇧🇪","Switzerland":"🇨🇭","Tunisia":"🇹🇳",
  "Austria":"🇦🇹","Serbia":"🇷🇸","Cameroon":"🇨🇲",
  "Scotland":"🏴","Poland":"🇵🇱","Algeria":"🇩🇿",
  "Sweden":"🇸🇪","Peru":"🇵🇪","Ivory Coast":"🇨🇮",
  "Turkey":"🇹🇷","Ukraine":"🇺🇦","Costa Rica":"🇨🇷",
  "Hungary":"🇭🇺","Paraguay":"🇵🇾","New Zealand":"🇳🇿",
  "Norway":"🇳🇴","Greece":"🇬🇷","DR Congo":"🇨🇩",
};

function flagFor(name) {
  if (!name) return '🏳️';
  if (COUNTRY_TO_FLAG_QUICK[name]) return COUNTRY_TO_FLAG_QUICK[name];
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

/* ── HELPERS ── */
function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}
function slugify(team) {
  if (!team) return '';
  return team.toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}
function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}
function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

/* ═══════════ DATA FETCHING ═══════════ */
async function fetchDashboard() {
  const resp = await fetch('/api/dashboard');
  return resp.json();
}
async function fetchMatchesDay() {
  const resp = await fetch('/api/mundial/hoy');
  return resp.json();
}

/* ═══════════ RENDER: BRACKET ═══════════ */
function renderBracket(bracket) {
  const grid = $('#bracketGrid');
  let h = '';
  bracket.forEach(g => {
    h += '<div class="group-card" data-grupo="' + g.grupo + '">';
    h += '<div class="group-label">GRUPO ' + g.grupo + '</div>';
    g.equipos.forEach(eq => {
      const slug = slugify(eq);
      h += '<div class="group-team" onclick="event.stopPropagation();window.location=\'/partido/' + slug + '-vs-\'">';
      h += '<span class="gt-flag">' + flagFor(eq) + '</span>';
      h += '<span class="gt-name">' + esc(eq) + '</span>';
      h += '</div>';
    });
    h += '</div>';
  });
  grid.innerHTML = h;
}

/* ═══════════ RENDER: STADIUMS ═══════════ */
function renderStadiums(stadiums) {
  const list = $('#stadiumList');
  let h = '';
  stadiums.forEach(s => {
    const alt = s.altitud_m;
    const temp = s.clima && s.clima.temp != null ? Math.round(s.clima.temp) + '°C' : '—';
    const warn = alt > 1000 ? '<span class="sm-alt-warn">⚠ ' + alt + 'm</span>' : '';
    h += '<div class="stadium-mini">';
    h += '<span class="sm-flag">🏟️</span>';
    h += '<div class="sm-info">';
    h += '<div class="sm-name">' + esc(s.nombre) + '</div>';
    h += '<div class="sm-city">' + esc(s.ciudad) + ', ' + esc(s.pais) + warn + '</div>';
    h += '</div>';
    h += '<span class="sm-temp">' + temp + '</span>';
    h += '</div>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: SUREBETS ═══════════ */
function renderSurebets(partidos) {
  const list = $('#surebetList');
  const allSurebets = [];
  partidos.forEach(p => {
    (p.surebets || []).forEach(sb => {
      allSurebets.push({partido:p, surebet:sb});
    });
  });
  allSurebets.sort((a,b) => (b.surebet.retorno_porcentaje||0) - (a.surebet.retorno_porcentaje||0));

  if (!allSurebets.length) {
    list.innerHTML = '<div class="empty-state">No se detectaron surebets ahora</div>';
    return;
  }
  let h = '';
  allSurebets.slice(0,8).forEach(item => {
    const p = item.partido;
    const sb = item.surebet;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="surebet-item">';
    h += '<div class="sb-teams">' + flagFor(p.equipo_local) + ' ' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' ' + flagFor(p.equipo_visitante) + '</div>';
    h += '<div class="sb-meta">';
    h += '<span class="sb-ret">💎 +' + fmtNum(sb.retorno_porcentaje,2) + '%</span>';
    h += '<span class="sb-casas">' + esc((sb.casas_usadas||[]).join(', ') || '—') + '</span>';
    h += '</div>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: VALUE BETS ═══════════ */
function renderValueBets(partidos) {
  const list = $('#valueList');
  const allVB = [];
  partidos.forEach(p => {
    (p.value_bets || []).forEach(vb => {
      allVB.push({partido:p, vb:vb});
    });
  });
  allVB.sort((a,b) => (b.vb.ev_porcentaje||0) - (a.vb.ev_porcentaje||0));

  if (!allVB.length) {
    list.innerHTML = '<div class="empty-state">No hay oportunidades EV+ ahora</div>';
    return;
  }
  let h = '';
  allVB.slice(0,5).forEach(item => {
    const p = item.partido;
    const vb = item.vb;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="value-item">';
    h += '<div class="vb-header">';
    h += '<span class="vb-team">' + esc(vb.resultado || '—') + ' @ ' + vb.cuota + '</span>';
    h += '<span class="vb-ev">+' + fmtNum(vb.ev_porcentaje,2) + '%</span>';
    h += '</div>';
    h += '<div class="vb-sub">' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' · <span>' + esc(vb.casa || '—') + '</span></div>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: TEAMS GRID ═══════════ */
function renderTeams(bracket) {
  const grid = $('#teamsGrid');
  const seen = new Set();
  const teams = [];
  bracket.forEach(g => {
    g.equipos.forEach(eq => {
      if (!seen.has(eq)) { seen.add(eq); teams.push(eq); }
    });
  });
  teams.sort();
  let h = '';
  teams.forEach(t => {
    const slug = slugify(t);
    h += '<a href="/partido/' + slug + '-vs-" class="team-chip">';
    h += '<span class="tc-flag">' + flagFor(t) + '</span>';
    h += '<span class="tc-name">' + esc(t) + '</span>';
    h += '</a>';
  });
  grid.innerHTML = h;
}

/* ═══════════ RENDER: PERFORMANCE ═══════════ */
function renderPerformance(partidos, continenteMap, continenteColors, continenteNames) {
  const list = $('#perfList');
  // Calcula probabilidad promedio de ganar de cuotas
  const teamProbs = {};
  partidos.forEach(p => {
    const probs = p.probabilidades_no_vig || {};
    [p.equipo_local, p.equipo_visitante].forEach(t => {
      if (!t) return;
      if (!teamProbs[t]) teamProbs[t] = {total:0,count:0};
      const prob = t === p.equipo_local ? (probs.local || 0) : (probs.visitante || 0);
      teamProbs[t].total += prob;
      teamProbs[t].count += 1;
    });
  });
  const ranked = Object.entries(teamProbs)
    .map(([name,data]) => ({name, avg:data.total/data.count}))
    .sort((a,b) => b.avg - a.avg)
    .slice(0,10);

  if (!ranked.length) {
    list.innerHTML = '<div class="empty-state">Sin datos de rendimiento disponibles</div>';
    return;
  }

  const max = ranked[0].avg;
  let h = '';
  ranked.forEach((t,i) => {
    const pct = Math.round(t.avg);
    const continent = continenteMap[t.name] || 'europe';
    const color = continenteColors[continent] || '#00d4ff';
    h += '<div class="perf-row">';
    h += '<span class="perf-rank">' + (i+1) + '</span>';
    h += '<span class="perf-flag">' + flagFor(t.name) + '</span>';
    h += '<span class="perf-name">' + esc(t.name) + '</span>';
    h += '<div class="perf-track"><div class="perf-bar" style="width:' + (max>0?(t.avg/max*100):0) + '%;background:linear-gradient(90deg,' + color + '88,' + color + ')">' + (pct>30?pct+'%':'') + '</div></div>';
    h += '<span class="perf-pct">' + pct + '%</span>';
    h += '</div>';
  });
  list.innerHTML = h;
}

/* ═══════════ RENDER: TOP ODDS ═══════════ */
function renderTopOdds(partidos) {
  const list = $('#oddsList');
  // Mejor cuota por partido (la más alta de las 3)
  const odds = [];
  partidos.forEach(p => {
    const mc = p.mejor_cuota || {};
    const best = Math.max(mc.local?.valor||0, mc.empate?.valor||0, mc.visitante?.valor||0);
    if (best > 0) odds.push({partido:p, best});
  });
  odds.sort((a,b) => b.best - a.best);

  if (!odds.length) {
    list.innerHTML = '<div class="empty-state">Sin cuotas disponibles</div>';
    return;
  }
  let h = '';
  odds.slice(0,8).forEach(o => {
    const p = o.partido;
    const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);
    h += '<a href="/partido/' + slug + '" class="odds-mini">';
    h += '<span class="om-teams">' + flagFor(p.equipo_local) + ' ' + esc(p.equipo_local) + ' vs ' + esc(p.equipo_visitante) + ' ' + flagFor(p.equipo_visitante) + '</span>';
    h += '<span class="om-odds">' + o.best + '</span>';
    h += '</a>';
  });
  list.innerHTML = h;
}

/* ═══════════ CIRCUIT LINES ═══════════ */
function drawCircuitLines() {
  const svg = $('#circuitSvg');
  const bracket = $('#panelBracket');
  const stadiums = $('#panelStadiums');
  const surebets = $('#panelSurebetsStack');
  const teams = $('#panelTeams');
  const performance = $('#panelPerformance');
  const topOdds = $('#panelTopOdds');

  if (!bracket) return;

  const br = bracket.getBoundingClientRect();
  const cx = br.left + br.width/2;
  const cy = br.top + br.height/2;

  const panels = [
    {el:stadiums, side:'left', top:true},
    {el:surebets, side:'right', top:true},
    {el:teams, side:'left', top:false},
    {el:performance, side:'center', top:false},
    {el:topOdds, side:'right', top:false},
  ];

  let svgInner = '';
  panels.forEach(({el,side}) => {
    if (!el) return;
    const r = el.getBoundingClientRect();
    let tx, ty;
    if (side === 'left') { tx = r.right; ty = r.top + r.height/2; }
    else if (side === 'right') { tx = r.left; ty = r.top + r.height/2; }
    else { tx = r.left + r.width/2; ty = r.top; }

    svgInner += '<line x1="' + cx + '" y1="' + cy + '" x2="' + tx + '" y2="' + ty + '" class="circuit-line" filter="url(#glowLine)"/>';
    svgInner += '<circle cx="' + tx + '" cy="' + ty + '" r="3" class="node-pulse"/>';
  });
  // Node at bracket center
  svgInner += '<circle cx="' + cx + '" cy="' + cy + '" r="4" class="node-pulse" style="animation-delay:.5s"/>';

  svg.innerHTML = '<defs><filter id="glowLine"><feGaussianBlur stdDeviation="2" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>' + svgInner;
}

/* ═══════════ MOBILE TABS ═══════════ */
function initMobileTabs() {
  const tabs = $$('.tab-btn');
  tabs.forEach(btn => {
    btn.addEventListener('click', () => {
      tabs.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const panelId = btn.dataset.panel;
      $$('.dashboard-grid > .panel, .dashboard-grid > .panel-surebets-stack').forEach(p => {
        p.classList.remove('active');
      });
      const panel = document.getElementById(panelId);
      if (panel) panel.classList.add('active');
      // Always show bracket
      $('#panelBracket').classList.add('active');
    });
  });
}

/* ═══════════ INIT ═══════════ */
(async () => {
  try {
    const [dashData, matchData] = await Promise.all([
      fetchDashboard(),
      fetchMatchesDay(),
    ]);

    if (dashData.ok) {
      renderBracket(dashData.bracket);
      renderStadiums(dashData.stadiums);
      renderTeams(dashData.bracket);
    }

    if (matchData.ok && matchData.partidos) {
      renderSurebets(matchData.partidos);
      renderValueBets(matchData.partidos);
      renderTopOdds(matchData.partidos);
      if (dashData.ok) {
        renderPerformance(matchData.partidos, dashData.continente_map, dashData.continente_colors, dashData.continente_names);
      }
    }
  } catch(e) {
    console.error('Dashboard load error:', e);
  }

  initMobileTabs();

  // Redraw circuit lines on resize
  let resizeTimer;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(drawCircuitLines, 200);
  });
  setTimeout(drawCircuitLines, 600);
})();
</script>

</body>
</html>
</file>

<file path="templates/index.html">
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<meta name="description" content="Análisis de valor para el apostador chileno. Cuotas, probabilidades reales, surebets y EV+ del Mundial 2026. Información, sin afiliados.">
<title>Mundial 2026 — Análisis de Valor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   MUNDIAL 2026 — SOFASCORE/BETFAIR STYLE · DARK PRO
   Mobile-first · Clickable cards → /partido/{slug} · Day grouping
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-card:    #0e0e18;
  --bg-hover:   #111122;
  --bg-surface: #111119;
  --bg-input:   #151520;
  --border:     #1c1c2a;
  --border-sub: #151524;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.07);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.07);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, -apple-system, sans-serif;
  --font-mono:  'JetBrains Mono', 'Cascadia Code', monospace;
  --radius-sm:  8px;
  --radius:     10px;
  --radius-lg:  14px;
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:14px;line-height:1.5;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(ellipse at 15% 0%, rgba(0,212,255,.025) 0%, transparent 50%),
    radial-gradient(ellipse at 85% 100%, rgba(0,255,136,.02) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(0,212,255,.01) 0%, transparent 70%);
}

/* ═══════════ HEADER — fixed, glass ═══════════ */
#header{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.92);
  backdrop-filter:blur(18px) saturate(180%);
  -webkit-backdrop-filter:blur(18px) saturate(180%);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.header-inner{
  max-width:1400px;margin:0 auto;
  display:flex;align-items:center;justify-content:space-between;
  height:52px;gap:8px;
  padding:0 16px;
}
.header-left{
  display:flex;align-items:center;gap:7px;
  min-width:0;flex-shrink:0;
}
.brand-ring{
  width:30px;height:30px;border-radius:8px;
  background:linear-gradient(135deg, var(--cyan), #0090b0);
  display:flex;align-items:center;justify-content:center;
  font-size:14px;color:#0a0a0f;flex-shrink:0;
  box-shadow:0 0 16px rgba(0,212,255,.18);
  position:relative;
}
.brand-ring::after{
  content:'';position:absolute;inset:-2px;border-radius:10px;
  border:1px solid rgba(0,212,255,.25);pointer-events:none;
}
.brand-text{line-height:1.15}
.brand-text .bn{
  font-size:13px;font-weight:800;letter-spacing:-.2px;
  color:var(--white);white-space:nowrap;
}
.brand-text .bs{
  font-size:8.5px;color:var(--text-3);letter-spacing:.6px;
  text-transform:uppercase;white-space:nowrap;
  display:block;margin-top:-1px;
}

/* Search */
#searchWrap{flex:1;min-width:0;max-width:200px;position:relative}
#searchInput{
  width:100%;height:32px;border-radius:7px;
  background:var(--bg-input);border:1px solid var(--border);
  color:var(--text-1);font-size:11.5px;font-family:var(--font);
  padding:0 10px 0 30px;outline:none;
  transition:border-color .18s,box-shadow .18s;
}
#searchInput::placeholder{color:var(--text-3)}
#searchInput:focus{
  border-color:var(--cyan);
  box-shadow:0 0 0 3px rgba(0,212,255,.06);
}
.search-icon{
  position:absolute;left:10px;top:50%;transform:translateY(-50%);
  font-size:13px;color:var(--text-3);pointer-events:none;
}

/* Clock */
#clockWrap{
  flex-shrink:0;text-align:right;line-height:1.2;
  font-size:10px;color:var(--text-3);
}
#clockTime{font-size:15px;font-weight:700;color:var(--white);display:block;font-variant-numeric:tabular-nums;font-family:var(--font-mono)}
#clockDate{font-size:9px;color:var(--text-3)}
#clockLive{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  background:var(--green);margin-right:3px;vertical-align:middle;
  box-shadow:0 0 6px rgba(0,255,136,.5);
  animation:clockPulse 2s ease-in-out infinite;
}
@keyframes clockPulse{0%,100%{opacity:1}50%{opacity:.35}}

/* ═══════════ FILTER BAR ═══════════ */
#filterBar{
  position:fixed;top:52px;left:0;right:0;z-index:999;
  background:rgba(10,10,15,.90);
  backdrop-filter:blur(12px);
  -webkit-backdrop-filter:blur(12px);
  border-bottom:1px solid var(--border);
  padding:0 12px;
}
.filter-inner{
  max-width:1400px;margin:0 auto;
  display:flex;gap:5px;overflow-x:auto;
  padding:8px 16px;
  scrollbar-width:none;
}
.filter-inner::-webkit-scrollbar{display:none}
.filter-btn{
  flex-shrink:0;padding:6px 16px;border-radius:18px;
  border:1px solid var(--border);background:var(--bg-card);
  color:var(--text-2);font-size:11.5px;font-weight:600;
  font-family:var(--font);cursor:pointer;
  transition:all .15s ease;white-space:nowrap;
  letter-spacing:.1px;user-select:none;
}
.filter-btn:hover{border-color:var(--cyan-mid);color:var(--text-1)}
.filter-btn.active{
  border-color:var(--cyan);color:var(--cyan);
  background:var(--cyan-dim);
  box-shadow:0 0 12px rgba(0,212,255,.07);
}
.filter-btn .dot{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  margin-right:4px;vertical-align:middle;
}
.filter-btn .dot.green{background:var(--green);box-shadow:0 0 5px rgba(0,255,136,.5)}
.filter-btn .dot.cyan{background:var(--cyan);box-shadow:0 0 5px rgba(0,212,255,.5)}

/* ═══════════ STATUS LINE ═══════════ */
#statusLine{
  position:fixed;top:90px;left:0;right:0;z-index:998;
  text-align:center;font-size:9.5px;color:var(--text-3);
  padding:4px 0;letter-spacing:.3px;
  background:rgba(10,10,15,.85);
  backdrop-filter:blur(8px);
  -webkit-backdrop-filter:blur(8px);
  transition:opacity .3s;
}
#statusLine .sdot{
  display:inline-block;width:5px;height:5px;border-radius:50%;
  margin-right:4px;vertical-align:middle;
}
#statusLine .sdot.ok{background:var(--green);box-shadow:0 0 5px rgba(0,255,136,.4)}
#statusLine .sdot.err{background:var(--red);box-shadow:0 0 5px rgba(255,68,102,.4)}

/* ═══════════ MAIN ═══════════ */
#main{
  padding:116px 16px 32px;
  max-width:1400px;margin:0 auto;
  position:relative;z-index:1;
}

/* ── INTRO ── */
.intro{
  padding:8px 4px 16px;text-align:center;
}
.intro h2{font-size:18px;font-weight:700;margin-bottom:2px}
.intro p{font-size:11.5px;color:var(--text-3);max-width:360px;margin:0 auto}

/* ── LOADING ── */
.loading{
  display:flex;flex-direction:column;align-items:center;gap:12px;
  padding:48px 16px;color:var(--text-3);
}
.spinner{
  width:30px;height:30px;border:2.5px solid var(--border);
  border-top-color:var(--cyan);border-radius:50%;
  animation:spin .7s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}

/* ── EMPTY / ERROR ── */
.empty-state,.error-state{
  text-align:center;padding:36px 16px;color:var(--text-3);
}
.empty-icon{font-size:40px;margin-bottom:10px}
.empty-state h3{font-size:15px;color:var(--text-2);margin-bottom:4px;font-weight:600}
.empty-state p,.error-state p{font-size:12px}
.error-state{color:var(--red)}

/* ═══════════ DAY SEPARATOR ═══════════ */
.day-separator{
  display:flex;align-items:center;gap:10px;
  margin:18px 0 10px;padding:0 4px;
}
.day-separator .day-line{
  flex:1;height:1px;
  background:linear-gradient(90deg, transparent, var(--border), transparent);
}
.day-separator .day-label{
  font-size:10px;font-weight:700;color:var(--text-3);
  text-transform:uppercase;letter-spacing:1.2px;
  white-space:nowrap;
  padding:3px 10px;border-radius:12px;
  background:var(--bg-surface);border:1px solid var(--border);
}

/* ═══════════ MATCH CARD ═══════════ */
.match-card{
  background:var(--bg-card);
  border:1px solid var(--border);
  border-radius:var(--radius);overflow:hidden;
  margin-bottom:8px;cursor:pointer;
  transition:border-color .2s,box-shadow .2s,transform .12s;
  position:relative;
  text-decoration:none;color:inherit;display:block;
}
.match-card:hover{border-color:var(--border-glow, #2a2a44)}
.match-card.surebet-card{border-left:3px solid var(--green)}
.match-card.evplus-card{border-left:3px solid var(--cyan)}

/* ── COMPACT ROW (~80px) ── */
.card-compact{
  display:flex;align-items:center;gap:10px;
  padding:14px 14px;min-height:76px;
}
/* Time block */
.card-time{
  font-size:10px;color:var(--text-3);white-space:nowrap;
  min-width:42px;text-align:center;flex-shrink:0;line-height:1.25;
}
.card-time .tnum{
  font-size:16px;font-weight:700;color:var(--white);display:block;
  font-family:var(--font-mono);letter-spacing:-.5px;
}
.card-time .tdate{font-size:8.5px;text-transform:uppercase;letter-spacing:.3px}

/* Teams */
.card-teams{flex:1;min-width:0}
.card-teams .team{
  display:flex;align-items:center;gap:6px;
  font-size:13.5px;font-weight:700;line-height:1.35;
}
.card-teams .team .flag{font-size:16px;flex-shrink:0;line-height:1}
.card-teams .team .tname{
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
}
.card-teams .vs{
  font-size:8.5px;color:var(--text-4);font-weight:600;
  text-align:center;padding:1px 0;letter-spacing:.5px;
  text-transform:uppercase;
}

/* Probability micro-bars */
.card-probs{
  display:flex;flex-direction:column;gap:3px;flex-shrink:0;
  min-width:70px;max-width:100px;
}
.prob-micro{display:flex;align-items:center;gap:4px}
.prob-micro .track{
  flex:1;height:6px;background:#1a1a28;border-radius:3px;overflow:hidden;
}
.prob-micro .bar{height:100%;border-radius:3px;transition:width .55s ease}
.bar.local-bar{background:linear-gradient(90deg, #006080, var(--cyan))}
.bar.draw-bar{background:linear-gradient(90deg, #604000, #997300)}
.bar.away-bar{background:linear-gradient(90deg, #700028, var(--red))}
.prob-micro .pct{
  font-size:9px;font-weight:700;color:var(--text-2);width:28px;text-align:right;
  font-variant-numeric:tabular-nums;
}

/* Badges */
.card-badges{
  display:flex;flex-direction:column;gap:3px;flex-shrink:0;
}
.badge{
  display:inline-flex;align-items:center;gap:4px;
  padding:3px 7px;border-radius:10px;font-size:9px;
  font-weight:700;letter-spacing:.2px;white-space:nowrap;
}
.badge-surebet{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.25);
  color:var(--green);font-family:var(--font-mono);
}
.badge-ev{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.25);
  color:var(--cyan);font-family:var(--font-mono);
}

/* ── No matches ── */
.no-matches{
  text-align:center;padding:32px 16px;color:var(--text-3);font-size:12px;
}

/* ── Refresh bar ── */
.refresh-bar{
  display:flex;align-items:center;justify-content:center;gap:8px;
  padding:14px 0 4px;font-size:10px;color:var(--text-3);
}
.refresh-btn{
  background:var(--bg-card);border:1px solid var(--border);
  color:var(--cyan);padding:6px 14px;border-radius:6px;
  font-size:10px;font-weight:600;cursor:pointer;
  transition:all .15s;font-family:var(--font);
}
.refresh-btn:hover{border-color:var(--cyan);background:var(--cyan-dim)}

/* ═══════════ FOOTER ═══════════ */
.footer{
  padding:20px 16px 28px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1400px;margin:0 auto;position:relative;z-index:1;
}
.footer-badge{
  display:inline-flex;align-items:center;gap:6px;
  background:var(--red-dim);border:1px solid rgba(255,68,102,.18);
  border-radius:20px;padding:5px 14px;
  font-size:10px;font-weight:700;color:var(--red);
  margin-bottom:8px;letter-spacing:.3px;
}
.footer-text{font-size:9px;color:var(--text-3);line-height:1.7}
.footer-text a{color:var(--cyan);text-decoration:none}

/* ═══════════ RESPONSIVE ═══════════ */
@media (max-width: 767px){
  .header-inner{max-width:100%;padding:0 12px}
  .filter-inner{max-width:100%;padding:8px 12px}
  #main{max-width:100%;padding:116px 12px 32px}
  .footer{max-width:100%;padding:20px 12px 28px}
  #header{padding:0}
  #filterBar{padding:0}
}
@media (min-width: 480px){
  .card-compact{padding:14px 16px}
  .card-time .tnum{font-size:17px}
  .card-teams .team{font-size:14px}
}
@media (min-width: 768px){
  #header{padding:0}
  #filterBar{padding:0}
  .match-card{border-radius:var(--radius-lg)}
}

/* ═══════════ ANIMATIONS: FLAG WAVE ═══════════ */
.card-teams .team .flag {
  display: inline-block;
  transform-origin: left center;
  animation: flagWave 2s ease-in-out infinite;
}
.card-teams .team:nth-child(1) .flag { animation-delay: 0s; }
.card-teams .team:nth-child(3) .flag { animation-delay: 0.18s; }

@keyframes flagWave {
  0%, 100% { transform: rotate(0deg) skewX(0deg); }
  15%  { transform: rotate(2.5deg) skewX(-2deg); }
  35%  { transform: rotate(-1.5deg) skewX(1.5deg); }
  55%  { transform: rotate(1.8deg) skewX(-1.2deg); }
  75%  { transform: rotate(-2deg) skewX(2deg); }
}

/* ═══════════ ANIMATIONS: VS RETRO ═══════════ */
.card-teams .vs {
  display: inline-block;
  font-weight: 900;
  animation: vsPulse 1.5s ease-in-out infinite, vsGlow 3s step-end infinite;
}
@keyframes vsPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.3); }
}
@keyframes vsGlow {
  0%, 25%   { color: #00d4ff; text-shadow: 0 0 6px #00d4ff, 0 0 14px rgba(0,212,255,.6); }
  26%, 50%  { color: #00ff88; text-shadow: 0 0 6px #00ff88, 0 0 14px rgba(0,255,136,.6); }
  51%, 75%  { color: #ff4444; text-shadow: 0 0 6px #ff4444, 0 0 14px rgba(255,68,102,.6); }
  76%, 100% { color: #ffc400; text-shadow: 0 0 6px #ffc400, 0 0 14px rgba(255,196,0,.5); }
}
</style>
</head>
<body>

<!-- ═══════ HEADER ═══════ -->
<header id="header">
  <div class="header-inner">
    <div class="header-left">
      <div class="brand-ring">⚽</div>
      <div class="brand-text">
        <span class="bn">Mundial 2026</span>
        <span class="bs">Análisis de valor · Mundial 2026</span>
      </div>
    </div>
    <div id="searchWrap">
      <span class="search-icon">🔍</span>
      <input id="searchInput" type="search" placeholder="Buscar equipos…" autocomplete="off" enterkeyhint="search">
    </div>
    <div id="clockWrap">
      <span id="clockTime">--:--</span>
      <span id="clockDate">---</span>
    </div>
  </div>
</header>

<!-- ═══════ FILTER BAR ═══════ -->
<nav id="filterBar">
  <div class="filter-inner">
    <button class="filter-btn active" data-filter="todos">Todos</button>
    <button class="filter-btn" data-filter="surebets"><span class="dot green"></span> Surebets</button>
    <button class="filter-btn" data-filter="evplus"><span class="dot cyan"></span> EV+</button>
    <button class="filter-btn" data-filter="hoy">⚡ Hoy</button>
    <button class="filter-btn" data-filter="manana">📅 Mañana</button>
  </div>
</nav>

<!-- ═══════ STATUS ═══════ -->
<div id="statusLine"><span class="sdot ok"></span> <span id="statusText">conectando…</span></div>

<!-- ═══════ MAIN ═══════ -->
<main id="main">
  <div class="intro">
    <h2>Partidos del día</h2>
    <p>Cuotas, probabilidad real y análisis de valor. Información, sin afiliados.</p>
  </div>
  <div class="loading" id="loading">
    <div class="spinner"></div>
    <span>Cargando partidos…</span>
  </div>
</main>

<!-- ═══════ FOOTER ═══════ -->
<footer class="footer">
  <div class="footer-badge">🔞 +18 · Juego responsable</div>
  <div class="footer-text">
    Sitio informativo. No ejecuta apuestas ni tiene afiliados con casas.<br>
    Cuotas via The Odds API · Motor flifli · Probabilidades sin margen.<br>
    ¿Problemas con el juego? <strong>+56 2 2510 3067</strong> ·
    <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
  </div>
</footer>

<script>
/* ════════════════════════════════════════════════════
   MUNDIAL 2026 — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG EMOJI ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷","corea del norte":"🇰🇵",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴󠁧󠁢󠁳󠁣󠁴󠁿","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

function flagFor(name) {
  if (!name) return '🏳️';
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

/* ── HELPERS ── */
function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function nvl(v, d) { return (v == null || v === 0) ? d : v; }

function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}

function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

/* ── UTC → Santiago ── */
function toSantiago(iso) {
  if (!iso) return null;
  return new Date(iso + (iso.endsWith('Z') || iso.includes('+') ? '' : ''));
}

function fmtShort(date) {
  if (!date) return '—';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', hour12:false,
  });
}

function fmtDay(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'short', day:'numeric', month:'short',
  });
}

function fmtDayFull(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'long', day:'numeric', month:'long',
  });
}

function dateKey(date) {
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', year:'numeric', month:'2-digit', day:'2-digit',
  });
}

/* ═══════════ CLOCK (every second) ═══════════ */
function updateClock() {
  const now = new Date();
  const t = now.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', second:'2-digit', hour12:false,
  });
  const d = now.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'short', day:'numeric', month:'short',
  });
  $('#clockTime').innerHTML = '<span id="clockLive"></span>' + t;
  $('#clockDate').textContent = d;
}
updateClock();
setInterval(updateClock, 1000);

/* ═══════════ STATE ═══════════ */
let allMatches = [];
let currentFilter = 'todos';
let currentDay = 'hoy';

/* ═══════════ STATUS ═══════════ */
function setStatus(ok, msg) {
  const dot = $('#statusLine .sdot');
  const txt = $('#statusText');
  dot.className = 'sdot ' + (ok ? 'ok' : 'err');
  txt.textContent = msg;
}

/* ═══════════ DATA ═══════════ */
async function fetchMatches(dia) {
  const resp = await fetch('/api/mundial/hoy' + (dia ? '?dia=' + dia : ''));
  return resp.json();
}

async function loadDay(dia) {
  const main = $('#main');
  const loading = $('#loading');

  main.querySelectorAll('.match-card,.error-state,.empty-state,.refresh-bar,.no-matches,.day-separator')
    .forEach(el => el.remove());
  if (loading) loading.style.display = 'flex';

  setStatus(false, 'cargando…');

  try {
    const data = await fetchMatches(dia);
    if (loading) loading.style.display = 'none';

    if (!data.ok) {
      setStatus(false, 'error API');
      main.insertAdjacentHTML('beforeend',
        '<div class="error-state"><p>⚠️ ' + esc(data.error || 'Error desconocido') + '</p></div>');
      return [];
    }

    const count = data.partidos ? data.partidos.length : 0;
    setStatus(true, count + ' partido' + (count !== 1 ? 's' : ''));

    if (!count) {
      main.insertAdjacentHTML('beforeend',
        '<div class="empty-state"><div class="empty-icon">📅</div><h3>Sin partidos</h3><p>No hay encuentros programados para este día.</p></div>');
      return [];
    }

    data.partidos.sort((a, b) => {
      const da = toSantiago(a.comienza_en);
      const db = toSantiago(b.comienza_en);
      return (da ? da.getTime() : 0) - (db ? db.getTime() : 0);
    });

    let lastDayKey = null;
    data.partidos.forEach(p => {
      const date = toSantiago(p.comienza_en);
      const dk = date ? dateKey(date) : null;
      if (dk && dk !== lastDayKey) {
        main.insertAdjacentHTML('beforeend',
          '<div class="day-separator"><span class="day-line"></span><span class="day-label">' + fmtDayFull(date) + '</span><span class="day-line"></span></div>');
        lastDayKey = dk;
      }
      main.insertAdjacentHTML('beforeend', renderCard(p));
    });

    const updated = data.actualizado ? new Date(data.actualizado) : new Date();
    const ts = updated.toLocaleTimeString('es-CL', {hour:'2-digit', minute:'2-digit', timeZone:'America/Santiago'});
    main.insertAdjacentHTML('beforeend',
      '<div class="refresh-bar">Actualizado ' + ts + ' · <button class="refresh-btn" onclick="refreshData()">↻ Actualizar</button></div>');

    return data.partidos;

  } catch (e) {
    if (loading) loading.style.display = 'none';
    setStatus(false, 'sin conexión');
    main.insertAdjacentHTML('beforeend',
      '<div class="error-state"><p>🔌 Error de conexión: ' + esc(e.message) + '</p></div>');
    return [];
  }
}

/* ═══════════ SLUGIFY ═══════════ */
function slugify(team) {
  if (!team) return '';
  return team.toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

/* ═══════════ RENDER CARD ═══════════ */
function renderCard(p) {
  const probs = p.probabilidades_no_vig || {};
  const hasProbs = probs.local != null && probs.visitante != null;
  const surebets = p.surebets || [];
  const valueBets = p.value_bets || [];
  const hasSurebet = surebets.length > 0;
  const hasEV = valueBets.length > 0;

  let cls = 'match-card';
  if (hasSurebet) cls += ' surebet-card';
  else if (hasEV) cls += ' evplus-card';

  const date = toSantiago(p.comienza_en);
  const slug = slugify(p.equipo_local) + '-vs-' + slugify(p.equipo_visitante);

  let h = '<a href="/partido/' + slug + '" class="' + cls + '">';

  // ── COMPACT ROW ──
  h += '<div class="card-compact">';

  // Time
  h += '<div class="card-time">';
  h += '<span class="tnum">' + fmtShort(date) + '</span>';
  h += '<span class="tdate">' + fmtDay(date) + '</span>';
  h += '</div>';

  // Teams
  h += '<div class="card-teams">';
  h += '<div class="team"><span class="flag">' + flagFor(p.equipo_local) + '</span><span class="tname">' + esc(p.equipo_local) + '</span></div>';
  h += '<div class="vs">vs</div>';
  h += '<div class="team"><span class="flag">' + flagFor(p.equipo_visitante) + '</span><span class="tname">' + esc(p.equipo_visitante) + '</span></div>';
  h += '</div>';

  // Probability micro-bars
  h += '<div class="card-probs">';
  if (hasProbs) {
    const outcomes = [
      {pct:probs.local,cls:'local-bar'},
    ];
    if (probs.empate != null) outcomes.push({pct:probs.empate,cls:'draw-bar'});
    outcomes.push({pct:probs.visitante,cls:'away-bar'});
    outcomes.forEach(o => {
      const pct = Math.round(o.pct || 0);
      h += '<div class="prob-micro"><div class="track"><div class="bar ' + o.cls + '" style="width:' + pct + '%"></div></div><span class="pct">' + pct + '%</span></div>';
    });
  } else {
    h += '<div style="font-size:10px;color:var(--text-3);text-align:center;padding:4px 0;">—</div>';
  }
  h += '</div>';

  // Badges
  h += '<div class="card-badges">';
  if (hasSurebet) {
    const sb = surebets[0];
    h += '<span class="badge badge-surebet">💎 +' + fmtNum(sb.retorno_porcentaje, 2) + '%</span>';
  }
  if (hasEV && valueBets.length > 0) {
    const best = valueBets.reduce((a,b) => (a.ev_porcentaje||0) > (b.ev_porcentaje||0) ? a : b);
    h += '<span class="badge badge-ev">📈 +' + fmtNum(best.ev_porcentaje, 2) + '%</span>';
  }
  h += '</div>';

  h += '</div>'; // card-compact

  h += '</a>'; // match-card
  return h;
}

/* ═══════════ FILTERING ═══════════ */
function applyFilter(filter) {
  currentFilter = filter;
  const cards = $$('.match-card', $('#main'));
  const searchVal = $('#searchInput').value.toLowerCase().trim();

  $$('.filter-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.filter === filter);
  });

  let visible = 0;
  let lastVisibleDay = null;

  cards.forEach(card => {
    const href = card.getAttribute('href') || '';
    // Find matching data from allMatches by checking team names in href
    const slugPart = href.replace('/partido/', '');
    const p = allMatches.find(m => {
      const mSlug = slugify(m.equipo_local) + '-vs-' + slugify(m.equipo_visitante);
      return mSlug === slugPart;
    });
    if (!p) { card.style.display = 'none'; return; }

    let show = true;

    if (searchVal) {
      const l = (p.equipo_local||'').toLowerCase();
      const v = (p.equipo_visitante||'').toLowerCase();
      if (!l.includes(searchVal) && !v.includes(searchVal)) show = false;
    }

    if (filter === 'surebets') {
      show = show && (p.surebets||[]).length > 0;
    } else if (filter === 'evplus') {
      show = show && (p.value_bets||[]).length > 0;
    }

    if (show) {
      card.style.display = '';
      visible++;
      lastVisibleDay = card;
    } else {
      card.style.display = 'none';
    }
  });

  const seps = $$('.day-separator', $('#main'));
  seps.forEach(sep => {
    let hasVisibleAfter = false;
    let el = sep.nextElementSibling;
    while (el) {
      if (el.classList.contains('day-separator')) break;
      if ((el.classList.contains('match-card') || el.tagName === 'A') && el.style.display !== 'none') {
        hasVisibleAfter = true; break;
      }
      el = el.nextElementSibling;
    }
    sep.style.display = hasVisibleAfter ? '' : 'none';
  });

  const existing = $('#main').querySelector('.no-matches');
  if (existing) existing.remove();
  if (visible === 0 && cards.length > 0) {
    let msg = 'No se encontraron partidos con este filtro.';
    if (filter === 'surebets') msg = 'No hay surebets disponibles ahora.';
    if (filter === 'evplus') msg = 'No hay oportunidades EV+ disponibles ahora.';
    $('#main').insertAdjacentHTML('beforeend', '<div class="no-matches">' + msg + '</div>');
  }
}

/* ═══════════ EVENTS ═══════════ */
$$('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const f = btn.dataset.filter;

    if (f === 'manana' && currentDay !== 'manana') {
      currentDay = 'manana';
      setLoading(true);
      loadDay('manana').then(m => {
        allMatches = m;
        applyFilter('manana');
        $('#main').querySelector('.intro h2').textContent = 'Partidos de mañana';
      });
    } else if (f === 'hoy' && currentDay !== 'hoy') {
      currentDay = 'hoy';
      setLoading(true);
      loadDay('hoy').then(m => {
        allMatches = m;
        applyFilter('hoy');
        $('#main').querySelector('.intro h2').textContent = 'Partidos del día';
      });
    } else if (f === 'todos' || f === 'surebets' || f === 'evplus') {
      applyFilter(f);
    } else if ((f === 'hoy' || f === 'manana') && currentDay === f) {
      refreshData();
    }
  });
});

let searchTimer;
$('#searchInput').addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => applyFilter(currentFilter), 150);
});

function setLoading(show) {
  const l = $('#loading');
  if (l) l.style.display = show ? 'flex' : 'none';
}

function refreshData() {
  setLoading(true);
  $$('.match-card', $('#main')).forEach(el => el.remove());
  const nm = $('#main').querySelector('.no-matches');
  if (nm) nm.remove();
  const rb = $('#main').querySelector('.refresh-bar');
  if (rb) rb.remove();
  $$('.day-separator', $('#main')).forEach(el => el.remove());

  loadDay(currentDay).then(m => {
    allMatches = m;
    if (currentFilter === 'surebets' || currentFilter === 'evplus') {
      applyFilter(currentFilter);
    }
  });
}

/* ═══════════ INIT ═══════════ */
loadDay('hoy').then(m => { allMatches = m; });
</script>

</body>
</html>
</file>

<file path="templates/partido.html">
<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0a0a0f">
<meta name="description" content="Análisis completo del partido. Cuotas, probabilidades reales, surebets, EV+ y reseña experta.">
<title>Partido — Mundial 2026</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
/* ═══════════════════════════════════════════════════════
   PARTIDO — FULL MATCH PAGE · DARK PRO
   Mobile-first · #0a0a0f · #00d4ff / #00ff88
   ═══════════════════════════════════════════════════════ */
:root {
  --bg:         #0a0a0f;
  --bg-card:    #0e0e18;
  --bg-surface: #111119;
  --border:     #1c1c2a;
  --cyan:       #00d4ff;
  --cyan-dim:   rgba(0,212,255,.07);
  --cyan-mid:   rgba(0,212,255,.14);
  --green:      #00ff88;
  --green-dim:  rgba(0,255,136,.07);
  --green-mid:  rgba(0,255,136,.14);
  --yellow:     #ffc400;
  --red:        #ff4466;
  --red-dim:    rgba(255,68,102,.08);
  --white:      #f0f0f8;
  --text-1:     #e0e0ec;
  --text-2:     #9898b0;
  --text-3:     #5c5c72;
  --text-4:     #3c3c50;
  --font:       'Inter', system-ui, sans-serif;
  --font-mono:  'JetBrains Mono', monospace;
  --radius-sm:  8px;
  --radius:     10px;
  --radius-lg:  14px;
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  font-family:var(--font);
  background:var(--bg);
  color:var(--text-1);
  min-height:100vh;min-height:100dvh;
  font-size:14px;line-height:1.5;
  -webkit-font-smoothing:antialiased;
  position:relative;overflow-x:hidden;
}
body::before{
  content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(ellipse at 15% 0%, rgba(0,212,255,.025) 0%, transparent 50%),
    radial-gradient(ellipse at 85% 100%, rgba(0,255,136,.02) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(0,212,255,.01) 0%, transparent 70%);
}

/* ── TOP BAR ── */
#topBar{
  position:fixed;top:0;left:0;right:0;z-index:1000;
  background:rgba(10,10,15,.92);
  backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
  border-bottom:1px solid var(--border);
  padding:0 12px;height:52px;
  display:flex;align-items:center;
}
.back-btn{
  color:var(--cyan);text-decoration:none;font-size:13px;
  font-weight:600;display:flex;align-items:center;gap:4px;
  padding:6px 12px;border-radius:6px;transition:background .15s;
}
.back-btn:hover{background:var(--cyan-dim)}

/* ── MAIN ── */
#main{
  padding:68px 16px 32px;
  max-width:1400px;margin:0 auto;
  position:relative;z-index:1;
}

/* ── LOADING / ERROR ── */
.loading{
  display:flex;flex-direction:column;align-items:center;gap:12px;
  padding:48px 16px;color:var(--text-3);
}
.spinner{
  width:30px;height:30px;border:2.5px solid var(--border);
  border-top-color:var(--cyan);border-radius:50%;
  animation:spin .7s linear infinite;
}
@keyframes spin{to{transform:rotate(360deg)}}
.error-state{text-align:center;padding:36px 16px;color:var(--red);font-size:13px}

/* ═══════════ MATCH HEADER ═══════════ */
.match-header{
  background:var(--bg-card);border:1px solid var(--border);
  border-radius:var(--radius-lg);padding:20px 16px;
  text-align:center;margin-bottom:16px;
  position:relative;overflow:hidden;
}
.match-header::before{
  content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg, transparent, var(--cyan), transparent);
}
.header-flags{font-size:48px;line-height:1;margin-bottom:8px}
.header-teams{
  font-size:20px;font-weight:800;color:var(--white);
  letter-spacing:-.3px;margin-bottom:6px;
}
.header-vs{color:var(--text-4);font-size:11px;text-transform:uppercase;letter-spacing:1px;margin:0 6px}
.header-datetime{font-size:11.5px;color:var(--text-3);margin-bottom:10px}
.header-datetime .hdate{color:var(--text-2);font-weight:600}
.header-datetime .htime{color:var(--cyan);font-weight:700;font-family:var(--font-mono);margin-left:6px}

.header-badges{display:flex;justify-content:center;gap:8px;flex-wrap:wrap}
.badge-h{
  display:inline-flex;align-items:center;gap:4px;
  padding:4px 12px;border-radius:16px;font-size:10px;
  font-weight:700;letter-spacing:.3px;font-family:var(--font-mono);
}
.badge-h.surebet{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.25);
  color:var(--green);
}
.badge-h.ev{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.25);
  color:var(--cyan);
}

/* ═══════════ SECTIONS ═══════════ */
.section{
  background:var(--bg-card);border:1px solid var(--border);
  border-radius:var(--radius);padding:16px 14px;
  margin-bottom:10px;
}
.section-title{
  font-size:9px;text-transform:uppercase;letter-spacing:1.5px;
  color:var(--cyan);font-weight:700;margin-bottom:10px;
  padding-bottom:6px;border-bottom:1px solid rgba(0,212,255,.12);
  display:flex;align-items:center;gap:6px;
}

/* ── Expert review ── */
.expert-box{
  background:linear-gradient(135deg, rgba(0,212,255,.05), rgba(0,255,136,.03));
  border:1px solid rgba(0,212,255,.16);border-radius:var(--radius-sm);
  padding:14px 16px;position:relative;
}
.expert-box .ex-icon{
  font-size:10px;color:var(--cyan);font-weight:700;
  text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;
  display:block;
}
.expert-box .ex-text{
  font-size:13px;line-height:1.8;color:var(--text-2);
}
.expert-box .ex-text strong{color:var(--text-1);font-weight:700}

/* ── Odds table ── */
.odds-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.odds-table{width:100%;border-collapse:collapse;font-size:12px;min-width:280px}
.odds-table th{
  padding:7px 8px;text-align:left;font-weight:600;
  color:var(--text-3);font-size:8.5px;letter-spacing:.6px;
  text-transform:uppercase;border-bottom:1px solid var(--border);
}
.odds-table th.num{text-align:center}
.odds-table td{
  padding:8px;border-bottom:1px solid rgba(28,28,42,.4);
  color:var(--text-2);font-weight:500;font-variant-numeric:tabular-nums;
}
.odds-table td.num{text-align:center;font-weight:600}
.odds-table td.best{
  color:var(--green);font-weight:700;
  background:var(--green-dim);border-radius:3px;
  font-family:var(--font-mono);
}
.odds-table .casa-name{font-weight:600;color:var(--text-1)}

/* ── Prob bars ── */
.prob-row{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.prob-label{
  width:100px;font-size:11px;color:var(--text-2);font-weight:600;
  flex-shrink:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
}
.prob-track{
  flex:1;height:26px;background:#1a1a28;border-radius:6px;
  overflow:hidden;border:1px solid var(--border);
}
.prob-bar{
  height:100%;border-radius:5px;display:flex;align-items:center;
  padding-left:8px;font-size:11px;font-weight:700;color:#fff;
  transition:width .5s ease;
}
.prob-bar.local-bar{background:linear-gradient(90deg, #006080, var(--cyan))}
.prob-bar.draw-bar{background:linear-gradient(90deg, #604000, var(--yellow))}
.prob-bar.away-bar{background:linear-gradient(90deg, #700028, var(--red))}
.prob-pct{
  width:55px;text-align:right;font-size:13px;
  font-weight:700;color:var(--text-1);flex-shrink:0;
  font-family:var(--font-mono);
}
.prob-odds{font-size:8.5px;color:var(--text-3);display:block;font-weight:500}

/* ── Best odds chips ── */
.best-row{display:flex;gap:8px;flex-wrap:wrap}
.best-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:var(--radius-sm);padding:12px 14px;flex:1;min-width:100px;
}
.best-chip .chip-label{font-size:8.5px;text-transform:uppercase;letter-spacing:1px;color:var(--text-3);margin-bottom:4px}
.best-chip .chip-val{font-size:22px;font-weight:800;color:var(--green);font-family:var(--font-mono)}
.best-chip .chip-casa{font-size:9px;color:var(--text-3);margin-top:4px}

/* ── Over/Under ── */
.ou-row{display:flex;gap:6px;flex-wrap:wrap}
.ou-chip{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:6px;padding:6px 10px;font-size:10px;
  font-variant-numeric:tabular-nums;
}
.ou-chip .oul{color:var(--text-3);font-weight:500}
.ou-chip .ouv{color:var(--text-1);font-weight:700;margin-left:5px}

/* ── Value / Surebet alerts ── */
.value-alert{
  background:var(--cyan-dim);border:1px solid rgba(0,212,255,.16);
  border-radius:var(--radius-sm);padding:10px 14px;margin-bottom:6px;
  font-size:11px;
}
.value-alert strong{color:var(--cyan)}
.value-alert .vsub{color:var(--text-3);margin-top:4px;font-size:10px}

.surebet-alert{
  background:var(--green-dim);border:1px solid rgba(0,255,136,.20);
  border-radius:var(--radius-sm);padding:10px 14px;margin-bottom:6px;
  font-size:11px;
}
.surebet-alert strong{color:var(--green)}
.surebet-alert .ssub{color:var(--text-3);margin-top:4px;font-size:10px}

/* ── Kelly table ── */
.kelly-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.kelly-table{
  width:100%;border-collapse:collapse;font-size:10px;margin-top:4px;min-width:360px;
}
.kelly-table th{
  padding:6px 5px;text-align:left;font-weight:600;
  color:var(--text-3);font-size:8px;text-transform:uppercase;
  letter-spacing:.5px;border-bottom:1px solid var(--border);
}
.kelly-table th.num{text-align:right}
.kelly-table td{
  padding:6px 5px;border-bottom:1px solid rgba(28,28,42,.35);
  color:var(--text-2);font-variant-numeric:tabular-nums;
}
.kelly-table td.num{text-align:right}
.kelly-table td.stake{color:var(--green);font-weight:600;font-family:var(--font-mono)}

/* ── Stadium + Weather card ── */
.stadium-section{background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:16px 14px;margin-bottom:10px}
.stadium-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.stadium-info{}
.stadium-climate{}
.stadium-name{font-size:15px;font-weight:800;color:var(--white);margin-bottom:2px}
.stadium-loc{font-size:11px;color:var(--text-2);margin-bottom:4px}
.stadium-cap{font-size:10px;color:var(--text-3);font-family:var(--font-mono);display:flex;align-items:center;gap:4px}
.altitude-badge{
  display:inline-flex;align-items:center;gap:4px;
  padding:3px 10px;border-radius:10px;font-size:9.5px;
  font-weight:700;letter-spacing:.3px;margin-top:6px;
  background:var(--yellow);color:#1a1a00;
}
.altitude-badge.warn{
  background:var(--red-dim);border:1px solid rgba(255,68,102,.25);
  color:var(--red);
}
.weather-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.weather-item{
  background:var(--bg-surface);border:1px solid var(--border);
  border-radius:var(--radius-sm);padding:8px 10px;
  display:flex;flex-direction:column;gap:2px;
}
.weather-item .wi-icon{font-size:16px;line-height:1}
.weather-item .wi-val{font-size:16px;font-weight:700;color:var(--white);font-family:var(--font-mono)}
.weather-item .wi-label{font-size:8.5px;color:var(--text-3);text-transform:uppercase;letter-spacing:.6px}
.weather-desc{font-size:11px;color:var(--cyan);font-weight:600;margin-bottom:8px}
.weather-note{font-size:9px;color:#666;margin-top:4px;text-align:right;line-height:1.4}
.stadium-loading{text-align:center;padding:14px;font-size:11px;color:var(--text-4)}
@media (max-width: 480px){
  .stadium-grid{grid-template-columns:1fr}
  .weather-grid{grid-template-columns:1fr 1fr}
}

/* ── Placeholder sections ── */
.placeholder-section{
  background:var(--bg-card);border:1px dashed var(--border);
  border-radius:var(--radius);padding:20px 14px;
  margin-bottom:10px;text-align:center;
}
.placeholder-section .ph-icon{font-size:28px;margin-bottom:8px}
.placeholder-section .ph-title{font-size:12px;color:var(--text-3);font-weight:600}
.placeholder-section .ph-sub{font-size:10px;color:var(--text-4);margin-top:4px}

/* ── FOOTER ── */
.footer{
  padding:20px 16px 28px;text-align:center;
  border-top:1px solid var(--border);
  max-width:1400px;margin:0 auto;position:relative;z-index:1;
}
.footer-badge{
  display:inline-flex;align-items:center;gap:6px;
  background:var(--red-dim);border:1px solid rgba(255,68,102,.18);
  border-radius:20px;padding:5px 14px;font-size:10px;
  font-weight:700;color:var(--red);margin-bottom:8px;letter-spacing:.3px;
}
.footer-text{font-size:9px;color:var(--text-3);line-height:1.7}
.footer-text a{color:var(--cyan);text-decoration:none}

@media (max-width: 767px){
  #main{max-width:100%;padding:68px 12px 32px}
  .match-header{padding:16px 12px}
  .header-teams{font-size:18px}
  .header-flags{font-size:40px}
  .section{padding:14px 10px}
}
@media (min-width: 480px){
  .match-header{padding:24px 20px}
  .header-teams{font-size:22px}
}

/* ═══════════ ANIMATIONS: FLAG WAVE ═══════════ */
.flag-wave {
  display: inline-block;
  transform-origin: left center;
  animation: flagWave 2s ease-in-out infinite;
}
.header-flags .flag-wave:nth-child(1) { animation-delay: 0s; }
.header-flags .flag-wave:nth-child(2) { animation-delay: 0.18s; }
.header-flags .flag-wave:nth-child(3) { animation-delay: 0.36s; }

@keyframes flagWave {
  0%, 100% { transform: rotate(0deg) skewX(0deg); }
  15%  { transform: rotate(2.5deg) skewX(-2deg); }
  35%  { transform: rotate(-1.5deg) skewX(1.5deg); }
  55%  { transform: rotate(1.8deg) skewX(-1.2deg); }
  75%  { transform: rotate(-2deg) skewX(2deg); }
}

/* ═══════════ ANIMATIONS: VS RETRO ═══════════ */
.header-vs {
  display: inline-block;
  font-weight: 900;
  animation: vsPulse 1.5s ease-in-out infinite, vsGlow 3s step-end infinite;
}
@keyframes vsPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.3); }
}
@keyframes vsGlow {
  0%, 25%   { color: #00d4ff; text-shadow: 0 0 6px #00d4ff, 0 0 14px rgba(0,212,255,.6); }
  26%, 50%  { color: #00ff88; text-shadow: 0 0 6px #00ff88, 0 0 14px rgba(0,255,136,.6); }
  51%, 75%  { color: #ff4444; text-shadow: 0 0 6px #ff4444, 0 0 14px rgba(255,68,102,.6); }
  76%, 100% { color: #ffc400; text-shadow: 0 0 6px #ffc400, 0 0 14px rgba(255,196,0,.5); }
}
</style>
</head>
<body>

<!-- ═══════ TOP BAR ═══════ -->
<div id="topBar">
  <a href="/" class="back-btn">← Volver a todos los partidos</a>
</div>

<!-- ═══════ MAIN ═══════ -->
<main id="main">
  <div class="loading" id="loading">
    <div class="spinner"></div>
    <span>Cargando análisis…</span>
  </div>
</main>

<!-- ═══════ FOOTER ═══════ -->
<footer class="footer" id="footer" style="display:none">
  <div class="footer-badge">🔞 +18 · Juego responsable</div>
  <div class="footer-text">
    Sitio informativo. No ejecuta apuestas ni tiene afiliados con casas.<br>
    Cuotas via The Odds API · Motor flifli · Probabilidades sin margen.<br>
    ¿Problemas con el juego? <strong>+56 2 2510 3067</strong> ·
    <a href="https://www.senda.gob.cl" target="_blank" rel="noopener">senda.gob.cl</a>
  </div>
</footer>

<script>
/* ════════════════════════════════════════════════════
   PARTIDO — CLIENT ENGINE
   ════════════════════════════════════════════════════ */
const $  = (s,c) => (c||document).querySelector(s);
const $$ = (s,c) => [...(c||document).querySelectorAll(s)];

/* ── COUNTRY → FLAG ── */
const COUNTRY_FLAGS = {
  "afganistán":"🇦🇫","albania":"🇦🇱","alemania":"🇩🇪","andorra":"🇦🇩","angola":"🇦🇴",
  "arabia saudita":"🇸🇦","arabia saudí":"🇸🇦","argelia":"🇩🇿","argentina":"🇦🇷",
  "armenia":"🇦🇲","australia":"🇦🇺","austria":"🇦🇹","azerbaiyán":"🇦🇿",
  "bélgica":"🇧🇪","belice":"🇧🇿","bolivia":"🇧🇴","bosnia":"🇧🇦","brasil":"🇧🇷",
  "bulgaria":"🇧🇬","camerún":"🇨🇲","canadá":"🇨🇦","canada":"🇨🇦","catar":"🇶🇦",
  "chile":"🇨🇱","china":"🇨🇳","colombia":"🇨🇴","corea del sur":"🇰🇷",
  "costa rica":"🇨🇷","croacia":"🇭🇷","cuba":"🇨🇺","dinamarca":"🇩🇰","ecuador":"🇪🇨",
  "egipto":"🇪🇬","el salvador":"🇸🇻","emiratos árabes":"🇦🇪","eslovaquia":"🇸🇰",
  "eslovenia":"🇸🇮","españa":"🇪🇸","estados unidos":"🇺🇸","eeuu":"🇺🇸","usa":"🇺🇸",
  "francia":"🇫🇷","gales":"🏴","georgia":"🇬🇪","ghana":"🇬🇭","grecia":"🇬🇷",
  "guatemala":"🇬🇹","honduras":"🇭🇳","hungría":"🇭🇺","india":"🇮🇳","inglaterra":"🏴",
  "irán":"🇮🇷","iran":"🇮🇷","irak":"🇮🇶","irlanda":"🇮🇪","islandia":"🇮🇸",
  "israel":"🇮🇱","italia":"🇮🇹","jamaica":"🇯🇲","japón":"🇯🇵","japon":"🇯🇵",
  "marruecos":"🇲🇦","méxico":"🇲🇽","mexico":"🇲🇽","nigeria":"🇳🇬","noruega":"🇳🇴",
  "nueva zelanda":"🇳🇿","países bajos":"🇳🇱","paises bajos":"🇳🇱","holanda":"🇳🇱",
  "panamá":"🇵🇦","panama":"🇵🇦","paraguay":"🇵🇾","perú":"🇵🇪","peru":"🇵🇪",
  "polonia":"🇵🇱","portugal":"🇵🇹","reino unido":"🇬🇧","república checa":"🇨🇿",
  "rumania":"🇷🇴","rusia":"🇷🇺","senegal":"🇸🇳","serbia":"🇷🇸","sudáfrica":"🇿🇦",
  "suecia":"🇸🇪","suiza":"🇨🇭","túnez":"🇹🇳","turquía":"🇹🇷","ucrania":"🇺🇦",
  "uruguay":"🇺🇾","venezuela":"🇻🇪",
  "algeria":"🇩🇿","bosnia & herzegovina":"🇧🇦","bosnia and herzegovina":"🇧🇦",
  "cape verde":"🇨🇻","congo dr":"🇨🇩","côte d'ivoire":"🇨🇮","cote d'ivoire":"🇨🇮",
  "curaçao":"🇨🇼","curacao":"🇨🇼","czech republic":"🇨🇿","czechia":"🇨🇿",
  "dr congo":"🇨🇩","ivory coast":"🇨🇮","jordan":"🇯🇴","korea republic":"🇰🇷",
  "new zealand":"🇳🇿","norway":"🇳🇴","saudi arabia":"🇸🇦",
  "scotland":"🏴󠁧󠁢󠁳󠁣󠁴󠁿","south korea":"🇰🇷","tunisia":"🇹🇳","uzbekistan":"🇺🇿",
};

function flagFor(name) {
  if (!name) return '🏳️';
  const low = name.toLowerCase().trim();
  if (COUNTRY_FLAGS[low]) return COUNTRY_FLAGS[low];
  const flat = low.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (k.normalize('NFD').replace(/[\u0300-\u036f]/g,'') === flat) return v;
  }
  for (const [k, v] of Object.entries(COUNTRY_FLAGS)) {
    if (low.includes(k) || k.includes(low)) return v;
  }
  return '🏳️';
}

function esc(s) {
  if (!s) return '—';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function fmtNum(v, dec) {
  if (v == null || v === 0) return '—';
  return Number(v).toFixed(dec ?? 1);
}

function fmtOdds(v) {
  if (v == null || v === 0) return '—';
  return String(v);
}

function toSantiago(iso) {
  if (!iso) return null;
  return new Date(iso + (iso.endsWith('Z') || iso.includes('+') ? '' : ''));
}

function fmtShort(date) {
  if (!date) return '—';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', hour:'2-digit', minute:'2-digit', hour12:false,
  });
}

function fmtFullDate(date) {
  if (!date) return '';
  return date.toLocaleString('es-CL', {
    timeZone:'America/Santiago', weekday:'long', day:'numeric', month:'long',
  });
}

/* ═══════════ DATA ═══════════ */
async function loadPartido() {
  const slug = window.location.pathname.replace('/partido/', '');
  const resp = await fetch('/api/partido/' + slug);
  return resp.json();
}

/* ═══════════ RENDER ═══════════ */
function renderPage(data) {
  const p = data.partido;
  const date = toSantiago(p.comienza_en);
  const probs = p.probabilidades_no_vig || {};
  const hasProbs = probs.local != null && probs.visitante != null;
  const surebets = p.surebets || [];
  const valueBets = p.value_bets || [];
  const hasSurebet = surebets.length > 0;
  const hasEV = valueBets.length > 0;
  const casas = p.casas || [];
  const mejores = p.mejor_cuota || {};
  const overUnder = p.over_under || [];

  let h = '';

  // ═══ MATCH HEADER ═══
  h += '<div class="match-header">';
  h += '<div class="header-flags"><span class="flag-wave">' + flagFor(p.equipo_local) + '</span> <span class="flag-wave">' + flagFor(p.equipo_visitante) + '</span></div>';
  h += '<div class="header-teams">' + esc(p.equipo_local) + ' <span class="header-vs">vs</span> ' + esc(p.equipo_visitante) + '</div>';
  if (date) {
    h += '<div class="header-datetime">';
    h += '<span class="hdate">' + fmtFullDate(date) + '</span>';
    h += '<span class="htime">' + fmtShort(date) + ' Santiago</span>';
    h += '</div>';
  }
  if (hasSurebet || hasEV) {
    h += '<div class="header-badges">';
    if (hasSurebet) {
      const sb = surebets[0];
      h += '<span class="badge-h surebet">💎 Surebet +' + fmtNum(sb.retorno_porcentaje,2) + '%</span>';
    }
    if (hasEV) {
      const best = valueBets.reduce((a,b)=>(a.ev_porcentaje||0)>(b.ev_porcentaje||0)?a:b);
      h += '<span class="badge-h ev">📈 EV+ +' + fmtNum(best.ev_porcentaje,2) + '%</span>';
    }
    h += '</div>';
  }
  h += '</div>';

  // ═══ ANÁLISIS EXPERTO ═══
  if (p.resena_experta && p.resena_experta.trim()) {
    h += '<div class="section">';
    h += '<div class="section-title">🧠 Análisis experto</div>';
    h += '<div class="expert-box">';
    h += '<span class="ex-icon">📋 Reseña profesional</span>';
    h += '<div class="ex-text">' + p.resena_experta + '</div>';
    h += '</div></div>';
  }

  // ═══ CUOTAS POR CASA ═══
  if (casas.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">🏷️ Cuotas por casa</div>';
    h += '<div class="odds-wrap"><table class="odds-table"><thead><tr>';
    h += '<th>Casa</th><th class="num">1</th><th class="num">X</th><th class="num">2</th>';
    h += '</tr></thead><tbody>';

    let bL=0,bE=0,bV=0;
    casas.forEach(c => {
      if ((c.local||0)>bL) bL=c.local||0;
      if ((c.empate||0)>bE) bE=c.empate||0;
      if ((c.visitante||0)>bV) bV=c.visitante||0;
    });

    casas.forEach(c => {
      h += '<tr>';
      h += '<td class="casa-name">' + esc(c.nombre) + '</td>';
      h += '<td class="num' + (c.local===bL && bL>0?' best':'') + '">' + fmtOdds(c.local) + '</td>';
      h += '<td class="num' + (c.empate===bE && bE>0?' best':'') + '">' + fmtOdds(c.empate) + '</td>';
      h += '<td class="num' + (c.visitante===bV && bV>0?' best':'') + '">' + fmtOdds(c.visitante) + '</td>';
      h += '</tr>';
    });
    h += '</tbody></table></div></div>';
  }

  // ═══ PROBABILIDADES REALES ═══
  if (hasProbs) {
    h += '<div class="section">';
    h += '<div class="section-title">📊 Probabilidad real (sin margen)</div>';
    const outcomes = [
      {label:esc(p.equipo_local), prob:probs.local, cls:'local-bar', odds:p.cuotas_promedio?.local},
    ];
    if (probs.empate != null) {
      outcomes.push({label:'Empate', prob:probs.empate, cls:'draw-bar', odds:p.cuotas_promedio?.empate});
    }
    outcomes.push({label:esc(p.equipo_visitante), prob:probs.visitante, cls:'away-bar', odds:p.cuotas_promedio?.visitante});

    outcomes.forEach(o => {
      if (o.prob == null) return;
      h += '<div class="prob-row">';
      h += '<span class="prob-label">' + o.label + '</span>';
      h += '<div class="prob-track"><div class="prob-bar ' + o.cls + '" style="width:' + o.prob + '%">' + (o.prob > 16 ? o.prob + '%' : '') + '</div></div>';
      h += '<span class="prob-pct">' + o.prob + '%<span class="prob-odds">' + (o.odds ? 'cuota ' + o.odds : '') + '</span></span>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ MEJOR CUOTA DISPONIBLE ═══
  if (mejores.local?.valor || mejores.empate?.valor || mejores.visitante?.valor) {
    h += '<div class="section">';
    h += '<div class="section-title">🏆 Mejor cuota disponible</div>';
    h += '<div class="best-row">';
    [
      {key:'local', label:esc(p.equipo_local), d:mejores.local},
      {key:'empate', label:'Empate', d:mejores.empate},
      {key:'visitante', label:esc(p.equipo_visitante), d:mejores.visitante},
    ].forEach(o => {
      if (!o.d?.valor) return;
      h += '<div class="best-chip">';
      h += '<div class="chip-label">' + o.label + '</div>';
      h += '<div class="chip-val">' + o.d.valor + '</div>';
      h += '<div class="chip-casa">🏠 ' + esc(o.d.casa || '—') + '</div>';
      h += '</div>';
    });
    h += '</div></div>';
  }

  // ═══ OVER/UNDER ═══
  if (overUnder && overUnder.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">⚽ Goles (Over/Under)</div>';
    h += '<div class="ou-row">';
    overUnder.slice(0,6).forEach(ou => {
      (ou.mercados||[]).forEach(m => {
        h += '<div class="ou-chip"><span class="oul">' + esc(ou.casa) + ' ' + m.nombre + ' ' + m.punto + '</span><span class="ouv">' + m.cuota + '</span></div>';
      });
    });
    h += '</div></div>';
  }

  // ═══ VALUE BETS ═══
  if (valueBets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">📈 Oportunidades de valor (EV+)</div>';
    valueBets.forEach(vb => {
      h += '<div class="value-alert">';
      h += '📈 <strong>' + (vb.resultado||'').toUpperCase() + '</strong> @ ' + vb.cuota + ' — EV <strong>+' + fmtNum(vb.ev_porcentaje,2) + '%</strong>';
      h += '<div class="vsub">Prob. real ' + fmtNum(vb.probabilidad_real,1) + '% · Kelly 25%: $' + (vb.stake_kelly||0).toLocaleString('es-CL') + ' · Ganancia est. $' + (vb.ganancia_esperada||0).toLocaleString('es-CL') + '</div>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ SUREBETS ═══
  if (surebets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">💎 Surebets detectadas</div>';
    surebets.forEach(sb => {
      h += '<div class="surebet-alert">';
      h += '💎 <strong>Surebet:</strong> Retorno <strong>+' + fmtNum(sb.retorno_porcentaje,2) + '%</strong>';
      h += '<div class="ssub">Margen ' + fmtNum(sb.margen,4) + ' · $10.000 → $' + (10000+(sb.retorno_estimado||0)).toLocaleString('es-CL') + ' · Casas: ' + (sb.casas_usadas||[]).join(', ') + '</div>';
      h += '</div>';
    });
    h += '</div>';
  }

  // ═══ KELLY STAKING ═══
  if (valueBets.length > 0) {
    h += '<div class="section">';
    h += '<div class="section-title">💰 Kelly Staking (fracción 25%)</div>';
    h += '<div class="kelly-wrap"><table class="kelly-table"><thead><tr>';
    h += '<th>Resultado</th><th class="num">Cuota</th><th class="num">EV%</th><th class="num">Prob. Real</th><th class="num">Stake ($)</th><th class="num">Ganancia Est.</th>';
    h += '</tr></thead><tbody>';
    valueBets.forEach(vb => {
      h += '<tr>';
      h += '<td>' + (vb.resultado||'').toUpperCase() + '</td>';
      h += '<td class="num">' + vb.cuota + '</td>';
      h += '<td class="num" style="color:var(--cyan)">+' + fmtNum(vb.ev_porcentaje,2) + '%</td>';
      h += '<td class="num">' + fmtNum(vb.probabilidad_real,1) + '%</td>';
      h += '<td class="num stake">$' + (vb.stake_kelly||0).toLocaleString('es-CL') + '</td>';
      h += '<td class="num">$' + (vb.ganancia_esperada||0).toLocaleString('es-CL') + '</td>';
      h += '</tr>';
    });
    h += '</tbody></table></div></div>';
  }

  // ═══ ESTADIO + CLIMA ═══
  const sc = p.estadio_clima;
  if (sc && sc.estadio) {
    h += '<div class="section">';
    h += '<div class="section-title">🏟️ Estadio · Clima · Altura</div>';

    h += '<div class="stadium-grid">';

    // ── Columna izquierda: info del estadio ──
    h += '<div class="stadium-info">';
    h += '<div class="stadium-name">🏟️ ' + esc(sc.estadio) + '</div>';
    h += '<div class="stadium-loc">📍 ' + esc(sc.ciudad) + ', ' + esc(sc.pais) + '</div>';
    if (sc.capacidad) {
      h += '<div class="stadium-cap">🪑 ' + Number(sc.capacidad).toLocaleString('es-CL') + ' espectadores</div>';
    }
    if (sc.altitud_m != null) {
      const alt = Number(sc.altitud_m);
      const isHigh = alt > 1000;
      h += '<div class="altitude-badge' + (isHigh ? ' warn' : '') + '">';
      h += (isHigh ? '⚠️ ' : '⛰️ ') + 'Altitud: ' + alt.toLocaleString('es-CL') + ' m';
      if (isHigh) h += ' — afecta el rendimiento físico';
      h += '</div>';
    }
    h += '</div>';

    // ── Columna derecha: clima ──
    h += '<div class="stadium-climate">';
    if (sc.descripcion) {
      h += '<div class="weather-desc">' + esc(sc.descripcion) + '</div>';
    } else {
      h += '<div class="weather-desc" style="color:var(--text-4)">Clima no disponible</div>';
    }
    h += '<div class="weather-grid">';

    const wItems = [
      {icon:'🌡️', val:sc.temp, unit:'°C', label:'Temperatura'},
      {icon:'🥵', val:sc.sensacion, unit:'°C', label:'Sensación'},
      {icon:'💧', val:sc.humedad, unit:'%', label:'Humedad'},
      {icon:'💨', val:sc.viento, unit:' km/h', label:'Viento'},
    ];

    wItems.forEach(w => {
      h += '<div class="weather-item">';
      h += '<span class="wi-icon">' + w.icon + '</span>';
      h += '<span class="wi-val">' + (w.val != null ? w.val + w.unit : '—') + '</span>';
      h += '<span class="wi-label">' + w.label + '</span>';
      h += '</div>';
    });

    h += '</div>';         // close weather-grid
    h += '<div class="weather-note">Condiciones actuales &middot; Horario del partido: ' + fmtShort(date) + ' Santiago</div>';
    h += '</div>';         // close stadium-climate
    h += '</div>';         // close stadium-grid
    h += '</div>';         // close section
  } else {
    h += '<div class="section">';
    h += '<div class="section-title">🏟️ Estadio · Clima · Altura</div>';
    h += '<div class="stadium-loading">Cargando datos del estadio...</div>';
    h += '</div>';
  }

  // ═══ PLACEHOLDER: PLANTEL ═══
  h += '<div class="placeholder-section">';
  h += '<div class="ph-icon">👥</div>';
  h += '<div class="ph-title">Plantel · Forma reciente</div>';
  h += '<div class="ph-sub">Próximamente — convocados, lesiones, últimos 5 partidos</div>';
  h += '</div>';

  // ═══ PLACEHOLDER: H2H ═══
  h += '<div class="placeholder-section">';
  h += '<div class="ph-icon">📜</div>';
  h += '<div class="ph-title">Head-to-head · Historial</div>';
  h += '<div class="ph-sub">Próximamente — enfrentamientos previos entre ambos equipos</div>';
  h += '</div>';

  return h;
}

/* ═══════════ INIT ═══════════ */
(async () => {
  const main = $('#main');
  const loading = $('#loading');
  const footer = $('#footer');

  try {
    const data = await loadPartido();
    if (!data.ok) {
      if (loading) loading.remove();
      main.innerHTML = '<div class="error-state"><p>⚠️ ' + esc(data.error || 'Error al cargar el partido') + '</p></div>';
      if (footer) footer.style.display = '';
      return;
    }

    const html = renderPage(data);
    if (loading) loading.style.display = 'none';
    main.innerHTML = html;
    if (footer) footer.style.display = '';

    // Update page title
    const p = data.partido;
    document.title = p.equipo_local + ' vs ' + p.equipo_visitante + ' — Mundial 2026';

  } catch (e) {
    if (loading) loading.remove();
    main.innerHTML = '<div class="error-state"><p>🔌 Error de conexión: ' + esc(e.message) + '</p></div>';
    if (footer) footer.style.display = '';
  }
})();
</script>

</body>
</html>
</file>

<file path="main.py">
import os
import sys
import json
import re
import unicodedata
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))

_local_env = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(_local_env, override=False)

from engine.nlp_parser import analizar_prompt
from engine.odds_analyzer import buscar_partidos, analizar_partido
from engine.surebet import detectar_surebets, calcular_valor_esperado
from engine.db_manager import (
    init_db, guardar_consulta, obtener_historial, obtener_consulta_por_id,
    obtener_stats_globales, obtener_predicciones_recientes,
)
from engine.goals_model import calcular_modelo_goles, generar_distribucion_goles
from engine.professional_analyst import generar_analisis_profesional
from engine.scheduler import (
    iniciar_scheduler, detener_scheduler, estado_scheduler,
    ejecutar_predicciones_ahora, ejecutar_resultados_ahora,
)
from engine.team_info import obtener_info_equipo, obtener_clima
from engine.db_manager import obtener_forma_equipo
from engine.hermes_chat import responder_chat
from engine.content_agent import generar_resena_cacheada
from engine.match_data_agent import get_stadium_weather

_key = os.getenv("ODDS_API_KEY_PRIMARY")
if _key:
    print(f"API key activa: {_key[:8]}...")
else:
    print("ADVERTENCIA: ODDS_API_KEY_PRIMARY no configurada — modo demo")

_app_state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    iniciar_scheduler(_app_state)
    yield
    detener_scheduler()


app = FastAPI(title="Hermes Betting Intelligence", lifespan=lifespan)


# ── Slug helpers ─────────────────────────────────────────────────────────────

def _slugify(text: str) -> str:
    """Normaliza texto a slug: minúsculas, sin tildes, guiones por espacios."""
    if not text:
        return ''
    text = text.lower().strip()
    text = unicodedata.normalize('NFD', text)
    text = text.encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')


def _partido_slug(partido: dict) -> str:
    """Genera el slug esperado para un partido: local-vs-visitante."""
    local = _slugify(partido.get('home_team', ''))
    visita = _slugify(partido.get('away_team', ''))
    return f"{local}-vs-{visita}"


_static = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(_static):
    app.mount("/static", StaticFiles(directory=_static), name="static")


# ── Demo data ─────────────────────────────────────────────────────────────────

def _demo_data(equipos, deporte):
    demos = {
        "soccer": [
            {"id": "demo_1", "sport_key": "soccer_epl", "sport_title": "Premier League",
             "home_team": "Real Madrid", "away_team": "FC Barcelona",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Real Madrid", "price": 2.45},
                         {"name": "Draw", "price": 3.50},
                         {"name": "FC Barcelona", "price": 2.90}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.85, "point": 2.5},
                         {"name": "Under", "price": 1.95, "point": 2.5}]}]},
                 {"title": "Bet365", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Real Madrid", "price": 2.50},
                         {"name": "Draw", "price": 3.40},
                         {"name": "FC Barcelona", "price": 2.85}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.88, "point": 2.5},
                         {"name": "Under", "price": 1.92, "point": 2.5}]}]},
             ]},
            {"id": "demo_2", "sport_key": "soccer_chile_campeonato", "sport_title": "Campeonato Chileno",
             "home_team": "Colo-Colo", "away_team": "Universidad de Chile",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.10},
                         {"name": "Draw", "price": 3.30},
                         {"name": "Universidad de Chile", "price": 3.60}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 2.05, "point": 2.5},
                         {"name": "Under", "price": 1.75, "point": 2.5}]}]},
                 {"title": "Betway", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.15},
                         {"name": "Draw", "price": 3.25},
                         {"name": "Universidad de Chile", "price": 3.55}]}]},
                 {"title": "Unibet", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.12},
                         {"name": "Draw", "price": 3.35},
                         {"name": "Universidad de Chile", "price": 3.50}]}]},
             ]},
        ],
        "tennis": [
            {"id": "demo_t1", "sport_key": "tennis_atp", "sport_title": "ATP Tour",
             "home_team": "Carlos Alcaraz", "away_team": "Jannik Sinner",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Carlos Alcaraz", "price": 1.85},
                         {"name": "Jannik Sinner", "price": 1.95}]}]}]},
        ],
        "basketball": [
            {"id": "demo_b1", "sport_key": "basketball_nba", "sport_title": "NBA",
             "home_team": "Los Angeles Lakers", "away_team": "Boston Celtics",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Los Angeles Lakers", "price": 2.20},
                         {"name": "Boston Celtics", "price": 1.70}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.90, "point": 220.5},
                         {"name": "Under", "price": 1.90, "point": 220.5}]}]}]},
        ],
    }
    data = demos.get(deporte, demos["soccer"])
    if equipos:
        filtrado = [p for p in data
                    if any(e.lower() in (p["home_team"] + p["away_team"]).lower()
                           for e in equipos)]
        return filtrado if filtrado else data
    return data


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return FileResponse("templates/index.html")


# ── Partido individual: página completa con análisis ──────────────────────────

@app.get("/partido/{slug}", response_class=HTMLResponse)
async def partido_detalle(request: Request, slug: str):
    """Busca el partido por slug (local-vs-visitante), ejecuta todo el
    pipeline de análisis y renderiza templates/partido.html."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        raise HTTPException(503, f"API no disponible: {error}")

    # Buscar partido por slug
    encontrado = None
    for p in partidos:
        if _partido_slug(p) == slug:
            encontrado = p
            break

    if not encontrado:
        raise HTTPException(404, f"Partido no encontrado: {slug}")

    analizado = analizar_partido(encontrado)
    surebets = detectar_surebets(analizado)
    value_bets = calcular_valor_esperado(analizado)
    analizado["value_bets"] = value_bets
    resena = generar_resena_cacheada(analizado)

    # ── Armar datos para el template ──
    tz = ZoneInfo("America/Santiago")
    commence_str = analizado.get("comienza_en", "")
    try:
        commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
        if commence_utc.tzinfo is None:
            commence_utc = commence_utc.replace(tzinfo=ZoneInfo("UTC"))
    except (ValueError, TypeError):
        commence_utc = None

    fecha_santiago = ""
    hora_santiago = ""
    if commence_utc:
        stgo = commence_utc.astimezone(tz)
        fecha_santiago = stgo.strftime("%A %d de %B").capitalize()
        hora_santiago = stgo.strftime("%H:%M")

    probs = analizado.get("probabilidades_no_vig", {})
    mejores = analizado.get("mejor_cuota", {})
    casas = analizado.get("casas", [])

    # Badge flags
    has_surebet = len(surebets) > 0
    has_ev = len(value_bets) > 0

    # Calcular best odds por casa
    over_under = analizado.get("over_under", [])

    # ── Construir HTML simple sin Jinja2 (mismo enfoque que index.html) ──
    return FileResponse("templates/partido.html")


# ── API: datos completos de un partido ────────────────────────────────────────

@app.get("/api/partido/{slug}")
async def api_partido_detalle(slug: str):
    """Retorna JSON con análisis completo de un partido por slug."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        return JSONResponse({"ok": False, "error": error}, status_code=503)

    encontrado = None
    for p in partidos:
        if _partido_slug(p) == slug:
            encontrado = p
            break

    if not encontrado:
        raise HTTPException(404, f"Partido no encontrado: {slug}")

    analizado = analizar_partido(encontrado)
    surebets = detectar_surebets(analizado)
    value_bets = calcular_valor_esperado(analizado)
    analizado["value_bets"] = value_bets
    resena = generar_resena_cacheada(analizado)

    # ── Estadio + clima ──
    estadio_clima = get_stadium_weather(
        analizado["equipo_local"], analizado["equipo_visitante"]
    )

    return JSONResponse({
        "ok": True,
        "partido": {
            "id": analizado.get("id"),
            "liga": analizado.get("liga"),
            "equipo_local": analizado["equipo_local"],
            "equipo_visitante": analizado["equipo_visitante"],
            "comienza_en": analizado["comienza_en"],
            "cuotas_promedio": analizado["cuotas_promedio"],
            "probabilidades_no_vig": analizado["probabilidades_no_vig"],
            "mejor_cuota": {
                "local": analizado["mejor_cuota"].get("local"),
                "empate": analizado["mejor_cuota"].get("empate"),
                "visitante": analizado["mejor_cuota"].get("visitante"),
            },
            "casas": analizado["casas"],
            "over_under": analizado.get("over_under", []),
            "surebet_margen": analizado.get("surebet_margen"),
            "surebets": surebets,
            "value_bets": value_bets,
            "resena_experta": resena,
            "estadio_clima": estadio_clima,
        },
        "actualizado": datetime.now().isoformat(),
    })


# ── Mundial 2026: partidos del día con análisis completo ─────────────────────

@app.get("/api/mundial/hoy")
async def mundial_hoy(dia: str = Query(default="hoy", description="Día a consultar: 'hoy' o 'manana'")):
    """Retorna los partidos del Mundial del día con análisis completo:
    cuotas promedio, probabilidades no-vig, mejor cuota por casa,
    surebets, value bets (EV+), y over/under.
    Parámetro 'dia': 'hoy' (default) o 'manana'."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        return JSONResponse({
            "ok": False,
            "error": error,
            "partidos": [],
            "actualizado": datetime.now().isoformat(),
        })

    # ── Determinar fecha target en zona Santiago ──
    tz = ZoneInfo("America/Santiago")
    ahora_santiago = datetime.now(tz).date()
    if dia == "manana":
        target_date = ahora_santiago + timedelta(days=1)
    else:
        target_date = ahora_santiago

    resultados = []
    for p in partidos:
        commence_str = p.get("commence_time", "")
        if not commence_str:
            continue

        # ── Convertir commence_time (UTC) a fecha Santiago ──
        try:
            commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
            if commence_utc.tzinfo is None:
                commence_utc = commence_utc.replace(tzinfo=ZoneInfo("UTC"))
        except (ValueError, TypeError):
            continue
        commence_santiago = commence_utc.astimezone(tz).date()

        if commence_santiago < ahora_santiago:
            continue

        analizado = analizar_partido(p)
        surebets = detectar_surebets(analizado)
        value_bets = calcular_valor_esperado(analizado)
        analizado["value_bets"] = value_bets  # para que content_agent los vea

        resultados.append({
            "id": analizado.get("id"),
            "liga": analizado.get("liga"),
            "equipo_local": analizado["equipo_local"],
            "equipo_visitante": analizado["equipo_visitante"],
            "comienza_en": analizado["comienza_en"],
            "cuotas_promedio": analizado["cuotas_promedio"],
            "probabilidades_no_vig": analizado["probabilidades_no_vig"],
            "mejor_cuota": {
                "local": analizado["mejor_cuota"].get("local"),
                "empate": analizado["mejor_cuota"].get("empate"),
                "visitante": analizado["mejor_cuota"].get("visitante"),
            },
            "casas": analizado["casas"],
            "over_under": analizado.get("over_under", []),
            "surebet_margen": analizado.get("surebet_margen"),
            "surebets": surebets,
            "value_bets": value_bets,
            "resena_experta": generar_resena_cacheada(analizado),
        })

    return JSONResponse({
        "ok": True,
        "total": len(resultados),
        "partidos": resultados,
        "actualizado": datetime.now().isoformat(),
    })


@app.post("/api/consultar")
async def consultar(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "").strip()
    if not prompt:
        raise HTTPException(400, "Prompt vacío")

    # ── Detección de intención: ¿pregunta conversacional o consulta de partido? ──
    chat_resp = responder_chat(prompt)
    if chat_resp:
        guardar_consulta(prompt, "chat", [], chat_resp)
        return JSONResponse(chat_resp)

    analisis = analizar_prompt(prompt)
    deporte = analisis["deporte"]
    equipos = analisis["equipos"]

    partidos, error = buscar_partidos(equipos, deporte)
    es_demo = False
    if error == "demo":
        es_demo = True
        partidos = _demo_data(equipos, deporte)
        error = None
    if error and not es_demo:
        return JSONResponse({"error": error, "analisis": analisis})

    es_soccer = deporte == "soccer"

    resultados = []
    _clima_cache: dict = {}  # coords → clima (una llamada por ubicación única)

    for p in partidos[:5]:
        analizado = analizar_partido(p)
        surebets = detectar_surebets(analizado)
        value_bets = calcular_valor_esperado(analizado)

        # Modelo de goles solo tiene sentido en fútbol
        if es_soccer:
            modelo = calcular_modelo_goles(analizado)
            dist = generar_distribucion_goles(modelo["lambda_local"], modelo["lambda_visitante"])
            modelo_completo = {**modelo, "distribucion": dist}
        else:
            modelo_completo = None

        analisis_pro = generar_analisis_profesional(analizado, modelo_completo or {}, value_bets, surebets)

        # ── Enriquecimiento contextual ──────────────────────────────────────
        home_raw = p.get("home_team", "")
        away_raw = p.get("away_team", "")

        info_local = obtener_info_equipo(home_raw)
        info_visit = obtener_info_equipo(away_raw)

        # Clima: usar coordenadas del equipo local (estadio local)
        clima = None
        if info_local and "lat" in info_local:
            ckey = f"{info_local['lat']},{info_local['lon']}"
            if ckey not in _clima_cache:
                _clima_cache[ckey] = obtener_clima(info_local["lat"], info_local["lon"])
            clima = _clima_cache[ckey]

        forma_local = obtener_forma_equipo(home_raw, limite=5)
        forma_visit = obtener_forma_equipo(away_raw, limite=5)

        enriquecimiento = {
            "info_local": info_local,
            "info_visitante": info_visit,
            "clima": clima,
            "forma_local": forma_local,
            "forma_visitante": forma_visit,
        }

        resultados.append({
            "partido": analizado,
            "surebets": surebets,
            "value_bets": value_bets,
            "modelo_goles": modelo_completo,
            "analisis_profesional": analisis_pro,
            "enriquecimiento": enriquecimiento,
        })

    respuesta = {
        "analisis": analisis,
        "total_partidos": len(partidos),
        "resultados": resultados,
        "fuente": "TheOddsAPI v4 [MODO DEMO]" if es_demo else "TheOddsAPI v4",
    }

    guardar_consulta(prompt, deporte, equipos, respuesta)
    return JSONResponse(respuesta)


@app.get("/api/historial")
async def historial():
    return JSONResponse(obtener_historial())


@app.get("/api/consulta/{consulta_id}")
async def consulta_detalle(consulta_id: int):
    data = obtener_consulta_por_id(consulta_id)
    if not data:
        raise HTTPException(404, "No encontrada")
    return JSONResponse(data)


@app.get("/api/stats")
async def stats():
    return JSONResponse(obtener_stats_globales())


@app.get("/api/predicciones")
async def predicciones(limite: int = 30):
    return JSONResponse(obtener_predicciones_recientes(limite))


@app.get("/api/scheduler/status")
async def scheduler_status():
    return JSONResponse(estado_scheduler())


@app.post("/api/scheduler/predicciones")
async def trigger_predicciones():
    result = ejecutar_predicciones_ahora(_app_state)
    return JSONResponse(result)


@app.post("/api/scheduler/resultados")
async def trigger_resultados():
    result = ejecutar_resultados_ahora(_app_state)
    return JSONResponse(result)


@app.get("/api/health")
async def health():
    return JSONResponse({
        "status": "ok",
        "api_key": bool(os.getenv("ODDS_API_KEY_PRIMARY")),
        "anthropic_key": bool(os.getenv("ANTHROPIC_API_KEY")),
        "scheduler": estado_scheduler().get("activo", False),
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)


# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD TÁCTICO — HUD estilo videojuego militar/FIFA
# ═══════════════════════════════════════════════════════════════════════════════

# ── Datos estáticos del bracket (48 equipos, 16 grupos A-P) ───────────────────
# Placeholder hasta el sorteo oficial. Organizado por confederación/ranking.

BRACKET_GRUPOS = [
    {"grupo": "A", "equipos": ["Mexico", "Netherlands", "Senegal"]},
    {"grupo": "B", "equipos": ["Canada", "Denmark", "Iran"]},
    {"grupo": "C", "equipos": ["USA", "Germany", "Japan"]},
    {"grupo": "D", "equipos": ["Argentina", "Portugal", "Morocco"]},
    {"grupo": "E", "equipos": ["Brazil", "Croatia", "South Korea"]},
    {"grupo": "F", "equipos": ["England", "Uruguay", "Nigeria"]},
    {"grupo": "G", "equipos": ["France", "Colombia", "Saudi Arabia"]},
    {"grupo": "H", "equipos": ["Spain", "Ecuador", "Australia"]},
    {"grupo": "I", "equipos": ["Italy", "Chile", "Egypt"]},
    {"grupo": "J", "equipos": ["Belgium", "Switzerland", "Tunisia"]},
    {"grupo": "K", "equipos": ["Austria", "Serbia", "Cameroon"]},
    {"grupo": "L", "equipos": ["Scotland", "Poland", "Algeria"]},
    {"grupo": "M", "equipos": ["Sweden", "Peru", "Ivory Coast"]},
    {"grupo": "N", "equipos": ["Turkey", "Ukraine", "Costa Rica"]},
    {"grupo": "O", "equipos": ["Hungary", "Paraguay", "New Zealand"]},
    {"grupo": "P", "equipos": ["Norway", "Greece", "DR Congo"]},
]

# ── Equipos por continente para el panel de rendimiento ───────────────────────

CONTINENTE_MAP = {
    "Mexico": "north_america", "Canada": "north_america", "USA": "north_america",
    "Costa Rica": "north_america",
    "Argentina": "south_america", "Brazil": "south_america", "Uruguay": "south_america",
    "Colombia": "south_america", "Ecuador": "south_america", "Chile": "south_america",
    "Peru": "south_america", "Paraguay": "south_america",
    "Netherlands": "europe", "Denmark": "europe", "Germany": "europe",
    "Portugal": "europe", "Croatia": "europe", "England": "europe",
    "France": "europe", "Spain": "europe", "Italy": "europe",
    "Belgium": "europe", "Switzerland": "europe", "Austria": "europe",
    "Serbia": "europe", "Scotland": "europe", "Poland": "europe",
    "Sweden": "europe", "Turkey": "europe", "Ukraine": "europe",
    "Hungary": "europe", "Norway": "europe", "Greece": "europe",
    "Senegal": "africa", "Iran": "asia", "Japan": "asia",
    "Morocco": "africa", "South Korea": "asia", "Nigeria": "africa",
    "Saudi Arabia": "asia", "Australia": "asia", "Egypt": "africa",
    "Tunisia": "africa", "Cameroon": "africa", "Algeria": "africa",
    "Ivory Coast": "africa", "New Zealand": "oceania", "DR Congo": "africa",
}

CONTINENT_COLORS = {
    "north_america": "#00d4ff", "south_america": "#00ff88",
    "europe": "#ffc400", "africa": "#ff4444",
    "asia": "#ff8c00", "oceania": "#a855f7",
}

CONTINENT_NAMES_ES = {
    "north_america": "Norteamérica", "south_america": "Sudamérica",
    "europe": "Europa", "africa": "África",
    "asia": "Asia", "oceania": "Oceanía",
}


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Página del dashboard táctico HUD."""
    return FileResponse("templates/dashboard.html")


@app.get("/api/dashboard")
async def api_dashboard():
    """Retorna datos agregados para el dashboard táctico:
    bracket, estadios con clima en vivo, y equipos."""
    from engine.match_data_agent import ESTADIOS_WC2026, obtener_clima

    # ── Estadios con clima en vivo ──
    stadiums = []
    for nombre, info in ESTADIOS_WC2026.items():
        clima = obtener_clima(info["lat"], info["lon"])
        stadiums.append({
            "nombre": nombre,
            "ciudad": info["ciudad"],
            "pais": info["pais"],
            "capacidad": info["capacidad"],
            "altitud_m": info["altitud_m"],
            "clima": clima,
        })

    return JSONResponse({
        "ok": True,
        "bracket": BRACKET_GRUPOS,
        "stadiums": stadiums,
        "continente_map": CONTINENTE_MAP,
        "continente_colors": CONTINENT_COLORS,
        "continente_names": CONTINENT_NAMES_ES,
    })
</file>

<file path="requirements.txt">
fastapi==0.115.0
uvicorn[standard]==0.30.0
requests==2.32.0
python-dotenv==1.0.1
jinja2==3.1.4
</file>

<file path="run.sh">
#!/bin/bash
# Usa .env local del dashboard — key activa con 500 créditos
cd /root/flifli/dashboard
unset ODDS_API_KEY_SECONDARY ODDS_API_KEY_TERTIARY ODDS_API_KEY_QUATERNARY
export ODDS_API_KEY_PRIMARY="7855d68bf03dd0abbb32bc0c9a201839"
exec python3 -u main.py
</file>

<file path="start.sh">
#!/bin/bash
cd /root/dashboard
source /root/.hermes/skills 2>/dev/null || true
exec python3 main.py
</file>

<file path="text_SofaScore_Betfair_sports_betting_dashboard_UI_design_patterns_compact_match_cards_20260609_021201.json">
[
  {
    "title": "betting sport mobile ui design by Roohi Koohi on Dribbble",
    "href": "https://dribbble.com/shots/26325938-betting-sport-mobile-ui-design",
    "body": "Designers should prioritize mobile-first design, with fast-loading clean UI, minimal UI cards, and dashboard components to track bets, bonuses, and user stats. The design should align with industry trends, using figma for prototyping, and incorporating illustration design or 3-D elements to enhance the immersive betting experience."
  },
  {
    "title": "Sport Betting UI Templates - ThemeForest",
    "href": "https://themeforest.net/category/ui-templates?term=sport+betting",
    "body": "Online Sport s Betting Figma Template Premium Design Quality Game e Sport s with Tournaments"
  },
  {
    "title": "AI Sports Betting Dashboard - Behance",
    "href": "https://www.behance.net/gallery/229940291/AI-Sports-Betting-Dashboard",
    "body": "AI Sports Betting Dashboard This sports betting dashboard offers an immersive and interactive experience, combining live match data, prediction tools, league tracking, and user progress. With a dark-themed modern UI, it caters to both casual and competitive users, providing real-time insights, tutorials, and engaging features to enhance decision-making and increase user retention."
  },
  {
    "title": "GitHub - snorkle0/betting-dashboard: A responsive, interactive betting ...",
    "href": "https://github.com/snorkle0/betting-dashboard",
    "body": "A responsive, interactive betting dashboard built with React 19, TypeScript, Material UI v7, TanStack Router/Query, and Redux Toolkit. Features include a responsive grid, interactive betting cards, adding random bets via a mocked API (MSW), and robust error/empty state handling."
  },
  {
    "title": "Betfair Sports Betting Interface - Pinterest",
    "href": "https://www.pinterest.com/ideas/betfair-sports-betting-interface/910861764324/",
    "body": "Find and save ideas about betfair sports betting interface on Pinterest."
  },
  {
    "title": "Betting App UI Design - The Unit",
    "href": "https://theunit.dev/services/product-design/sports-betting/ui-ux/",
    "body": "As a software development company, The Unit brings extensive experience in product design and development for sports betting apps. We have delivered custom UI solutions for top-tier sportsbooks, creating designs that scale across markets while maintaining clarity and user satisfaction. From data-rich dashboards to personalised betting feeds, our work combines creative thinking with structured ..."
  },
  {
    "title": "Dashboard Design Patterns",
    "href": "https://dashboarddesignpatterns.github.io/",
    "body": "Why Design Patterns? » Download Pattern Cheatsheet (compact version) » Download Pattern Cheatsheet (slim version) There are many high-level guidelines on dashboard design, including advice about visual perception, reducing information load, the use of interaction, and visualization literacy."
  },
  {
    "title": "Sports Betting App UI Kit, an UI Kit Template by Betush",
    "href": "https://creativemarket.com/betush/6627161-Sports-Betting-App-UI-Kit",
    "body": "Sports Betting App UI Kit is designed with modern design trends. Modifying the template is quite simple. We continue to add new things to make our template more beautiful and strong every"
  }
]
</file>

</files>
````

## File: dashboard/requirements.txt
````
fastapi==0.115.0
uvicorn[standard]==0.30.0
requests==2.32.0
python-dotenv==1.0.1
jinja2==3.1.4
````

## File: dashboard/run.sh
````bash
#!/bin/bash
# Usa .env local del dashboard — key activa con 500 créditos
cd /root/flifli/dashboard
unset ODDS_API_KEY_SECONDARY ODDS_API_KEY_TERTIARY ODDS_API_KEY_QUATERNARY
export ODDS_API_KEY_PRIMARY="7855d68bf03dd0abbb32bc0c9a201839"
exec python3 -u main.py
````

## File: dashboard/start.sh
````bash
#!/bin/bash
cd /root/dashboard
source /root/.hermes/skills 2>/dev/null || true
exec python3 main.py
````

## File: dashboard/text_SofaScore_Betfair_sports_betting_dashboard_UI_design_patterns_compact_match_cards_20260609_021201.json
````json
[
  {
    "title": "betting sport mobile ui design by Roohi Koohi on Dribbble",
    "href": "https://dribbble.com/shots/26325938-betting-sport-mobile-ui-design",
    "body": "Designers should prioritize mobile-first design, with fast-loading clean UI, minimal UI cards, and dashboard components to track bets, bonuses, and user stats. The design should align with industry trends, using figma for prototyping, and incorporating illustration design or 3-D elements to enhance the immersive betting experience."
  },
  {
    "title": "Sport Betting UI Templates - ThemeForest",
    "href": "https://themeforest.net/category/ui-templates?term=sport+betting",
    "body": "Online Sport s Betting Figma Template Premium Design Quality Game e Sport s with Tournaments"
  },
  {
    "title": "AI Sports Betting Dashboard - Behance",
    "href": "https://www.behance.net/gallery/229940291/AI-Sports-Betting-Dashboard",
    "body": "AI Sports Betting Dashboard This sports betting dashboard offers an immersive and interactive experience, combining live match data, prediction tools, league tracking, and user progress. With a dark-themed modern UI, it caters to both casual and competitive users, providing real-time insights, tutorials, and engaging features to enhance decision-making and increase user retention."
  },
  {
    "title": "GitHub - snorkle0/betting-dashboard: A responsive, interactive betting ...",
    "href": "https://github.com/snorkle0/betting-dashboard",
    "body": "A responsive, interactive betting dashboard built with React 19, TypeScript, Material UI v7, TanStack Router/Query, and Redux Toolkit. Features include a responsive grid, interactive betting cards, adding random bets via a mocked API (MSW), and robust error/empty state handling."
  },
  {
    "title": "Betfair Sports Betting Interface - Pinterest",
    "href": "https://www.pinterest.com/ideas/betfair-sports-betting-interface/910861764324/",
    "body": "Find and save ideas about betfair sports betting interface on Pinterest."
  },
  {
    "title": "Betting App UI Design - The Unit",
    "href": "https://theunit.dev/services/product-design/sports-betting/ui-ux/",
    "body": "As a software development company, The Unit brings extensive experience in product design and development for sports betting apps. We have delivered custom UI solutions for top-tier sportsbooks, creating designs that scale across markets while maintaining clarity and user satisfaction. From data-rich dashboards to personalised betting feeds, our work combines creative thinking with structured ..."
  },
  {
    "title": "Dashboard Design Patterns",
    "href": "https://dashboarddesignpatterns.github.io/",
    "body": "Why Design Patterns? » Download Pattern Cheatsheet (compact version) » Download Pattern Cheatsheet (slim version) There are many high-level guidelines on dashboard design, including advice about visual perception, reducing information load, the use of interaction, and visualization literacy."
  },
  {
    "title": "Sports Betting App UI Kit, an UI Kit Template by Betush",
    "href": "https://creativemarket.com/betush/6627161-Sports-Betting-App-UI-Kit",
    "body": "Sports Betting App UI Kit is designed with modern design trends. Modifying the template is quite simple. We continue to add new things to make our template more beautiful and strong every"
  }
]
````

## File: .aiderignore
````
# === I/O HEAVY ===
.hermes/
.claude/

# === Cachés y builds ===
**/__pycache__/
**/*.pyc
**/node_modules/
**/dist/
**/build/
**/.next/
**/venv/
**/.venv/
**/.cache/

# === Archivos no relevantes para IA ===
*.db
*.sqlite
*.log
.env
**/*.pyc
**/*.pdf
**/*.tex
````

## File: .gitignore
````
# === I/O HEAVY: Herramientas IA (588 archivos, 96.7% del total) ===
.hermes/
.claude/

# === Cachés de compilación/empaquetado ===
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/

# === Artefactos de build ===
dist/
build/
*.egg-info/
*.egg
.next/
.nuxt/

# === Librerías externas (alta densidad de inodes) ===
node_modules/
vendor/
bower_components/

# === Cachés de herramientas ===
.cache/
.mypy_cache/
.ruff_cache/
.pytest_cache/
.coverage
htmlcov/
.tox/

# === Archivos de entorno y DB ===
.env
*.db
*.sqlite
*.sqlite3

# === Cachés de gestores de paquetes ===
.npm/
.pip/
/go/pkg/mod/
.cargo/registry/

# === Logs ===
*.log
logs/
````

## File: CLAUDE.md
````markdown
# CLAUDE.md — Contexto del Proyecto FLIFLI

## Qué es este proyecto
Sistema multi-agente de inversión deportiva. Detecta surebets (arbitraje), value bets (EV+) y oportunidades de matched betting usando cuotas en vivo de TheOddsAPI. Interfaz tipo ChatGPT para consultar partidos.

## Estructura del proyecto
```
/root/flifli/
├── CLAUDE.md                       ← Este archivo
├── README.md                       ← Documentación del proyecto
├── hermes-pipeline.sh              ← Pipeline automático de 2h (bash)
├── dashboard/
│   ├── main.py                     ← FastAPI backend (puerto 8765)
│   ├── run.sh                      ← Script de inicio (exporta ODDS_API_KEY_PRIMARY)
│   ├── start.sh                    ← Script alternativo de inicio
│   ├── requirements.txt            ← fastapi, uvicorn, requests, python-dotenv, jinja2
│   ├── templates/index.html        ← Frontend ChatGPT-like
│   ├── data/dashboard.db           ← SQLite: historial de consultas
│   └── engine/
│       ├── nlp_parser.py           ← Extrae equipos y deporte del texto libre
│       ├── odds_analyzer.py        ← Consulta TheOddsAPI, cálculo no-vig
│       ├── surebet.py              ← Detección de arbitraje + cálculo EV+
│       └── db_manager.py           ← CRUD sobre dashboard.db
└── .hermes/
    ├── SOUL.md                     ← Personalidad del orquestador Hermes
    ├── logs/                       ← agent.log, errors.log
    └── skills/                     ← 8 skills .md para Hermes Agent
        ├── orchestrator.skill.md
        ├── data-feed.skill.md
        ├── value-bet.skill.md
        ├── surebet.skill.md
        ├── matched-bet.skill.md
        ├── risk-manager.skill.md
        ├── scout-ia.skill.md
        └── report-engine.skill.md

/root/legacy_bots/
├── Surebet/                        ← Bot de arbitraje (scripts Python)
│   ├── ingesta_api_rotativo.py     ← Ingesta TheOddsAPI con 4 keys
│   ├── cerebro_avanzado.py         ← Value betting con Pinnacle como brújula
│   ├── trader_virtual.py           ← Ejecución virtual de apuestas
│   ├── resolver_realidad.py        ← Resolución de apuestas pendientes
│   ├── surebet_pro.db              ← DB principal de los bots
│   └── .env                        ← API keys (ver sección API KEYS)
├── Value_Bet/                      ← Bot con Gemini + Playwright scraping
│   ├── analista_ia.py              ← Análisis con Google Gemini + Telegram
│   ├── scout_completo.py           ← Scraping Flashscore con Playwright
│   └── data/                       ← Datos scrapeados
├── Matched_Betting/                ← Bot de lavado de bonos
└── bott-net/                       ← Bot de arbitraje (arquitectura Kimi)
```

## API Keys — estado actual

### TheOddsAPI (key activa — 500 créditos)
- Archivo: `/root/flifli/dashboard/.env`
- `ODDS_API_KEY_PRIMARY=7855d68bf03dd0abbb32bc0c9a201839`
- El dashboard usa SOLO esta key. Caché de 30 min para conservar créditos.
- Las otras 3 keys en `/root/legacy_bots/Surebet/.env` NO se usan en el dashboard.

### Groq (análisis IA de apuestas)
- Archivo: `/root/legacy_bots/.env`
- `GROQ_API_KEY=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`
- Usado en: `analista_ia.py` (llama-3.3-70b), `auditor_ia.py` (llama-3.1-8b-instant), Matched_Betting

### Hermes Orquestador (DeepSeek)
- Archivo: `/root/.hermes/.env`
- `DEEPSEEK_API_KEY=sk-24d1396ee7644f70a8983479ffe22b0d`
- Config: `/root/.hermes/config.yaml` → `model: deepseek-chat`
- Verificar: `hermes config show | grep Model`

### APIs eliminadas del proyecto
- ~~Google AI (Gemini)~~ → reemplazado por Groq llama-3.3-70b
- ~~Discord webhooks~~ → reemplazado por log estructurado en consola
- ~~Telegram~~ → eliminado completamente

## Cómo iniciar el dashboard
```bash
cd /root/flifli/dashboard && bash run.sh
# Dashboard accesible en http://localhost:8765
```

## Cómo ejecutar el pipeline manual
```bash
bash /root/flifli/hermes-pipeline.sh
```

## Lógica central del dashboard

### Flujo de una consulta:
1. Usuario escribe prompt en ChatGPT-like UI
2. `POST /api/consultar` → `nlp_parser.analizar_prompt()` extrae deporte + equipos
3. `odds_analyzer.buscar_partidos()` consulta TheOddsAPI por liga
4. Si API falla/sin datos → modo DEMO con datos simulados
5. `odds_analyzer.analizar_partido()` calcula no-vig probabilities
6. `surebet.detectar_surebets()` detecta arbitraje (margen < 1.0)
7. `surebet.calcular_valor_esperado()` detecta EV+ > 2%
8. Resultado guardado en SQLite, devuelto como JSON

### Fórmulas matemáticas:
- **No-Vig**: `prob_real_i = (1/cuota_i) / sum(1/cuota_j)` → quita el margen de la casa
- **EV%**: `ev = (cuota * prob_real / 100 - 1) * 100`
- **Kelly Fraccional**: `stake = (ev/100) / (cuota - 1) * bankroll * 0.25`
- **Margen de arbitraje**: `margen = sum(1 / mejor_cuota_por_resultado)` → surebet si < 1.0

## Bugs corregidos en Sesión 2026-05-22
1. `odds_analyzer.py`: `get_api_key()` no estaba definida → NameError crítico
2. `db_manager.py`: Ruta DB era `/root/dashboard/...` (no existía) → `/root/flifli/dashboard/...`
3. `surebet.py`: Detección pairwise O(n²) → reemplazada por mejor global O(n)
4. `index.html`: Variable `r` en JS se hacía shadow en loop interno → renombrada a `item`/`probItems`
5. `odds_analyzer.py`: Imports no usados eliminados (`sqlite3`, `random`, `timedelta`)
6. `index.html`: Ícono ⚽ fijo para todos los deportes → dinámico por deporte

## Lo que falta para 100% operativo
- [ ] Cron job: `crontab -e` → `0 */2 * * * /root/flifli/hermes-pipeline.sh`
- [ ] Playwright + Chromium para scout-ia (requiere instalación)
- [ ] Login/auth básico si el dashboard se expone a internet
- [ ] Integración completa legacy_bots con el pipeline (ya funciona parcialmente)
- [x] ~~Hermes LLM~~ — configurado con DeepSeek Chat
- [x] ~~Discord/Telegram~~ — eliminados, se usa log estructurado
- [x] ~~Google AI (Gemini)~~ — reemplazado por Groq llama-3.3-70b

## Dependencias Python del dashboard
```
fastapi==0.115.0
uvicorn[standard]==0.30.0
requests==2.32.0
python-dotenv==1.0.1
jinja2==3.1.4
```
Instalar: `pip install -r /root/flifli/dashboard/requirements.txt`

## Notas técnicas importantes
- El dashboard corre en modo DEMO automáticamente si TheOddsAPI no devuelve datos (ligas sin partidos activos, quota de API agotada, etc.)
- La DB SQLite es `/root/flifli/dashboard/data/dashboard.db` — NO en `/root/dashboard/`
- `get_api_key()` en `odds_analyzer.py` rota entre las 4 keys en round-robin
- El Kelly stake usa factor 0.25 (Kelly Fraccional al 25%) como protección de bankroll
- Surebet detection: el margen < 1.0 = ganancia garantizada; < 0.99 = label "Surebet"; 0.99-1.0 = "Margen Bajo"

## Instrucciones para sesiones futuras
1. Leer este archivo primero
2. Leer `/root/flifli/.hermes/session_log/` para ver qué se hizo en sesiones anteriores
3. El README.md tiene el estado actualizado de qué falta
4. Antes de tocar el pipeline, verificar que los scripts en `/root/legacy_bots/Surebet/` funcionan
5. Para probar el dashboard: `cd /root/flifli/dashboard && bash run.sh` y usar `curl http://localhost:8765/api/health`

<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan
<!-- SPECKIT END -->
````

## File: hermes-pipeline.sh
````bash
#!/bin/bash
# ==============================================================================
# HERMES PIPELINE — Sistema Multi-Agente de Inversión Deportiva
# Ejecuta el ciclo completo de 2 horas orquestando todos los agentes.
# ==============================================================================
set -euo pipefail

HERMES="/usr/local/bin/hermes"
LOG_DIR="/root/flifli/.hermes/logs/pipeline"
TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')
LOG_FILE="${LOG_DIR}/pipeline_${TIMESTAMP}.log"
SUMMARY_FILE="${LOG_DIR}/summary_${TIMESTAMP}.json"

mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

notify() {
    local level="$1"
    local message="$2"
    log "[${level}] ${message}"
}

# ==============================================================================
# FASE 0: VERIFICACIÓN INICIAL
# ==============================================================================
log "=== HERMES PIPELINE INICIADO ==="
log "Verificando conectividad..."

if [ ! -f "$HERMES" ]; then
    notify "ERROR" "Hermes no encontrado en $HERMES"
    exit 1
fi

# Verificar API keys necesarias
MISSING_KEYS=0
for key in "ODDS_API_KEY_PRIMARY" "GROQ_API_KEY"; do
    if [ -z "${!key:-}" ]; then
        # Intentar cargar desde .env files
        if [ -f "/root/legacy_bots/Surebet/.env" ]; then
            source "/root/legacy_bots/Surebet/.env"
        elif [ -f "/root/legacy_bots/Value_Bet/.env" ]; then
            source "/root/legacy_bots/Value_Bet/.env"
        fi
        if [ -z "${!key:-}" ]; then
            notify "WARN" "$key no configurada"
            MISSING_KEYS=$((MISSING_KEYS + 1))
        fi
    fi
done

notify "OK" "Verificación inicial completada"
echo "{}" > "$SUMMARY_FILE"

# ==============================================================================
# FASE 1: INGESTA DE DATOS
# ==============================================================================
log ""
log "=== FASE 1: INGESTA DE DATOS ==="

if python3 /root/legacy_bots/Surebet/ingesta_api_rotativo.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Data-feed: ingesta completada"
else
    notify "ERROR" "Data-feed: falló la ingesta"
    notify "WARN" "Continuando con datos existentes en DB..."
fi

# ==============================================================================
# FASE 2: ANÁLISIS
# ==============================================================================
log ""
log "=== FASE 2: ANÁLISIS ==="

# 2a: Value Betting
if python3 /root/legacy_bots/Surebet/cerebro_avanzado.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Value-bet: análisis completado"
else
    notify "WARN" "Value-bet: análisis con errores"
fi

# 2b: Trader virtual (ejecuta apuestas)
if python3 /root/legacy_bots/Surebet/trader_virtual.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Risk-manager: ejecución completada"
else
    notify "WARN" "Risk-manager: errores en ejecución"
fi

# ==============================================================================
# FASE 3: RESOLUCIÓN Y REPORTE
# ==============================================================================
log ""
log "=== FASE 3: RESOLUCIÓN Y REPORTE ==="

# Resolver apuestas pendientes
if python3 /root/legacy_bots/Surebet/resolver_realidad.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Report-engine: resolución completada"
else
    notify "WARN" "Report-engine: errores en resolución"
fi

# ==============================================================================
# RESUMEN FINAL
# ==============================================================================
log ""
log "=== PIPELINE COMPLETADO ==="
log "Log: $LOG_FILE"
log "Tiempo: $(date '+%Y-%m-%d %H:%M:%S')"

exit 0
````

## File: README.md
````markdown
# ⚡ FLIFLI — Sistema Multi-Agente de Inversión Deportiva

> Orquestado por Hermes Agent (NousResearch) + OpenCode

---

## 📋 Plan Inicial

### Objetivo
Construir un sistema profesional multi-agente que integre 4 bots de apuestas deportivas pre-existentes (Surebet, Value_Bet, Matched_Betting, bott-net) bajo un solo orquestador inteligente.

### Arquitectura Propuesta

```
┌─────────────────────────────────────────────────┐
│               HERMES (Orquestador)               │
│  Recibe requests, delega a agentes, consolida   │
├─────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐   │
│  │ data-feed│ │ value-bet│ │   surebet      │   │
│  │ (ingesta)│ │  (EV+ )  │ │  (arbitraje)   │   │
│  ├──────────┤ ├──────────┤ ├────────────────┤   │
│  │matched-bet││risk-mgr  │ │   scout-ia     │   │
│  │(bonos)   │ │(bankroll)│ │ (scraping+Gemini)│  │
│  ├──────────┤ └──────────┘ └────────────────┤   │
│  │report-eng│                                 │   │
│  │(alertas) │                                 │   │
│  └──────────┘                                 │   │
└─────────────────────────────────────────────────┘
```

### Componentes Clave
- **Hermes Agent** v0.14.0 — Orquestador principal (NousResearch)
- **OpenCode** v1.14.31 — CLI para interacción con agentes
- **8 Skills personalizadas** — Una por cada agente especializado
- **Pipeline automático** — Ciclo de 2 horas vía cron
- **Dashboard web** — Interfaz tipo ChatGPT para consultas

---

## ✅ Lo que se hizo

### 1. Instalación y Configuración Base
- Instalado Hermes Agent v0.14.0 desde PyPI
- Configurado SOUL.md con personalidad del sistema
- Creado estructura de datos en `/root/flifli/.hermes/`

### 2. Skills de Agentes (8 creadas)
| # | Skill | Archivo | Propósito |
|---|-------|---------|-----------|
| 1 | `orchestrator` | `orchestrator.skill.md` | Coordina el pipeline completo |
| 2 | `data-feed` | `data-feed.skill.md` | Ingesta de cuotas (TheOddsAPI) |
| 3 | `value-bet` | `value-bet.skill.md` | Cálculo de EV+ (no-vig) |
| 4 | `surebet` | `surebet.skill.md` | Detección de arbitraje |
| 5 | `matched-bet` | `matched-bet.skill.md` | Lavado de bonos |
| 6 | `risk-manager` | `risk-manager.skill.md` | Gestión de bankroll (Kelly) |
| 7 | `scout-ia` | `scout-ia.skill.md` | Scraping + análisis Gemini |
| 8 | `report-engine` | `report-engine.skill.md` | Alertas Discord/Telegram |

### 3. Dashboard Web (FastAPI + HTML/CSS/JS)
- Interfaz tipo ChatGPT para consultar partidos
- NLP parser que extrae equipos y deporte del prompt
- Consulta en vivo a TheOddsAPI
- Cálculo de probabilidades reales (sin margen)
- Detección de surebets entre casas
- Value bets con stake Kelly sugerido
- Over/Under de goles/puntos
- Historial de consultas en SQLite
- Modo demo con datos simulados

### 4. Pipeline Automatizado
- Script `hermes-pipeline.sh` con ciclo completo de 2h
- 3 fases: Ingesta → Análisis → Resolución/Reporte
- Manejo de errores con continuidad parcial

### 5. Reorganización del Proyecto
- Todo el proyecto nuevo → `/root/flifli/`
- Bots originales → `/root/legacy_bots/`
- Solo 2 carpetas visibles en `/root/`

---

## 🐛 Bugs corregidos (Sesión 2026-05-22)

| # | Archivo | Bug | Severidad |
|---|---------|-----|-----------|
| 1 | `engine/odds_analyzer.py` | `get_api_key()` llamada pero no definida → NameError en cada query | 🔴 Crítico |
| 2 | `engine/db_manager.py` | Ruta DB apuntaba a `/root/dashboard/` (inexistente) | 🔴 Crítico |
| 3 | `engine/surebet.py` | Detección surebet pairwise O(n²) → reemplazada por global O(n) | 🟡 Lógica |
| 4 | `templates/index.html` | Variable JS `r` hacía shadow en loop interno de probabilidades | 🟡 JS |
| 5 | `engine/odds_analyzer.py` | Imports no usados: `sqlite3`, `random`, `timedelta` | 🟢 Menor |
| 6 | `templates/index.html` | Ícono ⚽ fijo para todos los deportes | 🟢 UX |

---

## ❌ Lo que falta por hacer

### Configuración de Producción
- [ ] **Configurar proveedor LLM** — Ejecutar `hermes model` para elegir modelo (OpenRouter recomendado)
- [x] **API keys configuradas** — TheOddsAPI (4 keys), Discord webhooks, Google AI (Gemini) están en `/root/legacy_bots/Surebet/.env`
- [ ] **Configurar cron** — `crontab -e` y agregar `0 */2 * * * /root/flifli/hermes-pipeline.sh`

### Mejoras del Sistema
- [ ] **Integración real con bots legacy** — Los scripts en `/root/legacy_bots/` están listos pero requieren las API keys configuradas
- [ ] **Scout-IA con Playwright** — Requiere Google AI API key y Chromium instalado
- [ ] **Alertas a Telegram** — Configurar bot token en Value_Bet/.env
- [ ] **Autenticación en Dashboard** — Agregar login básico si se expone a internet

### Features Futuros
- [ ] **Gráficos de rendimiento** — Sharpe Ratio, drawdown, ROI histórico
- [ ] **Notificaciones push** — Alertas en tiempo real cuando se detecte surebet
- [ ] **Soporte multi-idioma** — Actualmente solo español
- [ ] **Exportar reportes PDF** — Reportes descargables
- [ ] **Modo paper trading vs real** — Alternar entre simulación y ejecución real

---

## 🚀 Cómo usar

```bash
# Iniciar dashboard web
cd /root/flifli/dashboard && bash run.sh

# Ejecutar pipeline manualmente
bash /root/flifli/hermes-pipeline.sh

# Usar Hermes como orquestador
hermes  # requiere proveedor LLM configurado
```

## 📁 Estructura Final

```
/root/
├── flifli/                          ← Proyecto nuevo (TODO)
│   ├── .hermes/                     ← Datos de Hermes Agent
│   │   ├── skills/                  ← 8 skills de agentes
│   │   ├── SOUL.md                  ← Personalidad del orquestador
│   │   ├── logs/                    ← Logs del pipeline
│   │   └── config.yaml             ← Configuración
│   ├── dashboard/                   ← App web
│   │   ├── main.py                  ← FastAPI backend
│   │   ├── templates/index.html     ← Frontend ChatGPT-like
│   │   ├── engine/                  ← Motores de análisis
│   │   └── data/                    ← SQLite DB
│   ├── hermes-pipeline.sh           ← Pipeline automático
│   └── README.md                    ← Este archivo
│
└── legacy_bots/                     ← Bots originales
    ├── Surebet/                     ← Bot de value betting
    ├── Value_Bet/                   ← Bot de lavado de bonos
    ├── Matched_Betting/             ← Bot de matched betting
    ├── bott-net/                    ← Bot de arbitraje
    ├── .env                         ← API keys originales
    └── ...                          ← Scripts y configs legacy
```
````
