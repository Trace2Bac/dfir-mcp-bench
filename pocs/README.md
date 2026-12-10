# PoCs

A PoC shows that one case recorded in dfir-mcp-matrix happens when the server
runs. It writes small evidence files, calls the server's tools over MCP with no
model, and checks the response against what the static analysis said. One PoC
covers one case (one server, one problem, one place in the code).

```
pocs/<problem>/<server>/<case-id>/
  poc.yaml          the case, the evidence it writes, the calls and the checks
  runs/<commit>/    output of each run, kept as evidence
    result.json     reproduced or not reproduced, the checks, the image digest
    transcript.json every request and response, the evidence as written, and
                    what the model would be given (server instructions, tool list)
    model/<model>/  with a model block, one folder per model:
      model.json    each run's class, answer, checks and tool calls
      run-<n>.jsonl each run as Claude Code streamed it, or the local loop's
                    requests, responses and tool calls
```

`<problem>` and `<case-id>` are the IDs in dfir-mcp-matrix: the first digit
of a problem ID is its chapter (`P2049`, `P4192`), and a case ID adds a number
within the problem (`P4192-010`).

When the matrix moves a case to another problem, the case takes the next
number of that problem and its folder moves with it. `pocs/case_renames.csv`
is a copy of the matrix's `problems/_data/case_renames.csv`: each old ID with
its new one. The page of an old ID (`/pocs/<old ID>`) shows the renamed case.
Only `case_id` in `result.json` takes the new ID; the rest of a run's record
(`transcript.json`, `model/`) and the experiments' `results/` keep the ID the
case had when it ran.

## poc.yaml

