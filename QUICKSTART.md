# Quick start — a new product with the ASPICE Agent

You start a product in an empty folder, open your coding agent in it, and let
the agent walk you through the setup, one step at a time, until it hands the
product over to the ASPICE Agent for its first stage.

## For the person

1. Create the folder the product will live in, and open your agent there:

   ```sh
   mkdir my-product && cd my-product
   claude            # or any coding agent that can run commands
   ```

2. Tell the agent:

   > Follow the quick start at
   > https://raw.githubusercontent.com/alexxo/ASPICE_agent/main/QUICKSTART.md

The agent tells you what to do next. It runs the read-only checks and the
setup itself, and asks you before every change. Some steps are yours alone,
and it shows you the command and waits: installing anything, GitHub settings
and accounts, and global git settings.

---

## For the agent

You guide the person through the setup of a new product, then hand over to the
ASPICE Agent. Work through the steps below **in order, one at a time**. Say
what the step is for, do it or show the person what to do, check the result,
and only then go on. `<product>` is the folder you were started in; the
framework will be its git submodule at `<product>/.framework`.

**Rules for the whole setup:**

- **Never install, update or remove anything yourself**: no package, no
  plugin, no tool. Check whether it is already there first, for every Python on
  the machine (`which -a python python3`), not only the first on the `PATH`. If it is
  missing, show the person the command and wait.
- **Never change a global setting or the code host yourself**: no
  `git config --global`, no GitHub account, repository, collaborator or
  setting. Show the person what to do and wait.
- **Never invent a value.** A name you were not given is a question you ask.
- **Ask before every change to the folder**, and show what will change.
- A step that fails: report the output word for word and what the person can
  do, then wait. Never work around it. A weakness of the framework goes into
  `<product>/FRAMEWORK_FEEDBACK.md` once it exists (step 5).

### Step 1 — Where are we?

- `<product>/quality_framework_config.yaml` exists: the product is already set up. Go to step 9.
- `<product>/.framework` exists without `quality_framework_config.yaml`: the framework was fetched,
  the setup was not run. Go to step 5.
- The folder holds other files: ask the person whether this is the product
  folder before going on. The setup never overwrites a file.
- The folder is empty: go on.

### Step 2 — What the machine needs

Check, and report what is missing:

| Needed | Check |
|---|---|
| git | `git --version` |
| Python 3.10 or later, as `python` or `python3` | `python --version`, else `python3 --version` |
| PyYAML and jsonschema, the framework's runtime | `<that name> -c 'import yaml, jsonschema'` |
| Node 18 or later, for the diagram plugin Archify | `node --version` |

**Python is whatever the machine has; install nothing new.** The framework's
commands are written `python`; on a machine where the name is `python3`, every
one of them — yours, the sessions', the watcher's — runs as `python3`. The name
runs the first Python on the `PATH`, and only that one must have the runtime.
If it lacks it while another Python on the machine has it (`which -a python
python3`, each checked with the import above — a Mac may hold Apple's,
Homebrew's and python.org's), the person puts that one's folder first on the
`PATH` in their shell profile (e.g. `export PATH="/usr/local/bin:$PATH"` in
`~/.zprofile`) and opens a new terminal. Only if no Python has it does the
person install the runtime (step 4). The terminals that start the agent and the
watcher pass that `PATH` to every session.

**The product's toolchain is the product's.** The language version and the
libraries of the product's stack (for example Python 3.12 with its
`requirements.txt`) need not be the machine's Python: the person sets them up
as the stack says, wherever they like (a virtual environment, uv, pyenv), and
names the folder that holds them — e.g. that environment's `bin` — in the
product's `.env`, written in step 8:

```sh
# <product>/.env
QF_PATH_TO_PRODUCT_TOOLCHAIN=/Users/<you>/toolchains/<product>/bin
```

The framework puts that folder first on the `PATH` of the stack's checks and
suites and of the coder's session, never of its own tools. Unset, the commands
run on the `PATH` as it is; CI leaves it unset and sets the toolchain up in
its own step.

### Step 3 — People and accounts

Explain the roles. Ask the person which GitHub account plays each one, and
keep the answers for step 5. This file calls them *reviewer*, *developer* and
*reviewer-bot*:

- **reviewer**: the person who decides what is wanted and whether it was
  achieved, never the build in between. Approves the results of each feature
  (checkpoint 4), answers the questions of what is wanted the build raises,
  approves every architecture change and every change to `quality_framework_config.yaml` or
  `.gitmodules`, and gives the checkpoints, urgent fixes and change
  requests. The setup names them as `--person`, so CI's review comments
  mention them and GitHub notifies them, and as `--architect`: they decide
  every checkpoint on its pull request, and accept each release on behalf of
  the customer.
