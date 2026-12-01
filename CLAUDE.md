# CLAUDE.md

This file provides guidance to Claude Code when working with the `devs` project - a DevContainer Management Toolkit with multiple Python packages for managing named devcontainers.

## Project Overview

`devs` is now a multi-package monorepo containing tools for managing multiple named devcontainers for any project. The main CLI tool allows developers to run commands like `devs start sally bob` to create multiple development environments with distinct names, then `devs vscode sally` to launch VS Code connected to specific containers.

## This repository is PUBLIC

`ideonate/devs` is public, and ships to PyPI and the VS Code Marketplace. Anything
committed here is world-readable forever — including commit messages, which cannot
be quietly corrected once pushed.

**Never name a private repo, org, customer, internal host or colleague** in code,
comments, docs, commit messages, PR titles or bodies, issue text, test fixtures, or
example output. `devs` is a tool used against private repos, so this comes up
constantly: the fix is to describe the *constraint* generically rather than its
source.

Use the project's own public identity for every worked example:

| Instead of | Use |
|---|---|
| a private org/repo (`acme-corp/secret-app`) | `ideonate/devs`, or `myorg/myapp` |
| a real colleague's dev-name | `sally`, `bob`, `charlie` |
| a real container name | `dev-ideonate-devs-sally` |
| a real workspace folder | `ideonate-devs-sally`, or `myorg-myapp-alice` |
| an internal hostname, tailnet name or URL | `example.com`, `myhost.internal` |

When a change here is motivated by something seen in a private repo, say *what the
behaviour has to be* and why, never *where it was observed*. "A hook that needs a
running database has to run after start-services.sh" is fine; naming the repo whose
hook that is, is not.

Before committing, check the diff **and** the message:

```bash
git diff --cached | grep -inE '<private-org>|<private-repo>|<colleague>'
git log -1 --format=%B | grep -inE '<private-org>|<private-repo>|<colleague>'
```

If something private has already been pushed, say so rather than rewriting public
history unilaterally — a force-push is not a redaction, and mirrors and forks keep
the old objects.

## Repository Structure

This is a **multi-package monorepo** with the following structure:

```
devs/
├── packages/
│   ├── cli/                    # Main CLI tool (Python package)
│   ├── webhook/               # GitHub webhook handler (fully implemented)
│   ├── webadmin/              # Web admin UI for managing containers from a browser
│   └── common/                # Shared utilities between all packages
├── docs/                      # Documentation
├── scripts/                   # Development scripts
├── devs                       # Legacy zsh script (to be removed)
├── README.md                  # Monorepo overview
└── CLAUDE.md                  # This file
```

## Key Features

- **Multiple Named Containers**: Start multiple devcontainers with custom names (e.g., "sally", "bob", "charlie")
- **VS Code Integration**: Open containers in separate VS Code windows with clear titles
- **Project Isolation**: Containers are prefixed with git repository names (org-repo format)
- **Workspace Isolation**: Each dev environment gets its own workspace copy
- **Cross-Platform**: Works on any project with devcontainer configuration
- **Python Architecture**: Object-oriented design with proper error handling and testing

## Package Details

### CLI Package (`packages/cli/`)

**Installation**: `pip install devs` (when published) or `pip install -e packages/cli/` (development)

**Package Structure**:

```
packages/cli/
├── devs/
│   ├── __init__.py             # Package initialization
│   ├── cli.py                  # Click-based CLI interface
│   ├── config.py               # Configuration management
│   ├── exceptions.py           # Custom exception classes
│   ├── core/                   # Core business logic
│   │   ├── project.py          # Project detection and info
│   │   ├── container.py        # Docker container management
│   │   ├── workspace.py        # Workspace isolation
│   │   └── integration.py      # VS Code integration
│   └── utils/                  # Utility modules
│       ├── docker_client.py    # Docker API wrapper
│       ├── devcontainer.py     # DevContainer CLI wrapper
│       ├── git_utils.py        # Git operation utilities
│       └── file_utils.py       # File operation utilities
├── tests/                      # Test suite
├── pyproject.toml             # Package configuration
└── README.md                  # Package documentation
```

**Key Classes**:

- `Project`: Handles project detection, git info, naming conventions
- `ContainerManager`: Manages Docker container lifecycle using python-docker API
- `WorkspaceManager`: Handles workspace copying and isolation
- `VSCodeIntegration`: Manages VS Code launching and devcontainer URIs
- `DockerClient`: Docker API wrapper with comprehensive error handling

### Webhook Package (`packages/webhook/`)

**Installation**: `pip install devs-webhook` (when published) or `pip install -e packages/webhook/` (development)

**Key Components**:

- **GitHub Webhook Handler**: Processes @mentions in issues/PRs
- **Container Pool**: Manages named containers (eamonn, harry, darren by default)
- **Worker Architecture**: Subprocess-based worker for Docker safety
- **Claude Code Integration**: Uses Claude Code SDK for automated development
- **Repository Cache**: Shared cache with CLI for repository cloning

**Deployment Options**:
- Systemd service with setup script (`packages/webhook/systemd/`)
- Docker Compose for containerized deployment
- Standalone Flask application

### Web Admin Package (`packages/webadmin/`)

**Installation**: `pip install devs-webadmin` (when published) or `pip install -e packages/webadmin/` (development)

**Package Structure**:

```
packages/webadmin/
├── devs_webadmin/
│   ├── __init__.py             # Package initialization
│   ├── app.py                  # FastAPI application + static file serving
│   ├── cli.py                  # Click-based CLI (devs-webadmin serve)
│   ├── config.py               # WebAdminConfig (extends BaseConfig)
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # REST API endpoints
│   └── static/
│       └── index.html          # Vue 3 SPA (loaded via CDN, no build step)
├── pyproject.toml
└── README.md
```

**Key Design Decisions**:

- **Frontend**: Vue 3 via CDN in a single `index.html` -- no npm, no build step, ships inside the pip package as a static file
- **Backend**: FastAPI + Uvicorn (same stack as webhook)
- **Repo-based**: Uses `RepoCache` to clone/update repos by `org/repo` name (no CWD dependency)
- **Container operations by name**: Stop/clean use the Docker container name directly (no repo cloning needed for these)
- **Tunnel auth via device flow**: Runs `code tunnel user login` non-interactively, captures the GitHub device URL + code, returns them to the browser, and polls for completion

**API Endpoints**:

- `GET /api/containers` -- List containers (optional `?repo=org/repo` filter)
- `POST /api/start` -- Start container `{ repo, dev_name }`
- `POST /api/stop` -- Stop container `{ container_name }`
- `POST /api/clean` -- Remove container + workspace `{ container_name }`
- `GET /api/tunnel/status` -- Tunnel status `?container_name=X`
- `POST /api/tunnel/start` -- Start tunnel `{ container_name }`
- `POST /api/tunnel/kill` -- Kill tunnel `{ container_name }`
- `POST /api/tunnel/auth` -- Start device flow auth `{ container_name }`
- `GET /api/tunnel/auth/status` -- Poll auth completion `?container_name=X`

**Environment Variables**:

- `WEBADMIN_HOST`: Server bind address (default: `0.0.0.0`)
- `WEBADMIN_PORT`: Server port (default: `8080`)

### Common Package (`packages/common/`)

**Shared Components**:

- **Core Classes**: Project, WorkspaceManager, ContainerManager
- **Templates**: Devcontainer templates with post-creation scripts
- **Configuration**: Base configuration classes for all packages
- **Utilities**: Shared git, Docker, and file operations

### VS Code Bridge Drop Extension (`packages/vscode-bridge-drop/`)

A TypeScript VS Code extension that turns the existing bridge bind-mount into a UI for moving files between host and devcontainer. The only non-Python package in the monorepo.

**Build / install flow**:

```bash
./scripts/build-extension.sh    # local build → stages .vsix in devs-common templates
```

The CI workflow (`.github/workflows/bump-and-publish.yml`) runs this automatically on every release, then:

1. Builds & publishes the four PyPI packages.
2. Publishes `devs-bridge-drop` to the **VS Code Marketplace** (`ideonate.devs-bridge-drop`) via `vsce publish` — gated on the `VSCE_PAT` repo secret.
3. Creates a GitHub Release tagged `v<X.Y.Z>` with `devs-bridge-drop.vsix` attached as an asset (used by the offline / GitHub-release fallback paths below).

**Primary install path**: Marketplace. The `devs` template's `devcontainer.json` lists `ideonate.devs-bridge-drop` in `customizations.vscode.extensions`, and VS Code installs it on attach the same way as any other Marketplace extension. Third-party repos do the same thing — declarative, one line, no shell scripts.

**Fallback install path (legacy, kept for offline use)**: `packages/common/devs_common/templates/scripts/install-bridge-drop.sh` curls `https://github.com/ideonate/devs/releases/latest/download/devs-bridge-drop.vsix` and calls `code --install-extension --force`. Useful for:

- Air-gapped environments without Marketplace access.
- Pinning to a specific version (`download/vX.Y.Z` rather than `latest`).
- Containers where the Marketplace install hasn't run yet (e.g., headless devcontainer CLI launches with no editor attaching).

The fallback script must be wired via `postAttachCommand`, not `postCreateCommand`: the `devs` Dockerfile bakes the standalone VS Code CLI at `/usr/local/bin/code` for `code tunnel`, and that CLI's `--install-extension` writes to a different extensions directory than the one VS Code Server reads from after attaching. By `postAttachCommand` time, the Server's `code` shim takes precedence on PATH and installs land in `~/.vscode-server/extensions/`.

**Why we abandoned the bundle-and-mount approach**: previously, the `.vsix` was mounted into every container via an extra `devcontainer.json` bind. Downsides were an env var (`DEVS_EXTENSIONS_MOUNT_PATH`) consumers had to know about, and divergent install paths for template-using vs third-party repos. The Marketplace approach removes all of that.

**Offline bundle**: the `.vsix` and a self-contained `install.sh` are still shipped inside the `devs-common` wheel at `devs_common/templates/extensions/`. Accessible to anyone who's pip-installed `devs-common` on the host; useful for manual debugging or fully air-gapped installs.

`scripts/bump-and-publish.py` invokes `build-extension.sh` automatically before producing PyPI wheels, so released `devs-common` wheels always include the current `.vsix`. End users running `pip install devs-common` get the extension bundled in.

**What it builds on**:

The devcontainer template already bind-mounts `~/.devs/bridge/<project>-<dev>/` (host) → `/home/node/bridge/` (container) — see `packages/common/devs_common/templates/devcontainer.json` (the `DEVS_BRIDGE_MOUNT_PATH` mount) and `packages/common/devs_common/utils/devcontainer.py` (where the host path is set per container). The extension reads `DEVS_BRIDGE_MOUNT_PATH` at runtime to compute the host-side path for each entry. If unset (raw devcontainer CLI launch), the host-path column shows "unavailable" and the extension still works with container paths only.

Files dropped via the extension land at `/home/node/bridge/dropped/<YYYYMMDD-HHmmss>-<sanitized-name>` (collision-safe). The container path is always auto-copied to the clipboard on drop.

**Why a webview rather than a TreeView**:

Initial impulse was a TreeView with `TreeDragAndDropController` for drag-out into editor/terminal. We tried it (v0.6.0) and removed it (v0.7.0). Reasons:

- The compact webview layout (filename + meta + Container row + Host row inline) is denser and more useful than an expand-to-see-paths TreeView with one row per entry-child.
- The TreeView added no drag-out capability the webview didn't already have. Webview drag handles work for editor buffers; TreeView drag handles also work for editor buffers. Neither works for the integrated terminal.

**Why drag-into-terminal doesn't work and isn't fixable from extension code**:

VS Code marks `*as-designed` (see [microsoft/vscode#245816](https://github.com/microsoft/vscode/issues/245816)) the fact that drag data set via `TreeDragAndDropController` is only consumable by VS Code-internal components (other tree views, editor drop providers). It's deliberately *not* exposed to native DOM consumers like the terminal xterm.js canvas, browsers, or external apps. The same restriction applies to webview-originated drags (the iframe sandbox strips custom MIMEs). So:

- ⠿ drag handle → VS Code editor: ✓ (uses `text/uri-list` which the editor drop provider accepts)
- ⠿ drag handle → host-OS terminal (iTerm/Terminal.app): ✓ (OS-level drag, outside VS Code)
- ⠿ drag handle → VS Code integrated terminal: ✗ (platform limitation, no API surface to fix)
- ⠿ drag handle → Finder: ✗ (macOS doesn't accept text drops as "create file")

The **Send** button on the Container row uses `vscode.window.activeTerminal.sendText(path, false)` — this is the supported and reliable way to get a path into the integrated terminal (including a Claude CLI session running inside it). It only appears on the container row because the extension runs in the container's extension host and `activeTerminal` is always container-side; sending a host path into a container shell would just fail.

**Why no drag from VS Code explorer to the panel**:

Webviews are sandboxed iframes; VS Code does not deliver native tree-view drag events to webview DOM listeners ([microsoft/vscode#139111](https://github.com/microsoft/vscode/issues/139111)). To get a container-side file into the bridge, the extension exposes a context-menu entry "Copy to Bridge" on the explorer (and on editor tabs), plus an "Add files from container…" button in the panel that opens VS Code's native multi-select file picker. Both flow through the same write logic as host-OS drops.

**Distribution wiring** (already in place — see commit history):

- `scripts/build-extension.sh` compiles the extension and stages `devs-bridge-drop.vsix` at `packages/common/devs_common/templates/extensions/`.
- `.gitignore` excludes built `.vsix` files there; only `README.md` and `install.sh` are tracked.
- `pyproject.toml` (devs-common) includes `templates/**/*` in `package_data`, so the staged `.vsix` ships in the wheel as an offline fallback.
- `.github/workflows/bump-and-publish.yml` sets up Node, runs `build-extension.sh`, publishes PyPI packages, then `gh release create v<X.Y.Z>` with the `.vsix` attached.
- `templates/scripts/setup-workspace.sh` curls the latest release asset and installs via `code --install-extension --force` — same one-liner third-party repos use, so the release pipeline is exercised on every `devs start`.

We did **not** publish to the VS Code Marketplace. The extension depends on `DEVS_BRIDGE_MOUNT_PATH`, which only `devs` sets, so it has no value outside this workflow; GitHub Releases give us a stable installable URL without a marketplace account.

## Architecture

### Container Naming

Containers follow the pattern: `dev-<org>-<repo>-<dev-name>`

Example: `dev-ideonate-devs-sally`, `dev-ideonate-devs-bob`

### Workspace Management

Each dev environment gets its own isolated workspace:

- **Location**: `~/.devs/workspaces/<project-name>-<dev-name>/`
- **Content**: Git-tracked files (or all files for non-git projects)
- **Special dirs**: `.git`, `.claude`, `.devcontainer` extras copied
- **Exclusions**: Build/cache directories excluded for non-git projects
- **Python venv**: Always created at `/home/node/.devs-venv/workspace-venv` to keep workspaces clean
- **No .python-version**: The container never creates/modifies `.python-version` files to avoid conflicts with host Python paths
- **Gitignored .devcontainer**: If a project has a gitignored `.devcontainer/` directory:
  - In live mode: Warns about existing outdated template and doesn't overwrite
  - In copy mode: Uses the project's gitignored devcontainer if it exists, otherwise uses devs template

#### Live Mode

The `--live` flag mounts the current directory directly into the container without creating a workspace copy:

- **Container workspace path**: Uses the host folder name (e.g., `/workspaces/myproject`) instead of the constructed name (e.g., `/workspaces/myorg-myrepo-alice`)
- **Reason**: The devcontainer CLI directly mounts the host folder and preserves its original name. We must match this behavior for VS Code to connect properly.
- **Example**: If working in `/Users/alice/projects/myapp`, the container sees `/workspaces/myapp` (not `/workspaces/myorg-myapp-alice`)

#### Python Environment in Containers

- **Location**: Virtual environments are always created at `/home/node/.devs-venv/workspace-venv`
- **Activation**: Run `source /home/node/.devs-venv/workspace-venv/bin/activate` in the terminal
- **VS Code**: Automatically configured via `.vscode/settings.devcontainer.json`
- **`.python-version` files**: If present from the host, they are ignored in the container
  - The container sets `PYENV_VERSION=system` to prevent pyenv from reading `.python-version`
  - This avoids errors from host-specific Python paths that don't exist in the container
- **Clean workspaces**: No `venv` folders or `.python-version` files are created in your workspace

### VS Code Integration

- **URI Format**: `vscode-remote://dev-container+${hex_path}/workspaces/${workspace_name}`
- **Unique Paths**: Each dev environment gets unique workspace path for VS Code separation
- **Window Titles**: Custom titles based on dev environment names

### Python Dependencies

- **Docker Operations**: `docker` package (native Python API)
- **Git Operations**: `GitPython` (robust git handling)
- **CLI Framework**: `click` (better argument parsing and help)
- **Terminal Output**: `rich` (beautiful terminal output and tables)
- **File Operations**: Native Python `pathlib` and `shutil`

## Commands

### Core Commands (CLI Package)

- `devs start <name...>` - Start named devcontainers
- `devs vscode <name...>` - Open devcontainers in VS Code
- `devs tunnel <name>` - Start VS Code tunnel for remote access (see VS Code Tunnels below)
- `devs stop <name...>` - Stop devcontainers (they can be restarted; `devs clean` removes them)
- `devs shell <name>` - Open shell in devcontainer
- `devs list` - List active devcontainers for current project
- `devs status` - Show project and dependency status
- `devs clean --unused` - Clean up unused workspaces
- `devs help` - Show usage information

**Live Mode**: Add `--live` flag to `start` or `vscode` commands to mount the current directory directly without creating a workspace copy.

### AI Assistant Commands

Claude (Anthropic), Codex (OpenAI), Hermes Agent (Nous Research, open source) and
Antigravity (Google) are supported with similar interfaces:

- `devs claude <name> "<prompt>"` - Execute Claude CLI in devcontainer
- `devs codex <name> "<prompt>"` - Execute OpenAI Codex CLI in devcontainer
- `devs hermes <name> "<prompt>"` - Execute Hermes Agent in devcontainer (via OpenRouter)
- `devs agy <name> "<prompt>"` - Execute Google Antigravity CLI (`agy`) in devcontainer
- `devs agy --auth` - Show how to sign in to Antigravity
- `devs hermes --auth` - Show how to configure the OpenRouter key for Hermes
- `devs claude --auth` - Set up Claude authentication (interactive)
- `devs codex --auth` - Set up Codex authentication (interactive)
- `devs claude --auth --api-key <KEY>` - Set up Claude with API key
- `devs codex --auth --api-key <KEY>` - Set up Codex with API key

All four commands support `--reset-workspace`, `--live`, and `--env` options.

**Adding another agent**: the agents share one code path. `devs_common/agents.py` holds an
`AgentSpec` per agent (name, display name, and the in-container shell command that reads the
prompt from stdin); `ContainerManager.exec_agent(name, ...)` runs it, and `cli.py` builds each
`devs <agent>` command with `_add_agent_command(name, auth_help, handle_auth, ...)`. So a new
agent is: install it in `templates/Dockerfile`, add an `AgentSpec`, and register the command
with a function that handles `--auth`. `packages/cli/tests/test_agents.py` checks every
registered agent has a working command.

**Hermes Agent** is installed in the template image (pinned via the `HERMES_AGENT_VERSION`
build arg) and needs no login step: put `OPENROUTER_API_KEY=...` in
`~/.devs/envs/<org-repo>/.env` (or `~/.devs/envs/default/.env`, or DEVS.yml `env_vars`) and
Hermes uses OpenRouter. The default model is `z-ai/glm-5.3` (open weights, strong at agentic
coding, far cheaper than a flagship; change it with the `HERMES_DEFAULT_MODEL` build arg).
`templates/scripts/setup-hermes.sh` writes it into Hermes' `config.yaml` at container start,
only if no model is configured yet, so a model picked with `hermes model` sticks. Set `HERMES_INFERENCE_MODEL` to use another OpenRouter model id per container —
`hermes chat` ignores that env var itself, so the `hermes` alias and `devs hermes` forward it
as `--model`. Inside the container, `hermes` is aliased to `hermes --yolo` (`hermes-normal`
keeps approval prompts). Note that Hermes exits 0 even when the API call fails, so `devs hermes` reports
success on e.g. a bad key — read the output.

**Antigravity** (`agy`) is installed in the template image, pinned by the
`ANTIGRAVITY_CLI_BUILD` build arg plus a checksum per architecture, and root-owned so its
background self-update can't replace it. Sign in by running `agy` in any container (it prints
a URL; paste the code back), or set `GEMINI_API_KEY` in the devs env file **and**
`"modelProvider": "gemini"` in `~/.devs/antigravityconfig/antigravity-cli/settings.json`. The
key alone has no effect, and with that setting `agy` won't start in a container without the
key. `agy` is aliased to skip permission prompts (`agy-normal` keeps them). `devs agy`
passes the prompt as a command-line argument, which Linux caps at 128 KB.

**Agent state persists on the host**, shared by every container, project and the webhook:

| Agent | Host dir | Container path | Env var the agent reads |
|---|---|---|---|
| Claude | `~/.devs/claudeconfig` | `/home/node/claudeconfig` | `CLAUDE_CONFIG_DIR` |
| Codex | `~/.devs/codexconfig` | `/home/node/codexconfig` | `CODEX_HOME` |
| Hermes | `~/.devs/hermesconfig` | `/home/node/hermesconfig` | `HERMES_HOME` |
| Antigravity | `~/.devs/antigravityconfig` | `/home/node/.gemini` | none (fixed path) |

That covers logins, settings, session history (resumable after a rebuild) and agent memory.
Sessions are keyed by workspace path, but memory and global history are shared across
projects. Hermes' code is installed outside `HERMES_HOME` (`/home/node/.hermes-agent`) —
its installer's default puts it inside, where the bind mount would hide it. `devs codex
--auth` runs `codex login` on the host with `CODEX_HOME` set to the shared dir.

### VS Code Tunnels

VS Code tunnels allow you to connect VS Code directly to a devcontainer without SSH. The container initiates an outbound connection to Microsoft's tunnel service, and your local VS Code connects through that tunnel.

**Use cases:**
- Connecting to containers on remote servers without port forwarding
- Working through firewalls (only outbound connections needed)
- Avoiding the "double-hop" of SSH to host + docker attach to container

**Commands:**
- `devs tunnel <name>` - Start a tunnel (interactive, runs in foreground)
- `devs tunnel <name> --status` - Check if a tunnel is running
- `devs tunnel <name> --kill` - Stop a running tunnel

**First-time setup:**
1. Run `devs tunnel <name>`
2. A URL and device code will be displayed
3. Open the URL in your browser (usually github.com/login/device)
4. Enter the code to authenticate
5. After authentication, the tunnel is ready

**Connecting with VS Code:**
1. After starting a tunnel, VS Code will show connection instructions
2. In VS Code, open the Remote Explorer (sidebar)
3. Look for "Tunnels" section
4. Your tunnel will appear with the name `dev-<org>-<repo>-<devname>`
5. Click to connect

**Example workflow:**
```bash
# Start a container
devs start mydev

# Start a tunnel (keep this terminal open)
devs tunnel mydev

# In another terminal or on a different machine:
# Open VS Code and connect via Remote Explorer > Tunnels
```

### Direct Remote-SSH Mode (`devs vscode --ssh`)

`devs vscode <name> --ssh <host>` opens your local VS Code **directly inside** a container
that is **already running** and reachable over SSH. With the Tailscale template
(`TS_ENABLE=1`, `TS_SSH=1`) each container is its own tailnet node running Tailscale SSH,
so `<host>` is the *container's* tailnet name (`devs-<project>-<dev>`, e.g.
`devs-myorg-myapp-alice`), not the Docker host. It is the SSH-based alternative to tunnels
for reaching remote containers. See `docs/tailscale-setup.md`.

**This mode is connection-only — it does NOT provision anything.** It is easy to assume
`--ssh` means "SSH into the host first, *then* set up / start the devcontainer there."
It does **not** do that. There is no remote-provisioning path in `devs`: the CLI only ever
talks to the **local** Docker daemon when creating/starting containers.

When `devs vscode` uses SSH for a dev, it:
- Skips `ContainerManager` and `WorkspaceManager` entirely — no container is created,
  started, or rebuilt, and no workspace is copied or synced (local or remote).
- Only constructs a plain Remote-SSH folder URI:
  `vscode-remote://ssh-remote+<host>/workspaces/<name>`. It is deliberately **not** an
  attached-container URI: that would make VS Code SSH in and then look for a Docker daemon
  inside the container. See `generate_devcontainer_uri()` in
  `packages/cli/devs/core/integration.py`.

**You are responsible for starting the container yourself** before connecting — e.g. SSH
into the remote machine and run `devs start <name>` there. If the container isn't up and
accepting Tailscale SSH, the VS Code connection fails.

The host comes from (highest priority first): the `--ssh` flag, the `DEVS_SSH_HOST` env
var, or `ssh_host` in `DEVS.yml`. **Without any of those, `devs vscode` auto-discovers it**:
for a container running on this machine that has joined the tailnet with SSH on,
`start-tailscale.sh` writes a handshake file into the env mount, and
`VSCodeIntegration.resolve_tailnet_ssh_host()` reads it. Devs that don't resolve use normal
local mode.

**Example workflow:**
```bash
# On the remote host (over SSH), start the container there with Tailscale SSH on:
ssh myhost.tailnet.ts.net
devs start sally --env TS_ENABLE=1 --env TS_SSH=1
exit

# Back on your laptop, open VS Code straight into that container over the tailnet:
devs vscode sally --ssh devs-myorg-myapp-sally
```

> Note: there is also a separate, unrelated `.devcontainer/.ssh` mechanism that copies
> SSH **keys** into the workspace (`packages/common/devs_common/core/workspace.py`). That
> is about credentials inside the container and has nothing to do with the `--ssh` flag.

### Tailscale Split-DNS / MagicDNS Resolution

Containers join the tailnet with `--accept-dns=false` (see
`templates/scripts/start-tailscale.sh`), so Tailscale never edits the system resolver:
tailnet *routing* works but tailnet **DNS** (split-DNS zones, other nodes' `*.ts.net`
names) fails to resolve — `curl: (6) Could not resolve host`. The template fixes this by
**prepending the MagicDNS resolver `100.100.100.100`** as the first nameserver in
`/etc/resolv.conf`, leaving the ISP servers below it (MagicDNS SERVFAILs unknown names and
glibc falls through, so public DNS still works — this is why we prepend rather than use
`--accept-dns=true`).

- **`templates/scripts/post-start.sh`** — unprivileged `postStartCommand` orchestrator;
  deploys VS Code settings, then sources the devs env file, gates on `TS_ENABLE`, re-runs
  `start-tailscale.sh` and calls the root MagicDNS helper, then runs the per-developer
  `autoexec-start/` hooks (last on both sides of the gate, so they see MagicDNS).
- **`templates/sudo-scripts/setup-magicdns.sh`** — root NOPASSWD helper that does the
  in-place prepend (idempotent; no-op unless `tailscaled` is up).
- Wired via `postStartCommand` (not `postCreate`) because Docker regenerates
  `/etc/resolv.conf` on **every** container start, so the prepend must re-run each start.
- The NOPASSWD sudoers entry is auto-generated from `sudo-scripts/` at **image build**, so
  the helper only becomes runnable after a devcontainer **rebuild**.

Full rationale and verification steps are in `docs/tailscale-setup.md`.

### stone-ingress: `*.internal` DNS and CA trust (opt-in)

Set `STONE_INGRESS_URL` in a project's devs env (`~/.devs/envs/<project>/.env`, or
`default/.env` for projects without their own dir) to the stone-ingress API base. Unset or
`off` (the default) => nothing happens, so Macs and non-stone hosts are unaffected.

- On stone-pc: `STONE_INGRESS_URL=http://host.docker.internal:8800`. `post-start.sh` runs
  **`templates/sudo-scripts/setup-stone-dns.sh`**, which sees the API is on the container's
  own docker gateway, checks stone-dns answers there, and prepends it to
  `/etc/resolv.conf` (stone-dns serves every `*.internal` name, the split-DNS zones,
  `ts.net` and public names, with or without Tailscale). It then runs
  **`templates/sudo-scripts/trust-stone-ca.sh`**, which fetches `<API>/v1/ca.crt` into the
  system store (curl, Claude Code) and the node user's Chromium NSS store.
- Elsewhere, over the tailnet: `STONE_INGRESS_URL=http://stone-pc.<tailnet>.ts.net:8800`.
  The DNS helper no-ops (the API isn't local); MagicDNS resolves `*.internal` via the
  tailnet's split-DNS routes. The CA is still fetched and trusted.
- Called on both sides of the `TS_ENABLE` gate; on the Tailscale side after
  `start-tailscale.sh` and `setup-magicdns.sh`, so a tailnet URL is reachable and
  stone-dns lands first. `host.docker.internal` comes from
  `--add-host=host.docker.internal:host-gateway` in `runArgs`.
- Both helpers are best-effort and idempotent (an unreachable API costs ~3s and changes
  nothing). New sudo-scripts need a devcontainer **rebuild** for their sudoers entry.

`postStartCommand` is a devcontainer-CLI concept — a plain `docker start` skips it. Since
`ContainerManager` resumes an already-built container with the raw Docker API,
`_run_post_start()` (`packages/common/devs_common/core/container.py`) execs the script
itself after those starts, so the restart path behaves the same as `devcontainer up`.

### VS Code Settings & tmux

VS Code settings live in `templates/machine-settings.json`, baked into the image at
`~/.vscode-server/data/Machine/settings.json` — **not** in `devcontainer.json` under
`customizations.vscode.settings`. That block is applied by the Dev Containers extension
only, so a Remote-SSH connection (how you reach a container over Tailscale SSH) got neither
settings nor extensions. Don't reintroduce a `settings` block in `devcontainer.json`: the
Dev Containers extension writes it over the same machine-settings file and the two drift.

For the same reason, `ideonate.vscode-tmux-auto-reattach` and `ideonate.devs-bridge-drop`
are unzipped into the image from the Marketplace at build time and registered via
`templates/register-vscode-extensions.js`, which writes the `extensions.json` registry VS
Code trusts instead of scanning the directory. They remain in `devcontainer.json`'s
extensions array too, for the Dev Containers path.

**tmux is opt-in and off by default.** The base settings define a `tmux` terminal profile
(so it's always available from the dropdown) but leave the default profile as `zsh` and
`tmuxAutoReattach.runOnStartup` as `false`. Setting `DEVS_TMUX=1` makes
`templates/scripts/setup-vscode-settings.sh` merge `machine-settings.tmux.json` over the
base at container start — flipping the default profile to tmux, enabling auto-reattach,
`tabs.title: ${sequence}` and disabling persistent terminal sessions. Unsetting it reverts
on the next start; neither direction needs a rebuild.

`DEVS_TMUX` can come from `DEVS.yml` `env_vars:`, `devs start … --env DEVS_TMUX=1`, or the
mounted `~/.devs/envs/<project>/.env`. The first two ride in via `remoteEnv`, which is
fixed at container creation — changing them takes effect only on a recreate. The `.env`
route is a bind mount the script sources at each start, so it works on a plain restart.

Details and the tmux-specific gotchas are in `templates/README-vscode-settings.md`.

### Example Workflow

```bash
# Start development environments
devs start frontend backend

# Open both in VS Code (separate windows)
devs vscode frontend backend

# Check status
devs status

# Work in a specific container
devs shell frontend

# Clean up when done
devs stop frontend backend

# Use live mode (no workspace copy)
devs vscode mydev --live
```

## Development

### Development Setup

```bash
# Quick setup for all packages
./scripts/setup-dev.sh

# Or manually for CLI package
cd packages/cli
pip install -e ".[dev]"
```

### Development Scripts

- `./scripts/setup-dev.sh` - Install all packages in development mode
- `./scripts/test-all.sh` - Run tests across all packages
- `./scripts/lint-all.sh` - Lint and format all packages
- `./scripts/clean.sh` - Clean build artifacts and cache files

### Testing

```bash
# Test all packages
./scripts/test-all.sh

# Test CLI package specifically
cd packages/cli && pytest -v
```

### Code Quality

```bash
# Lint all packages
./scripts/lint-all.sh

# Or for CLI package specifically
cd packages/cli
black devs tests        # Format code
mypy devs              # Type checking
flake8 devs tests      # Linting
```

## Configuration

### Environment Variables

#### Core Configuration

- `DEVS_WORKSPACES_DIR`: Custom workspace directory (default: `~/.devs/workspaces`)
- `DEVS_PROJECT_PREFIX`: Container name prefix (default: `dev`)
- `DEVS_CLAUDE_CONFIG_DIR`: Claude config directory (default: `~/.devs/claudeconfig`)
- `DEVS_CODEX_CONFIG_DIR`: Codex config directory (default: `~/.devs/codexconfig`)
- `DEVS_HERMES_CONFIG_DIR`: Hermes Agent data directory (default: `~/.devs/hermesconfig`)
- `DEVS_ANTIGRAVITY_CONFIG_DIR`: Antigravity CLI state directory (default: `~/.devs/antigravityconfig`)
- `DEVS_TMUX`: Opt-in (`1`/`true`/`yes`) — make tmux the default terminal profile in the
  container and auto-reattach sessions on window load. **Off by default.** See "VS Code
  settings & tmux" below.

#### GitHub Integration

- `GH_TOKEN`: GitHub personal access token (for private repositories and GitHub CLI authentication)
  ```bash
  export GH_TOKEN=your_github_token_here
  devs start mydev  # Token automatically passed to container
  ```

#### Container Environment Variables

Environment variables can be configured in DEVS.yml files with a layered priority system:

**Priority order (highest to lowest):**
1. CLI `--env` flags 
2. `~/.devs/envs/{org-repo}/DEVS.yml` (user-specific project overrides)
3. `~/.devs/envs/default/DEVS.yml` (user defaults)

A `DEVS.yml` in the repository is not read (`DevsConfigLoader.load` takes no repo
path): these options say how the person running devs treats a repo.

**DEVS.yml Format:**
```yaml
env_vars:
  default:
    NODE_ENV: development
    API_URL: https://api.example.com
    DEBUG: "false"
  
  eamonn:  # Container-specific overrides
    DEBUG: "true"
    SPECIAL_FEATURE: "enabled"
    
  harry:
    NODE_ENV: production
    API_URL: https://prod-api.example.com
```

**User-Specific Configuration:**
```bash
# Global defaults for all projects
mkdir -p ~/.devs/envs/default
echo 'env_vars:
  default:
    GLOBAL_VAR: "user_default"' > ~/.devs/envs/default/DEVS.yml

# Project-specific overrides  
mkdir -p ~/.devs/envs/myorg-myrepo
echo 'env_vars:
  eamonn:
    DEBUG: "true"' > ~/.devs/envs/myorg-myrepo/DEVS.yml
```

**Usage:**
```bash
# Environment variables applied automatically
devs start eamonn  # Gets env vars from DEVS.yml layers

# CLI overrides take highest priority
devs start eamonn --env DEBUG=false --env NEW_VAR=test
```

#### Webhook Configuration

**Core Settings**:
- `GITHUB_WEBHOOK_SECRET`: GitHub webhook secret for validation
- `GITHUB_TOKEN`: GitHub personal access token (same as GH_TOKEN)
- `GITHUB_MENTIONED_USER`: GitHub username to watch for @mentions
- `CLAUDE_API_KEY`: Claude API key for webhook responses

**Container Pool**:
- `CONTAINER_POOL`: Comma-separated container names for Claude tasks (default: eamonn,harry,darren)
- `CI_CONTAINER_POOL`: Optional comma-separated container names for CI/test tasks only. If not specified, CI tasks use the main `CONTAINER_POOL`. If specified, the main `CONTAINER_POOL` is used only for Claude tasks, and this pool is used exclusively for tests. The pools can overlap (share container names) if desired.
- `STOP_CONTAINER_AFTER_TASK`: Stop container after each task completes (default: true). This ensures only one running container per dev name at any time, reducing RAM usage when multiple repos are in play.
- `CONTAINER_TIMEOUT_MINUTES`: Idle timeout for containers in minutes (default: 60). Only applies when `STOP_CONTAINER_AFTER_TASK` is false.
- `CONTAINER_MAX_AGE_HOURS`: Maximum container age in hours - containers older than this are cleaned up when idle (default: 10). Only applies when `STOP_CONTAINER_AFTER_TASK` is false.
- `CLEANUP_CHECK_INTERVAL_SECONDS`: How often to check for idle/old containers (default: 60). Only applies when `STOP_CONTAINER_AFTER_TASK` is false.

**Access Control**:
- `ALLOWED_ORGS`: Comma-separated GitHub organizations
- `ALLOWED_USERS`: Comma-separated GitHub usernames

**Server Settings**:
- `WEBHOOK_HOST`: Server bind address (default: 0.0.0.0)
- `WEBHOOK_PORT`: Server port (default: 8000)

### Project Configuration (DEVS.yml)

Projects can include a `DEVS.yml` file in their repository root:

```yaml
default_branch: develop  # Override default branch (default: main)
prompt_extra: |          # Additional Claude instructions
  This project uses specific coding standards...
single_queue: true       # Process all events sequentially in same container (default: false)
draft_prs: true          # Instruct Claude to create PRs as drafts until told otherwise (default: false)
```

**Note on CI and Draft PRs**: When `ci_enabled: true`, CI/test runs are automatically skipped for draft PRs. This prevents unnecessary test runs while work is still in progress. Tests will run automatically when the PR is marked ready for review.

### DevContainer Support

The devcontainer.json should support `DEVCONTAINER_NAME` for custom naming and `GH_TOKEN` for runtime GitHub access:

```json
{
  "name": "${localEnv:DEVCONTAINER_NAME:Default} - Project Name",
  "remoteEnv": {
    "GH_TOKEN": "${localEnv:GH_TOKEN}"
  }
}
```

### Migrating from .env Files

Previous versions required creating `.devcontainer/.env` files with `GH_TOKEN=...`. This is no longer needed:

**Old approach (deprecated):**

```bash
# Create .devcontainer/.env file
echo "GH_TOKEN=your_token" > .devcontainer/.env
devs start mydev
```

**New approach (recommended):**

```bash
# Set environment variable (persists across sessions if added to ~/.bashrc or ~/.zshrc)
export GH_TOKEN=your_github_token_here
devs start mydev  # Token automatically available in container at runtime
```

**How it works:**

- The `GH_TOKEN` is passed as a **runtime environment variable** (not build-time)
- Available inside the running container for tools like `gh` CLI
- More secure than storing tokens in Docker image layers
- No rebuilds needed when tokens change

Note: `.devcontainer/.env` files are still copied if they exist (for other custom environment variables), but `GH_TOKEN` is now passed directly from your environment.

## Dependencies

### Runtime Dependencies

- **Python 3.8+**: Required for the package
- **Docker**: Container runtime
- **VS Code**: With `code` command in PATH
- **DevContainer CLI**: `npm install -g @devcontainers/cli`
- **Project Requirements**: `.devcontainer/devcontainer.json` in target projects

### Development Dependencies

- `pytest>=6.0`: Testing framework
- `pytest-cov`: Coverage reporting
- `black`: Code formatting
- `mypy`: Type checking
- `flake8`: Linting

## Key Implementation Details

### Project Detection (Python)

Uses `GitPython` for robust git operations:

```python
# Extract org-repo format from git URL
def _extract_project_name_from_url(self, git_url: str) -> str:
    # Handles SSH and HTTPS formats
    # Converts to org-repo format
```

### Container Management (Python)

Uses `docker` Python package for native API access:

```python
# Direct Docker API calls instead of CLI
def ensure_container_running(self, dev_name: str, workspace_dir: Path) -> bool:
    # Check container status
    # Handle image rebuilds
    # Manage container lifecycle
```

### Workspace Creation (Python)

Uses native Python file operations:

```python
# Git-aware file copying
def create_workspace(self, dev_name: str) -> Path:
    # Copy git-tracked files or all files
    # Handle special directories
    # Exclude build/cache directories
```

## Error Handling

### Custom Exception Hierarchy

- `DevsError`: Base exception
- `ProjectNotFoundError`: Project detection issues
- `DevcontainerConfigError`: Missing devcontainer.json
- `ContainerError`: Container operation failures
- `WorkspaceError`: Workspace operation failures
- `VSCodeError`: VS Code integration failures
- `DependencyError`: Missing dependencies

### Dependency Checking

The CLI automatically checks for required dependencies and provides installation instructions for missing tools.

## Webhook Operation

### How It Works

1. **GitHub Event**: User @mentions the configured username in an issue/PR
2. **Webhook Reception**: Server validates signature and queues task
3. **Container Assignment**: Task assigned to available container from pool
4. **Repository Setup**: Repository cloned/updated in container
5. **Claude Execution**: Claude Code analyzes issue and implements solution
6. **Response**: Results posted back to GitHub issue/PR

### Worker Architecture

The webhook uses a subprocess-based worker system for Docker safety:

```bash
devs-webhook-worker --container-name eamonn --task-json-stdin < task.json
```

- **Process Isolation**: Prevents Docker operations from blocking web server
- **JSON Communication**: Large payloads passed via stdin
- **Timeout Protection**: 60-minute timeout for tasks
- **Deduplication**: Content hashing prevents duplicate processing

### Container Lifecycle Management

By default, containers are stopped immediately after each task completes (`STOP_CONTAINER_AFTER_TASK=true`). This ensures only one running container per dev name (queue) at any time, significantly reducing RAM usage when multiple repositories are in play.

**Default Behavior (stop after task)**:
- Container is started when a task begins
- Container is stopped and cleaned up immediately after the task completes
- Next task on the same queue starts a fresh container
- Only one running container per dev name at any time

**Legacy Behavior** (`STOP_CONTAINER_AFTER_TASK=false`):
Containers remain running and are cleaned up based on idle time and age:
1. **Idle Cleanup**: Containers idle for longer than `CONTAINER_TIMEOUT_MINUTES` (default: 60 min) are stopped
2. **Age-Based Cleanup**: Containers older than `CONTAINER_MAX_AGE_HOURS` (default: 10 hours) are cleaned up when idle
3. **Graceful Shutdown**: On server shutdown (SIGTERM/SIGINT), all running containers are cleaned up
4. **Manual Stop**: Admin can force-stop containers via `POST /container/{name}/stop` endpoint

**Legacy key behaviors** (only when `STOP_CONTAINER_AFTER_TASK=false`):
- Containers currently processing tasks are never interrupted by age-based cleanup
- Age-based cleanup only triggers when a container is idle (not actively processing)
- The cleanup check runs every `CLEANUP_CHECK_INTERVAL_SECONDS` (default: 60 seconds)

**Status endpoint** (`GET /status`) shows container details:
- `started_at`: When container first started processing tasks
- `last_used`: Last task completion time
- `age_hours`: How long container has been running
- `idle_minutes`: How long since last task completed
- `stop_container_after_task`: Whether containers are stopped after each task

**Burst Mode Considerations**:
In SQS burst mode (`--burst`), the background cleanup worker is disabled since:
- Containers may be reused across tasks in the batch
- The process exits after completion anyway

After burst processing completes, use `devs-webhook cleanup` to clean up containers:
```bash
# After burst mode completes
devs-webhook cleanup                    # Clean up idle containers
devs-webhook cleanup --all              # Clean up ALL managed containers
devs-webhook cleanup --dry-run          # Preview what would be cleaned
devs-webhook cleanup --max-age-hours 2  # Override max age threshold
```

## Testing

The project now includes comprehensive test coverage:

```bash
# Test all packages
./scripts/test-all.sh

# Test webhook package  
pytest packages/webhook/tests/ -v

# Test CLI package
pytest packages/cli/tests/ -v
```

## Future Enhancements

### Potential Features

- **Plugin System**: Extensible plugin architecture
- **Configuration Files**: YAML/TOML configuration files
- **Container Templates**: Custom devcontainer templates per project
- **Resource Management**: CPU/memory limits and monitoring
- **Multi-Project Support**: Managing containers across multiple projects
- **Web Interface**: Optional web UI for container management

## Troubleshooting

### Python Package Issues

- **Import Errors**: Ensure package installed with `pip install -e packages/cli/`
- **Dependency Issues**: Run `devs status` to check dependency availability
- **Permission Issues**: Ensure Docker daemon is running and accessible

### Container Issues

- **Container not found**: Check `devs list` and verify project detection
- **VS Code connection issues**: Verify devcontainer configuration exists
- **Workspace issues**: Check `~/.devs/workspaces/` for workspace copies

### Development Issues

- **Test failures**: Run `./scripts/test-all.sh` to see detailed output
- **Linting failures**: Run `./scripts/lint-all.sh` to identify and fix issues
- **Type checking**: Use `mypy devs` in the CLI package directory

### Claude CLI Issues in Containers

#### `uv_cwd` Error in Bind-Mounted Directories

**Problem**: Claude CLI fails with `Error: ENOENT: no such file or directory, uv_cwd` when running in Docker containers with bind-mounted workspace directories.

**Root Cause**: This Node.js error occurs when the current working directory becomes inaccessible due to bind mount timing issues. The sequence is:
1. Container starts with empty `/workspaces/<workspace-name>` directory
2. Workspace files are copied to host directory 
3. Host directory is bind-mounted over the container directory
4. The original directory handle becomes stale (shows 0 links in `stat`)
5. Node.js `uv_cwd` system call fails when Claude tries to get current working directory

**Diagnosis**:
```bash
# Check if directory has stale mount (Links: 0 indicates problem)
docker exec <container> stat /workspaces/<workspace-name>

# Compare with host directory (should show Links: >0)
stat ~/.devs/workspaces/<workspace-name>

# Check if bind mount is empty in container
docker exec <container> ls -la /workspaces/<workspace-name>/
```

**Solutions**:

1. **Run Claude from stable directory** (recommended):
   ```bash
   # Instead of: cd /workspaces/project && claude
   # Use: cd /home/node && claude --project /workspaces/project
   docker exec -i container /bin/zsh -l -c "cd /home/node && claude [commands]"
   ```

2. **Container restart after workspace creation**:
   ```bash
   # After workspace copy, restart container to refresh mounts
   docker restart <container-name>
   ```

3. **Remount the directory**:
   ```bash
   docker exec container /bin/bash -c "umount /workspaces/<workspace> && mount --bind /host/path /workspaces/<workspace>"
   ```

**Technical Details**:
- Error occurs in Node.js libuv `uv_cwd` system call
- Affects Node.js applications that call `process.cwd()` at startup
- Claude CLI version with Node.js 22+ still affected
- Bind mounts over existing directories can create stale filesystem handles
- Common in Docker containers with dynamic workspace creation

**Prevention**:
- Ensure workspace directories are created before container starts
- Use consistent mount ordering in devcontainer configuration  
- Consider using named volumes instead of bind mounts for workspace data

This architecture provides a solid foundation for both the current CLI tool and future webhook handler while maintaining backward compatibility and providing a much more maintainable codebase.