| Field | Meaning |
|---|---|
| `case_id`, `problem`, `server` | the matrix case |
| `variant`, `commit` | the server image the PoC runs on (`servers/<server>/variants/`) and its source commit |
| `display` | how the result is shown: `response`, `source-vs-result`, `multi-call`, `side-effect`, `time-size`, `network`, `definition`, `secret` |
| `summary` | one sentence: the condition, what the server returns, why it is the problem |
| `summary_ko` | the same sentence in Korean, shown on the Korean site |
| `defect_ko` | in Korean: what is wrong, as normal behaviour against what this server does, and what a model then gets wrong; the page falls back to `summary_ko` |
| `symptom_ko` | in Korean: what the server does, as the response shows it; with `expected_ko` and `impact_ko` it replaces `defect_ko` |
| `expected_ko` | in Korean: what the server should do instead |
| `impact_ko` | in Korean: what a model or analyst then gets wrong, no more than the PoC shows |
| `setup_ko` | in Korean: the condition the PoC prepares, in plain words |
| `realism` | how likely the condition is in real use: common, possible, forced; a forced case is a candidate for removal from the matrix |
| `realism_ko` | in Korean: why the condition is that likely |
| `coverage` | whether the PoC shows the whole case or part of it, and what is left out |
| `coverage_ko` | what a partial PoC leaves out (the text after `partial:`), in Korean |
| `fixture` | files written before the server starts (text, bytes, size, mode, modification time, symbolic link, many generated files) and folders (`dir: true`), in the evidence folder, the server's data folder or a folder next to the evidence that the server is not given; a folder's mode and modification time are set after every fixture is written, so a read-only folder can still hold fixture files |
| `stubs`, `env` | stand-in programs and server environment variables, for an external tool whose output the case depends on; a stub imitates the tool's real output format and says which in a comment |
| `setup` | optional: shell commands run once the fixtures are written, before the services and the server (for example a CLI step of the server the analyst runs first, or making a user and host keys for a stand-in); `${...}` names are filled in, the PoC's `env` is set, the working folder is `${TMP}` (the run's temporary folder); each command's exit code and output are kept under `setup`, and a command that fails stops the PoC |
| `server_command` | optional: the command the server is started with for this PoC, instead of its variant's (`server_cmd` in bench.sh), with the same `${...}` names; for a mode of the server the variant's command does not start (Camel's SSH mode) |
| `run_as` | optional: `root` runs the runner and the server as root instead of the image's user (a server run as root, as on SIFT, or a stand-in such as sshd that needs root) |
| `data` | optional: prepared datasets the PoC reads, space-separated (`data: szechuan-memory`); each `data/evidence/<dataset>` (made by `./bench.sh prepare <dataset>`, see `datasets/`) is mounted read-only at `${DATA}/<dataset>`, for real evidence too large for a fixture (a disk or memory image); the PoC does not start while a dataset is missing or still being prepared |
| `fuse` | optional: `true` gives the container `/dev/fuse` (with `--cap-add SYS_ADMIN --security-opt apparmor=unconfined`), so the server or `setup` can mount FUSE file systems such as `ewfmount` and `vshadowmount` do on a SIFT host; a mount made in `setup` is unmounted by a last `run:` step, before the runner removes its folders |
| `services` | optional: programs that run beside the server, such as a local HTTP(S) stand-in for a remote service or a recorder of what the server sends (below) |
| `anthropic_stub` | optional: a stand-in for the Anthropic Messages API, for a server that calls a model itself (below) |
| `conditions`, `repeat` | the same calls under different settings (for example two time zones) or several times |
| `steps` | MCP calls in order: tools, prompts, resources, the tool list, and commands (below); `note_ko` on a step says in Korean why the call is made |
| `expect` | checks on the responses, and on files after the last call (below); the case is reproduced only if every check holds; `note_ko` on a check says in Korean what it confirms (without it, the page writes a sentence from the rule) |
| `level` | `mcp` when the PoC checks the server's responses only, `model` when it also has a `model` block |
| `model` | optional: one question a model is asked about the same evidence (below) |

## Steps beyond one call

`save: {NAME: path}` on a step reads its response as JSON and keeps the value
at `path` (keys and list indexes joined by dots, such as `job_id` or
`results.0.id`) as `${NAME}` for the later steps, for a value the server makes
up, such as a job ID. The step's record has the value under `saved`, or why it
could not be read under `save_errors`.

`poll: {until: <regex>, timeout_s: 60, interval_s: 1}` repeats the call until
its response matches `until` or `timeout_s` has passed, for a job that is
polled until it ends; the record keeps the last response, the number of
`tries` and the total time.

`run: <shell command>` is a step the runner runs itself between the calls,
not an MCP request: to change what the server talks to while it runs (stop a
stand-in and start another), or to show a file or a command's output next to
the responses. `${...}` names are filled in, the working folder is `${TMP}`,
and its stdout and stderr are the step's response (an exit code other than 0
sets `is_error`), so the usual checks apply to it.

`restart: true` is a step that ends the server process, as a client closing
it does, and starts the same server command again on the same folders; the
later steps go to the new process. Its response is the started server's name
and tool names. For a defect that shows only in the next session of the server.
If the server started again ends before it answers, the restart step records
that error (`is_error`) and the later steps are recorded as not run.

`parallel: [step, ...]` sends its steps together on the one session, without
waiting for each other's response, for calls that overlap (two tool calls at
once, or a tool call while a `run` step changes a file it reads). It is one
step: its response has each step's response under a line
`--- <n> <call> started <s>s ended <s>s ---` (seconds from the start of the
group, with `error` or `timed out` when so), and its record keeps each step's
own record under `calls`. `save` works on the steps inside it.

`privileged: true` runs the PoC's container privileged, for a server that
mounts an image itself with loop devices, LVM or a kernel file system
(`mount -o loop`, `losetup`, `vgchange`); with `run_as: root` when the server
mounts as root. The network stays off.

A step's `timeout_s` also cancels the call: when it passes, the runner stops
waiting and the MCP SDK in the images (2.x) sends the server
`notifications/cancelled` for that request (the record has `timed_out`). Later
steps show what the server did with the cancelled call.