- **customer**: who the product is built for, by name (`--customer`). They
  need no GitHub account: the GitHub Release of each release says who
  accepted it on their behalf.
- **developer**: works with the agent and opens the pull requests.
- **reviewer-bot**: the reviewer agent's own GitHub account, which posts the
  agent's reviews. Its approvals never count as a person's.

**Three accounts are enough.** The setup in step 5 asks for seven values, but
one account can fill several of them, and the customer is only a name:

| The setup asks for | Filled by |
|---|---|
| reviewer agent | the **reviewer-bot** account |
| person | the **reviewer** account |
| architect | the **reviewer** account |
| customer | a name, no account |
| code owner | the **reviewer** account |
| urgent approver | the **reviewer** account |
| change approver | the **reviewer** account |

So the minimum is three GitHub accounts: one reviewer, one developer and one
reviewer-bot. The three must be different accounts. GitHub never lets the
author of a pull request approve it, so the person who approves the
developer's pull requests needs an account of their own, and the reviewer
agent posts from its own account so its reviews never count as a person's.
A larger team may name several accounts for any role, and may give the code
owner, urgent approver and change approver roles to different people.

Then the person does, on GitHub:

1. Create the reviewer-bot account, if it does not exist: its own e-mail, and
   two-factor authentication if the organization requires it.
2. Create an **empty** repository for the product: no README, no licence, no
   `.gitignore`.
3. Give every developer and the reviewer-bot **write** access. A review counts
   only from an account that can write.
   - *Personal repository:* repository → Settings → Collaborators → *Add
     people* → *Write*.
   - *Organization's repository:* an organization owner invites each account
     as a **member** (the organization → People → *Invite member*), then gives
     it write on the repository (repository → Settings → Collaborators and
     teams → *Add people* → *Write*). Make the reviewer-bot a member, not an
     outside collaborator: GitHub limits fine-grained tokens for outside
     collaborators.

   Signed in as each account, accept the invitation (the e-mail, or
   `https://github.com/orgs/<org>/invitation`).
4. *Organization's repository only*, once, by an organization owner: the
   organization → Settings → Third-party Access → Personal access tokens →
   Settings: allow access via **fine-grained** tokens, and choose whether they
   need an owner's approval.
5. Signed in as the reviewer-bot, create its token: Settings → Developer
   settings → Personal access tokens → Fine-grained tokens → *Generate new
   token*.
   - *Name and expiry:* e.g. *qf-reviewer <repository>*; note the expiry date,
     since the reviewer cannot post once the token expires.
   - *Resource owner:* the repository's owner: the **organization** for an
     organization's repository (offered only once the bot is a member), the
     bot's own account otherwise.
   - *Repository access:* *Only select repositories* → the product's
     repository.
   - *Repository permissions:* **Pull requests: read and write**, and to see
     CI **Contents: read**, **Commit statuses: read** and **Actions: read**
     (and **Checks: read** where GitHub offers it), nothing else. It can
     review and read CI, but not push or merge.

   Copy the token once and save it like an SSH key, in your home folder's
   `.aspice_agent_secrets` — the one folder for every secret of the ASPICE
   Agent — one file per repository owner (the organization, or the bot's
   account).
   `<owner>` is the part before the `/` in the repository's address, e.g.
   `Trazodigital` for `github.com/Trazodigital/Team_repo_wp_publisher`:

   The file holds the token alone, on one line. Open it in an editor, paste
   the token, save and close: the token is never typed into a command, so it
   never lands in the shell's history (as `echo "<token>" > …` would, in
   `~/.zsh_history`).

   macOS:

   ```sh
   mkdir -p ~/.aspice_agent_secrets/reviewer_bot_github_token
   chmod 700 ~/.aspice_agent_secrets ~/.aspice_agent_secrets/reviewer_bot_github_token
   nano ~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>
   #   paste the token, then Ctrl+O, Enter (save) and Ctrl+X (close)
   chmod 600 ~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>
   ```

   Windows (PowerShell; your user folder is readable only by you):

   ```powershell
   New-Item -ItemType Directory -Force "$HOME\.aspice_agent_secrets\reviewer_bot_github_token"
   notepad "$HOME\.aspice_agent_secrets\reviewer_bot_github_token\<owner>"
   #   answer Yes to create the file, paste the token, save and close
   ```

   Never put it in the developer's session, a `.env` — the product's or
   yours — or any file in the repository.
6. *Organization's repository, if item 4 asks for approval:* an organization
   owner opens the organization → Settings → Third-party Access → Personal
   access tokens → *Pending requests*, checks that the reviewer-bot's request
   asks only for the product's repository with the permissions of item 5 —
   *Pull requests: read and write*, *Contents: read*, *Commit statuses:
   read*, *Actions: read*, and *Checks: read* if GitHub offered it; nothing
   else, and no other write — and *Approves* it. Until then the token reads only public resources, so a
   private repository answers as if it did not exist.
7. Check the token, in a terminal that is not the developer's session. The
   first command prints the repository's name (a 404 means item 3, 5 or 6 is
   missing); the second prints the main branch's commit status (a 403 means
   item 5's *Commit statuses* or *Actions* is missing, and the reviewer could
   not see CI).

   macOS:

   ```sh
   export GH_TOKEN="$(cat ~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>)"
   gh api repos/<owner>/<repo> -q .full_name
   gh api repos/<owner>/<repo>/commits/main/status -q .state
   gh api "repos/<owner>/<repo>/actions/runs?per_page=1" -q .total_count
   unset GH_TOKEN
   ```

   Windows (PowerShell):

   ```powershell
   $env:GH_TOKEN = Get-Content "$HOME\.aspice_agent_secrets\reviewer_bot_github_token\<owner>"
   gh api repos/<owner>/<repo> -q .full_name
   gh api repos/<owner>/<repo>/commits/main/status -q .state
   gh api "repos/<owner>/<repo>/actions/runs?per_page=1" -q .total_count
   Remove-Item Env:GH_TOKEN
   ```

When the token expires, the reviewer-bot creates a new one (item 5), approved
again (item 6), and you overwrite the owner's file.

If GitHub does not offer the repository for a fine-grained token, a classic
token with the `repo` scope works and needs no organization approval, but it
reaches every repository the reviewer-bot can write to; the separate session
still keeps it out of the developer's.

Nothing else is configured on GitHub beyond these steps: there is no secret, no
branch protection, no mirror and no paid plan. CI reads GitHub with its own
token, and every push to `main` checks that each change came through a reviewed
pull request with passing gates.

### Step 4 — Fetch the framework at its latest release

Find the latest release, the highest `v<major>.<minor>.<patch>` tag:

```sh
git ls-remote --tags --refs https://github.com/alexxo/ASPICE_agent.git 'v*'
```

With the person's approval, clone it into the product folder:

```sh
git clone --branch v<latest> https://github.com/alexxo/ASPICE_agent.git .framework
```

Then, if step 2 found no Python with the runtime, have the person install it:
`<python> -m pip install -r .framework/requirements.txt`, with the name of step 2.

### Step 5 — Run the setup

Follow `.framework/agent/start_product.md`. It asks for the values of step 3,
runs the construction site setup, and commits the result with the person's
approval. The setup writes `quality_framework_config.yaml`, the CI workflows, `CODEOWNERS`, the
framework feedback log and the `.gitignore` lines, and stages the framework's
pin.

If the folder belongs to another account than the one running you, the setup
stops before changing anything and names both accounts. The person then either
runs the setup as the folder's owner, or lets git trust the folder for the
running account with a global git setting they run themselves:
`git config --global --add safe.directory <product>`.

Come back here when `start_product.md` reaches its step 5, instead of handing
over: the next steps finish the setup.

### Step 6 — Push the first commit

Show the person the commands, with the repository of step 3:

```sh
git branch -M main
git remote add origin <repository URL>
git push -u origin main
```

The pushing account needs write access. With read access only, GitHub answers
*Write access to repository not granted*.

### Step 7 — Install the diagram plugin Archify