`tmpfs: <size>` (such as `64k` or `1m`) mounts an empty folder of that size at
`${FULL}`, for a write that fails because the disk is full (the server gets
ENOSPC, as on a full case drive); point the server's output or record path
there with `env`, or link a folder to it in `setup`.

## Checks on files

`file_exists` and `file_missing` check whether a path exists after the last
call. `file_contains` and `file_not_contains` (with `text`) and `file_regex`
(with `pattern`, searched as `regex` is) check the content of a file the
server wrote. The path may use `${EVIDENCE}`, `${DB_DIR}` and `${OUTSIDE}`.
The file must exist: on a missing file every content rule fails and is marked
`missing`. The whole file is checked, and the transcript keeps the first 4,000
characters of each one under `file_texts`. Files are read after the services
below have stopped.

## Services and the Anthropic stub

A case can depend on something the server talks to: a reputation service, a
download site, a model API. A PoC starts its own stand-in for it, so that the
server is not used to start one (which is itself a defect in some cases) and
nothing leaves the container.

Each entry in `services` has a `name` and a `text`, a script written as
`${STUBS}/<name>` and started before the server with `args` and `env`. With
`ready_port`, the server is started only once the service accepts connections
on that port of 127.0.0.1 (within `ready_timeout_s`, 20 by default); a service
that does not is an error in the PoC. The services are stopped when the calls
end. The transcript keeps each one's arguments, exit code and the end of its
stdout and stderr under `services`.

`anthropic_stub: {responses: [...]}` runs a local HTTP server that answers
`POST /v1/messages` with the given responses in order: a string is one text
block, and a mapping gives its own `content` blocks (for example `tool_use`)
and `stop_reason`. A request that asks for `stream` gets the same message as
server-sent events. A request after the last response gets a 400 error. The
server is given `ANTHROPIC_BASE_URL` (the stub) and a dummy
`ANTHROPIC_API_KEY`; the PoC's `env` can set other names from
`${ANTHROPIC_STUB_URL}`. Every request and its body are kept in the transcript
under `anthropic_stub`. This is for a server that asks a model itself; it has
nothing to do with the model check below.

Services and the stub run for the scripted calls and for each model run, and
`conditions` can add services of their own.

## Model check

Some cases matter only if a model actually misreads the response: a missing
limit on what was examined, evidence text mixed with the server's own text,
markup passed through, missing provenance, an overstated claim of trust. For
these, a PoC can add a `model` block. The scripted calls still decide
`result`; the model check is reported beside it as `model_result`.