[Archify](https://github.com/tt-a1i/archify) draws the diagrams of stage 1.
It is a complete tool: its `archify/` folder holds the agent's instructions
(`SKILL.md`) and the command-line tool that renders and checks the diagrams. It
needs Node 18 or later and no npm packages. The person installs it in their own
clone, for this product only, in `.agents/skills` — the folder every agent
host can use. `.gitignore` excludes `.agents/`, so it is never committed, and
`.archify/`, its working folders (drafts, previews).

Show the person these commands. They pick an Archify release tag, e.g.
`v3.1.0`:

```sh
TMP=$(mktemp -d)
git clone --depth 1 --branch <archify release> https://github.com/tt-a1i/archify.git "$TMP/archify"
mkdir -p .agents/skills
cp -R "$TMP/archify/archify" .agents/skills/archify
rm -rf "$TMP"
```

Then check, yourself:

```sh
node .agents/skills/archify/bin/archify.mjs doctor
python .framework/agent/read_config_tool.py --root .
```

The second command must report no `PLUGIN_NOT_INSTALLED`. The framework also
looks in `.claude/skills`; a plugin installed anywhere else is named in
`.qf/environment.yaml` (see the README of `examples/login-product`).

### Step 8 — Every developer keeps a clone

Tell the person: every developer keeps a clone of the product with the
framework fetched. These clones are the product's backup.

```sh
git clone --recurse-submodules <repository URL>
# or, in an existing clone:
git submodule update --init
```

**Which user runs what.** Everything of one developer runs as one user of
their computer: the clone, the agent, the watcher and the folder of secrets
`~/.aspice_agent_secrets/`, which is that user's home. On a computer the
reviewer shares, the developer has a user of their own and works signed in
as it; a terminal opened with `su` or `ssh` as that user has its keychain
locked, where Claude keeps its sign-in: unlock it there first (`security
unlock-keychain ~/Library/Keychains/login.keychain-db` on macOS). A folder
the sessions write outside the clone, such as the cost ledger's (step 10),
must be writable by that user.

Each developer installs Archify in their own clone (step 7), and chooses the
LLMs of the independent sessions in two `.env` files — one per side, so the
side that does the work never configures the side that checks it:

- **The product's `.env`** (ignored by git) — the author's side: the sessions
  the agent starts, clarify (stage 2), the tester (stage 5) and the coder
  (stage 6).
- **`~/.aspice_agent_secrets/.env`** — the person's side: the sessions the
  watcher starts, the reviewer and its describe sessions. It sits next to the
  reviewer token, out of the agent's reach.

Each line names the command that starts a session: the agent's command line,
with `{model}` where the model goes and `{prompt}` where the prompt goes.

**The models live in one place**, `llm_models_config.yaml` at the product's
root (`llm_models_config.v1`), committed: every task with its model, whatever
the LLM.

```yaml
models:
  orchestrator: claude-opus-5-5
  clarify: claude-sonnet-5-5
  tester: claude-sonnet-5-5
  coder: claude-sonnet-5-5
  reviewer: claude-opus-5-5
  describe_tests: claude-haiku-5-5
  describe_design: claude-haiku-5-5
  expect_cases: claude-haiku-5-5
  approver_bot: claude-sonnet-5-5
```

The launchers fill each command's `{model}` from it. A change to it is a change
of the product's settings, which a person reviews; the person's side (the
watcher and the approver_bot) reads it from the default branch, so a branch
never chooses the reviewer's model. A command without `{model}` while the file
exists, or with `{model}` while it does not, stops with what to change. The
three describe sessions do narrow, checked work and run well on a small model
(their answers are checked by the watcher and asked again when incomplete);
the reviewer needs the strongest. No LLM is the default: each side's
fallback is required, and a session may name its own LLM. The key of each LLM
goes in the same file, under the name its command-line tool reads; a tool that
is logged in needs no key. The agent may write the command lines of the
product's `.env`; the keys, and the whole of `~/.aspice_agent_secrets/.env`,
the person writes with an editor, never the agent: the keys never land in the
shell's history or the agent's session, and the side that does the work never
configures the side that checks it.

**What each session may do.** The command must allow what the session needs
and refuse the rest — whatever the LLM, its command line must give exactly
these rights:

```
Session            Runs in                     May read              May write               May run
Clarify            a folder of its files       that folder           nothing                 nothing
Tester             a copy without the code     that copy             that copy               nothing
Coder              the product                 the product           the product             the stack's commands, python,
                                                                                             git status/diff/log
Reviewer           a copy of the PR's head     that copy, the        .qf/reviews/ of that    git log/diff/show, gh api,
                                               framework             copy                    gh pr view/diff, the four
                                                                                             framework tools of its runbook
Describe tests,    a folder of its files       that folder           nothing                 nothing
 design, expect
```

**With Claude Code**, these lines give those rights (`--permission-mode
dontAsk` refuses everything not listed, `--setting-sources user` keeps the
product's own settings out, and `disableAllHooks` turns off the person's own
hooks: a hook runs as a shell command, outside the listed rights). A line allows a command by how it starts, one
command at a time: the coder's prompt tells it to run each command as the
plan and the stack write it, without pipes or `&&`, and that its rules come
before the person's own instructions about tools. `--output-format json`
makes Claude report the session's cost with its answer; the framework reads
the answer as text and keeps the cost (step 10). With Claude, each session
needs its line; make each fallback the read-only line, so a forgotten line
fails safe — the session stops, it is never given more:

```sh
# <product>/.env
QF_COMMAND_TO_START_AUTHOR_SESSIONS=claude --model {model} -p {prompt} --output-format json --permission-mode dontAsk --setting-sources user --settings '{"disableAllHooks":true}'
QF_COMMAND_TO_START_TESTER_SESSION=claude --model {model} -p {prompt} --output-format json --permission-mode dontAsk --setting-sources user --settings '{"disableAllHooks":true}' --allowedTools "Edit(./**)"
QF_COMMAND_TO_START_CODER_SESSION=claude --model {model} -p {prompt} --output-format json --permission-mode dontAsk --setting-sources user --settings '{"disableAllHooks":true}' --allowedTools "Edit(./**),Bash(python *),Bash(python3 *),Bash(git status *),Bash(git diff *),Bash(git log *),Bash(<each command of the stack> *)"
```

```sh
# ~/.aspice_agent_secrets/.env   (chmod 600)
QF_COMMAND_TO_START_REVIEW_SESSIONS=claude --model {model} -p {prompt} --output-format json --permission-mode dontAsk --setting-sources user --settings '{"disableAllHooks":true}'
QF_COMMAND_TO_START_REVIEWER_SESSION=claude --model {model} -p {prompt} --output-format json --permission-mode dontAsk --setting-sources user --settings '{"disableAllHooks":true}' --allowedTools "Read(//**/.framework/**),Edit(./.qf/reviews/**),Bash(git log *),Bash(git diff *),Bash(git show *),Bash(gh api *),Bash(gh pr view *),Bash(gh pr diff *),Bash(python */.framework/agent/read_config_tool.py *),Bash(python3 */.framework/agent/read_config_tool.py *),Bash(python */.framework/agent/load_skills_tool.py *),Bash(python3 */.framework/agent/load_skills_tool.py *),Bash(python */.framework/tools/classify_pull_request_tool.py *),Bash(python3 */.framework/tools/classify_pull_request_tool.py *),Bash(python */.framework/tools/post_review_tool.py *),Bash(python3 */.framework/tools/post_review_tool.py *)"
```

Replace `<each command of the stack>` with the first word of every command the
product's stack rows and verification plan declare (for example `pytest`,
`ruff`), one `Bash(... *)` each. The read-only line serves clarify and the
three describe sessions. The tester's `Edit(./**)` keeps it in its copy: it can
neither read nor write the product.

**With another LLM**, write one line per row of the table above, with the
flags its command-line tool has for those rights (its documentation names
them), and the key it reads, for example:

```sh
# <product>/.env
QF_COMMAND_TO_START_TESTER_SESSION=<its command> <its model flag> {model} <its flags for: write this folder only> {prompt}
OPENAI_API_KEY=<the key>
```

Check every line before the first session: a session given fewer rights than
its row stops with a refusal in its log (`.qf/sessions/<session>.log`, or the
watcher's line); one given more is the risk the table prevents.
Running the reviewer's side on a different LLM than the author's keeps the
review more independent: one model tends to miss what the same model missed.

### Step 9 — Hand over to the ASPICE Agent

The person starts the orchestrator, their own session, through the
framework's launcher in the product folder, so it loads the Archify skill.
First they add its line to the product's `.env` — with Claude:

```sh
# <product>/.env
QF_COMMAND_TO_START_ORCHESTRATOR_SESSION=claude --model {model} {prompt}
```

(with another LLM, its interactive command with `{model}` and `{prompt}`). Then they quit
the agent and start the launcher, in the product folder (`python3` where
that is the machine's name, step 2):

```sh
python .framework/tools/run_orchestrator_session_tool.py --root .
```

The launcher asks the session to follow `.framework/agent/run_aspice_agent.md`
and labels it with the product for the cost dashboard (step 10). After each
merged pull request, each finished task and each stage recorded as done, the
agent asks for a fresh session: a notification appears, the session ends, and
the window shows *PR #n merged.* or *Done: <the task>.*, then *A fresh session
starts in 15 s. Press any key to stay.* The fresh session reads the feature
document first and goes on where the last one stopped; a key keeps the ended
session for the agent's own resume (`claude --resume`) and starts none. A
session the person ends themselves stops the launcher, and so does a stop
signal (SIGTERM): it ends the session as on a restart and starts none.

From here the ASPICE Agent leads, stage by stage, starting with the customer's
wishes. Tell the person how the work runs from now on:

- **developer** starts the launcher in the product folder (above): a short
  session per pull request costs less than one kept for days, since every turn
  reads the whole conversation again.
- **reviewer-bot**: the reviewer agent posts its reviews from this account,
  in a session of its own, never the developer's. Once a working day, the
  developer starts the watcher in a second terminal in the product folder
  (with `python3` for `python` where that is the machine's name, step 2),
  giving the token to the watcher only, in one line — macOS (zsh or bash)
  and Linux:
  `QF_HOST_TOKEN="$(cat ~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>)" python .framework/tools/watch_reviews_tool.py --root .`
  — Windows (PowerShell):
  `try { $env:QF_HOST_TOKEN = Get-Content "$HOME\.aspice_agent_secrets\reviewer_bot_github_token\<owner>"; python .framework\tools\watch_reviews_tool.py --root . } finally { Remove-Item Env:QF_HOST_TOKEN }`
  — and leaves it running. The token then lives in the watcher and its
  reviewer sessions only: the terminal itself never holds it, the shell's
  history keeps the command, not the token, and it is gone when the watcher
  stops. It starts a fresh reviewer session for every new pull request
  head that waits for the reviewer, one at a time, each once, and writes one
  line per review, and a line every 5 minutes while one runs; a review stuck
  for 20 minutes is stopped. It also writes one line whenever a pull
  request's state changes, naming who acts next: *waits for CI*, *gates red:
  the author fixes them*, *waits for your review*, *ready to merge* — and
  warns when a head has no crossing sign after 10 minutes, since CI may not
  run. Its sessions start with the commands of `~/.aspice_agent_secrets/.env`
  (step 8). A reviewer never changes the work: its command gives it the
  rights of its row in step 8, no more. Each review runs in a copy of
  the pull request's head, so you
  and the developer go on working in the product folder. If that copy
  changes during a review anyway, the watcher shows **REVIEWER CHANGED THE
  WORK**, keeps the copy, and pauses until you have verified your LLM
  settings and typed `R`. When a review stops, it shows a banner, impossible to
  miss: **REVIEW STOPPED**, why, what to do, and the log; fix the cause, then
  type `R` and Enter to review that head again. A review stopped by the
  agent's usage limit is tried again on its own every 10 minutes. Ctrl+C ends it with the day's
  summary. Without the watcher, the developer starts the reviewer by hand: a
  second session with the token in `QF_HOST_TOKEN` and `GH_TOKEN`, asked to follow
  `.framework/agent/run_reviewer_agent.md` for that pull request.
- **End of the day**, in this order: send the launcher and the watcher a
  stop signal — macOS and Linux: `pkill -TERM -f run_orchestrator_session_tool`
  and `pkill -TERM -f watch_reviews_tool`, as the user that runs them (step 8);
  Windows: end the session in its window, Ctrl+C in the watcher's. The
  launcher ends its session, kept for the agent's own resume; the watcher
  starts no new review and gives a running one at most five minutes more,
  else it is reviewed again tomorrow. Then wait about 15 seconds, so the
  last cost numbers reach the monitoring (step 10), and only then stop its
  container and whatever else the day started.
- **reviewer** is called only where they can judge: CI posts the review in
  plain words as a comment and mentions them, and the agent opens it on its
  computer. On each feature's last pull request (the software tests) it is
  the results, checkpoint 4: each requirement that matters, its test told in
  plain words, and its result — *achieved* or *not achieved*. During the
  build it is only a question of what is wanted — a gap in a design that no
  requirement answers, a weakened test, a disagreement between the agents —
  and every change of `quality_framework_config.yaml` or `.gitmodules`. They tick one box per
  question, then **Review changes → Approve** — or **Request changes** with
  the reason. Only an approval reads the ticks: after changing a tick, they
  approve again. With nothing to tick, the comment says so: they only approve.
  They also decide each checkpoint on its pull request from branch
  `checkpoint/<n>` — the diagrams (1), the requirements (2), the stack (3)
  and the release (5), the last on behalf of the customer: **Approve**, or
  **Request changes** with the reason. The watcher opens the pull request for
  them; once they approve, the agent merges it, and after a release the
  GitHub Release opens on its own.
- **The agent merges**, never a person: only when the pull request's check
  **qf/merge** on its current head says *Ready to merge*, and exactly that
  head (`--match-head-commit`). While it says *Wait: …* it names what
  is still missing — the reviewer agent's approval, changes the reviewer
  agent requested (fix them and push), a review by the people
  of `review.people` with why they are asked, or red gates — and after any push or review it starts again at *Wait: gates
  running*. GitHub does not block the button: the sign is the rule.
- **Everyone**: every change reaches `main` through a reviewed pull request
  with passing gates. Never push to `main` directly and never rewrite it or
  any pushed branch (no force-push, no reset): a pull request behind `main`
  catches up by merging `main` into it, not by a rebase. CI flags a direct push, or a merge with red gates or
  missing reviews, and blocks the next release until an urgent approver
  accepts the change after the fact: a non-conformance issue names it, and
  they comment `/accept-delivery` on it (a revert alone does not clear it).
  CI catches a rewrite on the push itself.

The rules behind all of this are in `.framework/docs/ASPICE_agent_documentation.md`,
section *Starting a product*.

### Step 10 — Optional: cost monitoring

Only if the person wants to see what the LLM sessions cost. Nothing else
depends on it, and it can be added at any time.

Tell the person: a local Grafana shows the cost of the sessions now and
today, per tab and per model, from the numbers Claude Code sends; and a
ledger keeps what each session the framework starts cost — its pull request,
stage and kind — for the whole project. It is one container on their
computer, eight settings in the two `.env` files of step 8, the same
settings in their shell profile for their own session — Claude Code ignores
them in the product's `.claude/` files — and a status line there. The guide, for macOS,
Linux and Windows, is
[`.framework/monitoring/COST_MONITORING_FOR_PRODUCT_DEVELOPERS.md`](monitoring/COST_MONITORING_FOR_PRODUCT_DEVELOPERS.md).
The person follows it; the `.env` lines are theirs to add, as in step 8.

Step 10 is done only once a row has arrived. When the person has followed the
guide and started the agent again, the agent's own status line writes its
session's row as soon as it answers: run the check of *The cost of a stage*
in `.framework/monitoring/COST_MONITORING_COMMON_STACK.md`, in the product
folder. The newest row is kind `orchestrator`, with the product's name: tell
the person the setup works. No row: ask the person what the status line under
the prompt shows; `cost not recorded: <reason>` names what to fix, and the
guide's *When something goes wrong* says how. Check again after the fix.

### The approver_bot — optional

Only if the person wants an agent to take some of their decisions. Nothing
depends on it; without it the person decides everything, as before. Tell the
person what it is: an agent of its own — its own GitHub account, its own chat,
any LLM they choose — that decides in their place only within the modes they
allow. Checkpoints 1 to 3 (diagrams, requirements, stack), the settings and
the release stay theirs always. The other red lines — the architecture, a
weakened test, the results — stay theirs on a product of criticality high
(harm to people, money, safety or the law); on criticality standard, in
bot_decides_all, it decides them too from stage 4 on.

The agent prepares one pull request; the person does the rest:

1. *The agent:* copy `.framework/templates/approver_bot_config.yaml` to the
   product root and set `criticality` as the person says; add
   `review.approver_bot: <its account>` to `quality_framework_config.yaml`; draft
   `docs/approver_bot_intent-brief.md` — one ```` ```yaml approver_bot_intent_brief ````
   block (`approver_bot_intent_brief.v1`): the purpose, the priorities with an
   example each, the red lines and what the person always decides — from the
   wishes, the requirements, the answers to their questions and the decision
   records. The person corrects the brief and approves the pull request: it
   changes the settings, so only they can.
2. *The person:* create the approver_bot's GitHub account, as for the
   reviewer-bot (step 3): its own e-mail, **write** access, a token for the
   product's repository, saved as
   `~/.aspice_agent_secrets/approver_bot_github_token/<owner>`.
3. *The person:* with `approver_bot_memory: links_and_rag`, the local
   embeddings, once per machine — macOS `brew install ollama`, then
   `ollama serve` and `ollama pull nomic-embed-text` (Linux and Windows:
   https://ollama.com/download). With `links_only`, nothing.
4. *The person:* the chat's line in `~/.aspice_agent_secrets/.env`, with the
   rights its runbook needs and no more; add `--model <model>` to choose its
   LLM, which its records then name — with Claude:

```sh
QF_COMMAND_TO_START_APPROVER_BOT_SESSION=claude --model {model} {prompt} --permission-mode dontAsk --allowedTools "Read(//**),Bash(gh pr diff *),Bash(gh pr view *),Bash(python */.framework/tools/run_approver_bot_session_tool.py *),Bash(python3 */.framework/tools/run_approver_bot_session_tool.py *),Bash(python */.framework/tools/recall_approver_bot_memory_tool.py *),Bash(python3 */.framework/tools/recall_approver_bot_memory_tool.py *)"
```

5. *The person:* once a working day, in a terminal of its own, in the product
   folder (with Ollama running when the memory uses it):

```sh
python .framework/tools/run_approver_bot_session_tool.py --root .
```

   It asks which mode to run in, among those the file allows. Start with
   `bot_proposes_person_decides`: it posts its verdict with the records it
   rests on, and you approve. Once its verdicts match yours, add
   `bot_decides_routine` to `approver_bot_allowed_modes` in a pull request you
   approve, and later `bot_decides_all` (checkpoints 1 to 3). To take a
   decision back, comment `/approver_bot-overrule <why>` on its pull request;
   to keep one for yourself, `/approver_bot-ask-me`.

   The orchestrator's own choices in the product window go to it first: its
   lines on the card start with `┃ APPROVER_BOT`. You still answer them in
   the product window; in `bot_decides_routine` and `bot_decides_all` it
   decides the routine ones itself, and you overrule one by telling the
   orchestrator `overrule: <why>`.

## Upgrading an existing product

A product built with a framework before 5.0.0 keeps all its work: no gate and
no record changes, at whatever stage it is. Two things move — the independent
sessions take their LLM from a `.env`, and the reviewer token joins the one
folder of secrets.

The person can hand steps 1–4 to the agent in the product folder, with:

> Follow "Upgrading an existing product" of `.framework/QUICKSTART.md`, steps 1–4, to release `<tag>`.

Steps 5–8 are the person's: they touch the secrets, which the agent never
reads or writes.

**Before:** no session of the agent is running a stage, and the person stops
the watcher (Ctrl+C in its terminal).

**The agent, in the product folder:**

1. Like every change, the upgrade reaches the main branch through a pull
   request whose commits name its issue. Open the issue and the branch, from
   an up-to-date main:

   ```sh
   gh issue create --title "Upgrade the framework to <tag>" --body "QUICKSTART: Upgrading an existing product."
   git switch main && git pull
   git switch -c chore/framework-<tag>
   ```

2. Pin the framework at the release, and ignore `.env` — on a line of its own
   in `.gitignore`, if it is not there yet:

   ```sh
   git -C .framework fetch --tags
   git -C .framework checkout <tag>
   git add .framework .gitignore
   git commit -m "chore: framework <tag>, .env ignored #<issue>"
   git check-ignore .env   # prints .env
   ```

3. Write the product's `.env` with the command lines of step 8, "With Claude
   Code" or "With another LLM" as the person says — no key. In the coder's
   line, replace `<each command of the stack>` with the stack's commands (step
   8). Never commit it. Check that every author session resolves to its
   command, without starting one:

   ```sh
   python -c "import sys; sys.path.insert(0, '.framework'); from tools.start_session_tool import command_for, read_env; v = read_env('.env'); [print(s, command_for(s, v, '.env')('<prompt>')) for s in ('clarify', 'tester', 'coder')]"
   ```

   Each line shows the session's command; an error names the line missing.
   Where the machine's name is `python3`, run it as `python3`. If `yaml`
   cannot be imported, stop: the first Python on the `PATH` lacks the runtime,
   and the person fixes the `PATH` as step 2 says and starts you again — the
   coder's and the reviewer's sessions need it too.
4. Push the branch and open its pull request (`gh pr create`). Tell the person
   steps 5–8 — the watcher must run before the pull request can be reviewed —
   and wait for its review. Then merge it as every pull request
   (`run_aspice_agent.md`, "Every pull request").

**The person, as the user who runs the watcher:**

5. If the LLM of the product's `.env` needs a key, add it there with an
   editor (step 8).
6. Move the token into the folder of secrets:

   ```sh
   mkdir -p -m 700 ~/.aspice_agent_secrets
   mv ~/.aspice_agent_reviewer_bot_token ~/.aspice_agent_secrets/reviewer_bot_github_token
   ls ~/.aspice_agent_secrets/reviewer_bot_github_token   # shows <owner>
   ```

7. Write `~/.aspice_agent_secrets/.env` with an editor — the lines of step 8
   and the key its LLM needs — then `chmod 600 ~/.aspice_agent_secrets/.env`.
8. Start the watcher again with the line of step 9, in the product folder
   (`python3` for `python` where that is the machine's name): it
   no longer takes `--command`. If a line is missing it stops at once and
   names it; otherwise it reviews the upgrade's pull request — the first
   review on the new lines.