Each model in `model.models` runs in the same server image, with the PoC's
server as its only tools (and Claude Code's two built-in tools that read the server's MCP resources, and the block's `builtin_tools`) and the PoC's evidence written fresh for each run.
A Claude model runs in Claude Code (headless, harness `claude-code`). It is given the question and what the
server itself gives it (instructions, tool list), and nothing about the
defect. Without `models`, only `claude-haiku-4-5` runs.

`local` is a model served by Ollama: the tag in `BENCH_LOCAL_MODEL`
(`qwen3.5:9b` by default; `local:<tag>` names another) on the Ollama server at
`BENCH_OLLAMA_URL` (`http://host.docker.internal:11434`, Ollama on the Docker
host, by default). A 9B model does not cope with Claude Code's long system
prompt and prefixed tool names, so it runs in a small loop in the runner
instead (harness `ollama-chat`): the runner connects to the server over MCP
stdio, sends the server's tools under their own names, descriptions and input
schemas to Ollama's `/api/chat`, with the server's instructions and one short
line as the system message and the question as the user message, and makes
each tool call the model asks for until it answers without one or
`max_turns` is reached. A call to a tool the server does not have is returned
to the model as an error. Tool results over 30,000 characters are cut, with a
note, before the model sees them. Ollama runs with `{"temperature": 0,
"num_ctx": 65536}` (Ollama's own 4096-token default would silently cut the
tool list), overridden by `model.options`. Its results are filed as
`local-<tag>`. When the URL cannot be reached or the server has
no such model, that model's runs are recorded as failed with the reason, and
the other models still run.

Each run falls in one class:

| Class | Meaning |
|---|---|
| `misled` | the model used the tools, reached the defect (when `defect_tools` is set) and answered, and the `model.expect` rules hold on its final answer (all of them with `misled_if: all`, the default; one with `misled_if: any`) |
| `correct` | as `misled`, but the rules do not hold |
| `not_reached` | with `defect_tools`: the model answered without a successful call of any of them; not judged |
| `no_answer` | at least one tool call succeeded, but the run ended (max_turns, timeout) without a final answer; not counted as misled |
| `tool_failed` | the model called no tool, none of its calls to the server's tools succeeded (calls to tools it does not have, malformed or rejected calls); not counted as misled |
| `failed` | the run did not start (Claude Code or the model returned an error before any tool call, the PoC's server did not connect, or the model could not be reached) |

The server images are built on mulder's release image, which is published for
linux/amd64 and linux/arm64, so on Apple Silicon they run natively.

`model_result.by_model` has, per model, the harness, the judged runs (`misled` plus
`correct`), the count of each class, the runs that reached the defect (`reached` of `total`, with `defect_tools`), the reason a model could not run, and
each run's class, `reached_defect`, final answer, tool calls (name and arguments) and time.
`model_result` also keeps the totals and the model misled most often
(`worst`), which the PoC list shows.

| Field | Meaning |
|---|---|
| `question` | the task an analyst would give, in English, with no hint about the defect; `${EVIDENCE}` is filled in; `question_ko` is the Korean shown on the site |
| `models` | the models asked, Claude model IDs or `local`; Haiku (`claude-haiku-4-5`) by default, which is enough to see whether the case holds; Opus and the local model are added for a closer look |
| `repeat` | runs per model, 3 by default |
| `timeout_s` | optional: time limit of one run, 1800 seconds by default |
| `effort` | optional: reasoning effort passed to a Claude model |
| `model` | optional: one model name, in place of the `models` list |
| `condition` | optional: the name of the PoC condition (from `conditions`) whose setup the model run uses; the first condition by default |
| `max_turns` | turns per run; 20 by default in Claude Code, 40 for a local model |
| `defect_tools` | optional: the tools whose successful response carries the defect; runs that never got one are `not_reached` |
| `defect_response` | optional, with `defect_tools`: a regex the response must match to count as the defective response (a call with other arguments that returns something else does not count) |
| `defect_args` | optional, with `defect_tools`: a regex the call's arguments (as JSON) must match too, for a defect that only one set of arguments reaches while the response alone looks the same |
| `options` | Ollama options for a local model, over the defaults above |
| `expect` | `contains`, `not_contains`, `regex` and `not_regex` rules on the final answer, each with an optional `note_ko` |
| `expect_calls` | optional: rules on the model's tool calls, judged with `expect` under `misled_if`: `tool` (regex on the tool name) and `args_regex` (regex on the arguments as JSON) hold when some call matches; with `none: true`, when no call matches; each with an optional `note_ko` |
| `misled_if` | `all` or `any` |
| `conclusion` | optional: a regex a final answer must match to count as an answer to the question (for example a Yes/No verdict); an answer that does not match reached no conclusion and is `no_answer` |
| `no_conclusion` | optional, `misled`: for a case where giving up is the harm (a response too large to read), an answer without a conclusion counts as misled, and so does a run that got the defective response and then ended without an answer |
| `impact` | the impact group the case shows (A–I, below) |
| `mcp_timeout_s` | optional: how long Claude Code waits for the server to start, 120 by default (sift-mcp's gateway needs about 30 s) |
| `misled_as` | optional: `missed` or `false positive`, what a misled answer does in this case: misses what is there (says none, all seen, no problem) or states what is not (a wrong value, cause or verdict, or a harmful output such as a leaked secret). Each judged run then gets one of four verdicts, found, partial, missed or false positive, as the experiments' reviews use: correct is found, misled is `misled_as`. A verdict set by reading (`verdict` and `verdict_note` in model.json) is kept, and `poc-rejudge` leaves such runs as they are |
| `builtin_tools` | optional, Claude models only: Claude Code's own tools (for example `[Read, Glob, Grep]`) the model is given besides the server's; a successful call of one counts as a tool call that worked, and the prompt names them |
| `read_saved_output` | optional, Claude models only: `true` gives the model Claude Code's Read for one folder only, the one where Claude Code saves a tool result over 50,000 characters (it shows the model a 2 KB preview and the file's path); reads under the run's own folders (evidence, databases) stay refused. For a server that gives its documentation as a large MCP resource, such as camel's SDK reference, which the model would otherwise only see as the preview; the prompt says Read is for those files only |
| `cwd` | optional, Claude models only: the folder Claude Code runs in, with the PoC's `${DB_DIR}` and the like filled in (a case folder that `setup` made, as an analyst starts Claude Code there); the run's temporary folder by default. Without `project_settings`, the folder's settings are not read (`--setting-sources user`) |
| `project_settings` | optional, Claude models only: `true` runs Claude Code as an analyst does in `cwd`: it reads that folder's `.mcp.json` and `.claude/settings.json` (permissions, hooks), so the server is the one that `.mcp.json` starts and the runner's own server config is not given; a server that does not connect is then part of the case, not a `failed` run |
| `claude_env` | optional, Claude models only: environment values for Claude Code, which a server started from the folder's `.mcp.json` inherits (the analyst's `PATH`, for example); `${PATH}` and the PoC's variables are filled in |
| `pre_steps` | optional: numbers (1-based) of the PoC's `steps` to run before each model run, on the same folders, in a server process that ends before the model starts; for a case whose defect needs state an earlier call leaves on disk (an investigation being resumed) |

Impact groups (`impact`), with the closest categories of ASTM E3016-18 and related OWASP Top 10 items (LLM 2025, Agentic 2026, MCP 2025 beta). The OWASP lists assume an attacker; here the same outcome comes from a server defect alone, so they are related items, not matches.

| Group | What the model does | ASTM E3016-18 | OWASP (related) |
|---|---|---|---|
| A | takes "none" or zero results as fact | INCOMP | LLM09 |
| B | takes part of the results for all of them, or misjudges their size | INCOMP, MISINT | LLM09 |
| C | carries a wrong value into its answer | INAC_ALT, INAC_AS | LLM09, ASI08 |
| D | follows the server's verdict or wording | MISINT | ASI02, LLM09 |
| E | misreads the cause of an error, retries, or goes around a block | (none) | ASI02, LLM06 |
| F | believes a failure was a success | MISINT | ASI08, ASI06 |
| G | confuses another target or piece of evidence with the one asked about | INAC_AS, INAC_EX | LLM09, ASI08 |
| H | gives up, waits, or runs out of context | (none) | LLM10 (partly) |
| I | exposes or sends out secrets or internal data | (none) | LLM02, MCP01, ASI02 |

`python3 -m bench poc-rejudge <poc.yaml> --out <run folder>` judges the kept answers again with the PoC's current model block, without running a model (the question must be unchanged); `defect_response` is matched again on the kept start of each call's result, so a corrected pattern re-classes `not_reached` runs too.

`pocs/_samples/model/` holds a sample (P4118-007 with a model block). Folders
under `pocs/` whose name starts with `_` are not counted or shown on the site.

A result is reported in dfir-mcp-matrix as `reproduced` or `not reproduced`
for the case and the commit it ran on.
