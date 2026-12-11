import fs from 'fs';
import path from 'path';
import YAML from 'yaml';
import type {LoadContext, Plugin} from '@docusaurus/types';
import {readCaseRenames, readPocs, summarizePoc, visible, type PocData} from './poc-data';

// Reads experiments/, cases/, datasets/ and servers/<server>/ (variants,
// patches) at build time and adds one page per experiment (/experiments/<id>),
// per case (/cases/<id>), per patch (/patches/<server>/<name>) and per PoC
// (/pocs/<case-id>, read in poc-data.ts). The list pages get a short summary of each through global
// data. Nothing is fetched in the browser.

// Tool output in transcripts is cut to this length on the site; the full
// text stays in results/ and is linked from each run.
const MAX_RESULT_CHARS = 6000;

export type Question = {
  id: string;
  text: string;
  expect: {all?: string[]; any?: string[]; none?: string[]; min?: number};
  reviewOnly?: boolean; // left to a reviewer: no expected facts
  source?: string; // the dataset question it is taken from, e.g. "NIST Q31"
  // harness: poc - who answers it: the PoC's scripted calls (`questions`) or a
  // model asked the PoC's model question (`model_questions`).
  asked?: 'scripted' | 'model';
};
export type Variant = {
  label: string;
  name: string;
  note: string;
  baseImage: string;
  ref: string;
  patches: string;
  upstream: {slug: string; pr?: number}[]; // changes already upstream that its commit includes (patches.yaml)
  server: string; // the folder under servers/
  repo: string; // the server's GitHub repository, e.g. calebevans/mulder
};
export type Event = {t: number; kind: string; [key: string]: unknown};
export type Review = {
  reviewer?: string;
  reviewed_at?: string;
  questions: Record<string, {verdict: string; note?: string}>;
  // Contradicted claims stated as fact outside the questions; they count as false positives.
  extra_false_positives?: string[];
};
export type Run = {
  run: number;
  path: string; // results/<case>/<label>/<model>/run-<n>
  info: Record<string, any>;
  score: Record<string, any> | null; // scripted runs only; model runs are judged by review
  answer: string;
  // The answer to each question, read from the answer's "Q<n>:" lines; empty
  // when the answer has none (a report without a questions section).
  answers: Record<string, string>;
  events: Event[];
  review: Review | null; // human review (review.yaml), null when not reviewed
  // Why the run was left unjudged (review.yaml `not_judged`), for a PoC's model runs.
  unjudged?: string;
  // harness: poc - the files the experiment keeps after the run (keep_files), such as a call record.
  files?: {name: string; text: string | null}[];
};
export type Group = {label: string; model: string; runs: Run[]};
export type CaseInfo = {id: string; name: string; title: string; purpose: string; dataset?: string; answersSource?: string};
export type ExperimentData = {
  number: number;
  code: string; // EXP-001
  id: string;
  title: string;
  server?: string;
  status: string;
  change: string;
  links: string[];
  harness?: string;
  // What the scripted questions are answered from: 'tool output' (the default) or 'call record'.
  answeredFrom: string;
  models: string[];
  conclusion: string;
  // How the answers are judged, written before the runs.
  criteria: string;
  case: CaseInfo;
  tools: string[];
  // claude-code: harness_options.tools limits the agent to these tools
  toolsLimited: boolean;
  instruction: string;
  questions: Question[];
  variants: Variant[];
  // label_groups: how the site groups and names the labels; empty when not given.
  labelGroups: {name: string; labels: {label: string; name: string}[]}[];
  groups: Group[];
};
export type ExperimentSummary = {
  number: number;
  code: string;
  id: string;
  title: string;
  status: string;
  caseId: string;
  caseName: string;
  server: string;
  problem: string; // the matrix problem of a PoC case (P4117), empty for the other cases
  models: string[]; // empty: scripted runs only
  labels: string[];
  groups: {label: string; model: string; runs: number; turns: number | null}[];
};

export type CaseData = {
  id: string;
  name: string;
  title: string;
  purpose: string;
  answersSource?: string;
  evidence: string; // folder under data/evidence/, /evidence/<folder> in the container
  briefing: string; // what the model is told about the case (briefing.md)
  dataset: {
    id: string;
    title: string;
    source?: string;
    contributor?: string;
    answers?: string;
    prepare?: string; // the script that fetches or builds the evidence
    notes: string;
    files: {name: string; note: string}[];
    // The dataset's own questions, when it publishes some; `used` names the
    // case question taken from one.
    questions: {source: string; text: string; used?: string}[];
  } | null;
  questions: Question[];
  experiments: {code: string; id: string; title: string; status: string; models: string[]}[];
};
export type Upstream = {
  repo: string; // e.g. calebevans/mulder
  pr?: number;
  issue?: number;
  status: 'proposed' | 'merged';
  merged?: string; // merge commit
  mergedAt?: string;
};
export type PatchData = {
  slug: string; // the page path under /patches/: <server>/<the patch file name without .patch, or the entry's key>
  name: string; // file name, or the key of a change already upstream
  kind: 'patch' | 'upstream'; // a patch in patches/, or a change already in the upstream server
  server: string;
  upstream?: Upstream; // the pull request, once there is one
  title: string;
  summary: string;
  changes: string[]; // one line per change
  knownIssues: string;
  diff: string;
  files: {path: string; added: number; removed: number}[];
  added: number;
  removed: number;
  variants: string[]; // variants that apply it
  experiments: {code: string; id: string; title: string; labels: string[]}[];
};
export type PatchSummary = Omit<PatchData, 'diff' | 'summary' | 'knownIssues'> & {experimentCodes: string[]};
const localizedList = (obj: any, key: string, locale: string): string[] => {
  const value = (locale !== 'en' && obj?.[`${key}_${locale}`]) || obj?.[key];
  return Array.isArray(value) ? value.map(String) : [];
};
export type CaseSummary = {id: string; name: string; title: string; questions: number; experiments: string[]};

const readJson = (p: string) => JSON.parse(fs.readFileSync(p, 'utf8'));

// The repository of each server under servers/, for commit links.
const SERVER_REPOS: Record<string, string> = {
  mulder: 'calebevans/mulder',
  findevil: 'marlyocat/findevil',
  trudi: 'nebulae/trudi',
};

// The servers with variants: servers/<server>/variants/.
function servers(root: string): string[] {
  const dir = path.join(root, 'servers');
  return fs.readdirSync(dir).filter(s => fs.existsSync(path.join(dir, s, 'variants')));
}

// The server a variant belongs to; variant names are unique across servers.
function variantServer(root: string, name: string): string {
  return servers(root).find(s => fs.existsSync(path.join(root, 'servers', s, 'variants', `${name}.env`))) ?? 'mulder';
}

function readVariant(root: string, label: string, name: string, locale = 'en'): Variant {
  const server = variantServer(root, name);
  const file = path.join(root, 'servers', server, 'variants', `${name}.env`);
  const text = fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
  // KEY=value or KEY="value with spaces", as the shell reads the file.
  const get = (key: string) => {
    const m = text.match(new RegExp(`^${key}=(?:"([^"]*)"|([^\\s#]*))`, 'm'));
    return m?.[1] ?? m?.[2] ?? '';
  };
  // The comment lines are the note; lines starting "# ko:" are its Korean
  // version, used on Korean pages when present.
  const comments = text.split('\n').filter(l => l.startsWith('#'));
  const ko = comments.filter(l => /^#\s?ko:/.test(l)).map(l => l.replace(/^#\s?ko:\s?/, ''));
  const en = comments.filter(l => !/^#\s?ko:/.test(l)).map(l => l.replace(/^#\s?/, ''));
  const note = (locale === 'ko' && ko.length ? ko : en).join(' ');
  return {
    label,
    name,
    note,
    baseImage: get('BASE_IMAGE'),
    ref: get('REF'),
    patches: get('PATCHES'),
    upstream: upstreamChanges(root, server, name),
    server,
    repo: SERVER_REPOS[server] ?? '',
  };
}

// The upstream changes (patches.yaml entries with a `diff`) that list this variant.
function upstreamChanges(root: string, server: string, variant: string): {slug: string; pr?: number}[] {
  const file = path.join(root, 'servers', server, 'patches.yaml');
  if (!fs.existsSync(file)) return [];
  const meta = YAML.parse(fs.readFileSync(file, 'utf8')) ?? {};
  return Object.entries<any>(meta)
    .filter(([name, m]) => !name.endsWith('.patch') && m?.diff && (m.variants ?? []).map(String).includes(variant))
    .map(([name, m]) => ({slug: `${server}/${name}`, pr: m.upstream?.pr != null ? Number(m.upstream.pr) : undefined}));
}

// Same rule as the runner: a review counts only when every question has a verdict.
function readReview(dir: string): Review | null {
  const file = path.join(dir, 'review.yaml');
  if (!fs.existsSync(file)) return null;
  const data = YAML.parse(fs.readFileSync(file, 'utf8')) ?? {};
  const questions = data.questions ?? {};
  const complete = Object.keys(questions).length > 0 && Object.values<any>(questions).every(q => q?.verdict);
  return complete ? (data as Review) : null;
}

// The answer per question from "Q<n>:" lines (also "Case Q<n>:", "**Q<n>.**",
// "**Q<n> - Short title:**" and ranges such as "Q28-Q30:"). An answer runs on until a blank line or a
// heading. When the text has a "Case Questions" section, only that section is
// read, since a mulder report has its own numbered questions earlier on.
export function splitAnswers(text: string, questions: {id: string; text?: string}[]): Record<string, string> {
  const ids = questions.map(q => q.id);
  const lines = text.split('\n');
  const section = lines.map((l, i) => (/^\W*#*\W*case questions/i.test(l) ? i : -1)).filter(i => i >= 0).pop();
  const body = section === undefined ? lines : lines.slice(section + 1);
  const label =
    /^[\s*_#>-]*(?:case\s*)?(q\d+)(?:\s*[-\u2013]\s*(?:case\s*)?(q\d+))?(?:\s*[-\u2013]\s+[^:*\n]{1,80}[\s*_]*:|[\s*_]*[:.)])[\s*_]*(.*)$/i;
  const order = ids.map(i => i.toLowerCase());
  // When the questions are labelled "Case Q<n>", as the briefing asks, other
  // "Q<n>" lines (a report's own sections) are part of an answer, not labels.
  const caseLabels = body.some(l => /^[\s*_#>-]*case\s*q\d+/i.test(l));
  const answers: Record<string, string> = {};
  let current: string[] = [];
  // Set while the answer so far only repeats the question ("Q1: **What ...?**"),
  // so a blank line before the answer itself does not end it.
  let echoOnly = false;
  for (const line of body) {
    const m = caseLabels && !/^[\s*_#>-]*case\s*q\d+/i.test(line) ? null : label.exec(line);
    if (m && order.includes(m[1].toLowerCase())) {
      const first = order.indexOf(m[1].toLowerCase());
      const last = m[2] && order.includes(m[2].toLowerCase()) ? order.indexOf(m[2].toLowerCase()) : first;
      current = ids.slice(first, Math.max(first, last) + 1);
      for (const id of current) answers[id] = m[3];
      // Nothing yet, or only the question: the answer starts after a blank line.
      echoOnly = !m[3].trim() || /\?[\s*_]*$/.test(m[3]);
    } else if (current.length && echoOnly && !line.trim()) {
      continue;
    } else if (current.length && (!line.trim() || /^\s*#/.test(line) || /^---/.test(line))) {
      current = [];
    } else if (current.length) {
      for (const id of current) answers[id] += `\n${line}`;
      echoOnly = false;
    }
  }
  // Many answers repeat the question first ("Q1: **What is ...?** The hash is ..."); drop it.
  const flat = (s: string) => s.replace(/\*/g, '').replace(/\s+/g, ' ').trim();
  for (const q of questions) {
    if (answers[q.id] === undefined) continue;
    let a = flat(answers[q.id]);
    // The text up to its last "?" near the question's length is an echo when it
    // shares most of the question's first words ("Perform an ..." for "Perform a ...").
    const end = a.lastIndexOf('?', flat(q.text ?? '').length + 15);
    if (end > 0) {
      const words = (s: string) => s.toLowerCase().split(/\W+/).filter(Boolean).slice(0, 6);
      const asked = words(q.text ?? '');
      const shared = words(a.slice(0, end)).filter(w => asked.includes(w)).length;
      if (asked.length && shared >= Math.min(4, asked.length)) a = a.slice(end + 1).trim();
    }
    answers[q.id] = a;
  }
  return answers;
}

function readRun(root: string, dir: string, questions: {id: string; text?: string}[]): Run {
  const events = fs
    .readFileSync(path.join(dir, 'transcript.jsonl'), 'utf8')
    .split('\n')
    .filter(Boolean)
    .map(line => JSON.parse(line) as Event)
    .map(e => {
      if (typeof e.result !== 'string') return e;
      // Control characters as \xNN, as on the PoC pages.
      const result = visible(e.result);
      return result.length > MAX_RESULT_CHARS
        ? {...e, result: `${result.slice(0, MAX_RESULT_CHARS)}\n[cut on the site: ${e.result.length} characters in results/]`}
        : {...e, result};
    });
  return {
    run: Number(path.basename(dir).replace('run-', '')),
    path: path.relative(root, dir),
    info: readJson(path.join(dir, 'run.json')),
    score: fs.existsSync(path.join(dir, 'score.json')) ? readJson(path.join(dir, 'score.json')) : null,
    answer: fs.readFileSync(path.join(dir, 'answer.md'), 'utf8'),
    // The report's own text for each question; a report that labels them
    // "Q<n>" without "Case" is split the same way.
    answers: splitAnswers(fs.readFileSync(path.join(dir, 'answer.md'), 'utf8'), questions),
    events,
    review: readReview(dir),
    unjudged: notJudged(dir),
  };
}

// review.yaml `not_judged`: a run the reviewer left without verdicts, and why
// (a PoC's model run that never called the tool the defect is in, say).
function notJudged(dir: string): string | undefined {
  const file = path.join(dir, 'review.yaml');
  if (!fs.existsSync(file)) return undefined;
  const why = (YAML.parse(fs.readFileSync(file, 'utf8')) ?? {}).not_judged;
  return why ? String(why) : undefined;
}

// English fields are the default; on the Korean site a `<field>_ko` value is
// shown when present. Scoring and model prompts always use the English text.
function localized(obj: any, key: string, locale: string): string {
  const value = (locale !== 'en' && obj?.[`${key}_${locale}`]) || obj?.[key];
  return String(value ?? '').trim();
}

// The models an experiment uses: those its harness options name (planner,
// executor, analyst, or one model) and the model folders of its runs, which
// may hold runs made with another model. Empty when it only has scripted runs.
function experimentModels(exp: any, groups: Group[]): string[] {
  const options = exp.harness_options ?? {};
  const named: string[] = options.models ? Object.values<string>(options.models) : options.model ? [options.model] : [];
  const used = groups.map(g => g.model).filter(m => m !== 'scripted' && m !== 'default');
  return [...new Set([...named, ...used])];
}

// An experiment with `harness: poc` runs a matrix PoC (`poc: <case-id>`) in
// place of a case; its page shows the PoC's summary where a case's would go.
function pocAsCase(root: string, id: string): any {
  const pocs = path.join(root, 'pocs');
  for (const problem of fs.readdirSync(pocs)) {
    if (problem.startsWith('_') || !fs.statSync(path.join(pocs, problem)).isDirectory()) continue;
    for (const server of fs.readdirSync(path.join(pocs, problem))) {
      const file = path.join(pocs, problem, server, id, 'poc.yaml');
      if (!fs.existsSync(file)) continue;
      const poc = YAML.parse(fs.readFileSync(file, 'utf8'));
      return {name: `PoC ${id}`, title: `PoC ${id}`, purpose: poc.summary, purpose_ko: poc.summary_ko, questions: []};
    }
  }
  return {name: `PoC ${id}`, title: `PoC ${id}`, questions: []};
}

// harness: poc - each label's latest PoC run (results/<label>/poc/run-<n>/) is
// shown as a scripted run. The experiment's `questions` are the questions: one
// passes when every defect check it lists fails (the defect's scene is gone),
// and those checks are its facts. Without `questions`, each defect check is one.
// The normal checks are judged by bench.sh, not shown. The PoC's steps become
// tool calls.
function readPocRuns(root: string, id: string, exp: any, locale: string): {questions: Question[]; groups: Group[]} {
  const defectList: number[] = exp.defect_checks ?? [];
  const ko = locale !== 'en';
  const asked: {id: string; text: string; checks: number[]}[] = (exp.questions ?? []).map((q: any) => ({
    id: String(q.id),
    text: localized(q, 'text', locale),
    checks: (q.checks ?? []).map(Number),
  }));
  const groups: Group[] = [];
  let questions: Question[] = asked.map(q => ({id: q.id, text: q.text, expect: {}}));
  for (const [label, variant] of Object.entries<string>(exp.variants ?? {})) {
    const dir = path.join(root, 'experiments', id, 'results', label, 'poc');
    const runs = fs.existsSync(dir)
      ? fs
          .readdirSync(dir)
          .filter(d => /^run-\d+$/.test(d) && fs.existsSync(path.join(dir, d, 'result.json')))
          .sort((a, b) => Number(a.slice(4)) - Number(b.slice(4)))
      : [];
    if (!runs.length) continue;
    const runDir = path.join(dir, runs[runs.length - 1]);
    const result = readJson(path.join(runDir, 'result.json'));
    const checks: any[] = result.checks ?? [];
    const holds = (n: number) => Boolean(checks[n - 1]?.ok ?? checks[n - 1]?.passed);
    const noteOf = (n: number) => {
      const c = checks[n - 1] ?? {};
      return visible(String((ko && c.note_ko) || c.note || c.note_ko || c.contains || c.regex || `check ${n}`));
    };
    const qs = asked.length ? asked : defectList.map(n => ({id: `C${n}`, text: noteOf(n), checks: [n]}));
    if (!questions.length) questions = qs.map(q => ({id: q.id, text: q.text, expect: {}}));
    const scored = qs.map(q => {
      const gone = q.checks.filter(n => !holds(n)).length;
      return {
        id: q.id,
        passed: q.checks.length > 0 && gone === q.checks.length,
        missing: q.checks.filter(n => holds(n)).map(noteOf),
        any_matched: [],
        forbidden_found: [],
        required_tools_not_called: [],
        facts_found: gone,
        facts_total: q.checks.length,
      };
    });
    const passedN = scored.filter(q => q.passed).length;
    const factsFound = scored.reduce((a, q) => a + q.facts_found, 0);
    const factsTotal = scored.reduce((a, q) => a + q.facts_total, 0);
    const transcript = fs.existsSync(path.join(runDir, 'transcript.json')) ? readJson(path.join(runDir, 'transcript.json')) : {};
    const attempt = transcript.attempts?.[transcript.attempts.length - 1];
    const steps: any[] = attempt?.runs?.[attempt.runs.length - 1]?.steps ?? [];
    let t = 0;
    const events: Event[] = steps.map(s => {
      t += Number(s.seconds ?? 0);
      const tool = s.call ?? (s.restart ? 'restart' : s.run !== undefined ? 'run' : 'step');
      const raw = String(s.response?.text ?? '');
      // Control characters as \xNN, as on the PoC pages: a tool that read binary data
      // (a registry hive, a UTF-16 string) otherwise puts them in the page's HTML.
      const text = visible(raw);
      return {
        t: Math.round(t * 1000) / 1000,
        kind: 'tool_call',
        tool,
        args: s.args ?? (s.run !== undefined ? {command: s.run} : {}),
        is_error: Boolean(s.response?.is_error),
        result: text.length > MAX_RESULT_CHARS ? `${text.slice(0, MAX_RESULT_CHARS)}\n[cut on the site: ${raw.length} characters in results/]` : text,
      };
    });
    const calls = events.filter(e => e.tool !== 'restart');
    const info = {
      case: `poc ${exp.poc}`,
      label,
      variant,
      model: null,
      started: result.ran_at,
      run_id: Number(runs[runs.length - 1].slice(4)),
      end_reason: 'scripted',
      turns: 0,
      seconds: Math.round(t * 10) / 10,
      tool_calls: calls.length,
      tool_errors: calls.filter(e => e.is_error).length,
      wrong_claims: 0,
      tools_called: [...new Set(calls.map(e => String(e.tool)))].sort(),
      score: `${passedN}/${scored.length}`,
      facts: `${factsFound}/${factsTotal}`,
      poc_result: result.result,
      image_id: result.image,
    };
    groups.push({
      label,
      model: 'scripted',
      runs: [
        {
          run: info.run_id,
          path: path.relative(root, runDir),
          info,
          score: {passed: passedN, total: scored.length, facts_found: factsFound, facts_total: factsTotal, questions: scored},
          answer: calls.map(e => `## ${e.tool}\n\n${e.result}`).join('\n\n'),
          answers: {},
          events,
          review: null,
          files: Object.entries<string | null>(result.kept_files ?? {}).map(([name, rel]) => {
            const f = rel ? path.join(runDir, rel) : '';
            const text = f && fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : null;
            return {
              name,
              text: text && text.length > MAX_RESULT_CHARS ? `${text.slice(0, MAX_RESULT_CHARS)}
[cut on the site: ${text.length} characters in results/]` : text,
            };
          }),
        },
      ],
    });
  }
  return {questions, groups};
}

// The sources a scripted experiment's questions can be answered from; the page
// names its questions and facts metrics after it.
const ANSWERED_FROM = ['tool output', 'call record'];
function answeredFrom(exp: any, id: string): string {
  const v = exp.answered_from ?? 'tool output';
  if (!ANSWERED_FROM.includes(v)) {
    throw new Error(`experiments/${id}: answered_from must be one of ${ANSWERED_FROM.join(', ')}, not ${v}`);
  }
  return v;
}

function readExperiment(root: string, id: string, locale: string): ExperimentData {
  const exp = YAML.parse(fs.readFileSync(path.join(root, 'experiments', id, 'experiment.yaml'), 'utf8'));
  const spec =
    exp.harness === 'poc'
      ? pocAsCase(root, String(exp.poc ?? ''))
      : YAML.parse(fs.readFileSync(path.join(root, 'cases', exp.case, 'case.yaml'), 'utf8'));
  const variants = Object.entries<string>(exp.variants ?? {}).map(([label, name]) => readVariant(root, label, name, locale));
  const poc = exp.harness === 'poc' ? readPocRuns(root, id, exp, locale) : null;
  // harness: poc - the PoC's model question, asked of a model on each version;
  // those runs are under results/<label>/<model>/run-<n>/ as for claude-code.
  const modelQuestions: Question[] = poc
    ? (exp.model_questions ?? []).map((q: any) => ({id: String(q.id), text: localized(q, 'text', locale), expect: {}, asked: 'model'}))
    : [];
  const groups: Group[] = [];
  const caseResults = path.join(root, 'experiments', id, 'results');
  for (const v of variants) {
    const labelDir = path.join(caseResults, v.label);
    if (!fs.existsSync(labelDir)) continue;
    // scripted first, then models by name
    const models = fs.readdirSync(labelDir).sort((a, b) => (a === 'scripted' ? -1 : b === 'scripted' ? 1 : a.localeCompare(b)));
    for (const model of models) {
      const modelDir = path.join(labelDir, model);
      // A model's folder may also hold its judge files next to the runs; files at this level are skipped.
      if (!fs.statSync(modelDir).isDirectory()) continue;
      const readRuns = (dir: string) =>
        fs
          .readdirSync(dir)
          .filter(d => /^run-\d+$/.test(d) && fs.existsSync(path.join(dir, d, 'run.json')))
          .map(d => readRun(root, path.join(dir, d), poc ? modelQuestions : spec.questions ?? []))
          .sort((a, b) => a.run - b.run);
      let runs = readRuns(modelDir);
      // With no judged run, the runs in not-judged/ are shown, so the version does not read as not run.
      const notJudgedDir = path.join(modelDir, 'not-judged');
      if (!runs.length && fs.existsSync(notJudgedDir)) runs = readRuns(notJudgedDir);
      if (runs.length) groups.push({label: v.label, model, runs});
    }
  }
  // The folder name (EXP-001) is the permanent identifier; the title may change.
  return {
    number: Number(id.replace(/^EXP-/, '')) || 0,
    code: id,
    id,
    title: localized(exp, 'title', locale) || id,
    server: exp.server,
    status: exp.status ?? 'planned',
    change: localized(exp, 'change', locale),
    links: exp.links ?? [],
    harness: exp.harness,
    answeredFrom: answeredFrom(exp, id),
    conclusion: localized(exp, 'conclusion', locale),
    criteria: localized(exp, 'criteria', locale),
    models: experimentModels(exp, poc ? [...poc.groups, ...groups] : groups),
    case: {
      id: exp.case ?? `poc-${exp.poc}`,
      name: localized(spec, 'name', locale) || localized(spec, 'title', locale) || exp.case || '',
      title: localized(spec, 'title', locale) || exp.case || '',
      purpose: localized(spec, 'purpose', locale),
      dataset: spec.dataset,
      answersSource: spec.answers_source,
    },
    tools: exp.harness_options?.tools ?? spec.tools ?? [],
    toolsLimited: Boolean(exp.harness_options?.tools),
    instruction: String(exp.harness_options?.instruction ?? ''),
    questions: poc
      ? [...poc.questions.map(q => ({...q, asked: 'scripted' as const})), ...modelQuestions]
      : readQuestions(spec, locale, readDataset(root, spec)),
    variants,
    labelGroups: (exp.label_groups ?? []).map((lg: any) => {
      const names = (locale !== 'en' && lg[`labels_${locale}`]) || lg.labels || {};
      return {
        name: localized(lg, 'name', locale),
        labels: Object.keys(lg.labels ?? {}).map(l => ({label: l, name: String(names[l] ?? l)})),
      };
    }),
    groups: poc ? [...poc.groups, ...groups] : groups,
  };
}

// A case question's `source` is the number of a dataset question; the
// dataset names the set (questions_name, e.g. NIST).
function readDataset(root: string, spec: any): any {
  const file = spec.dataset ? path.join(root, 'datasets', spec.dataset, 'dataset.yaml') : '';
  return file && fs.existsSync(file) ? YAML.parse(fs.readFileSync(file, 'utf8')) : null;
}

const sourceName = (ds: any, n: unknown) => `${ds?.questions_name ? `${ds.questions_name} ` : ''}Q${n}`;

function readQuestions(spec: any, locale: string, ds: any): Question[] {
  return (spec.questions ?? []).map((q: any) => ({
    id: q.id,
    text: localized(q, 'text', locale),
    expect: q.expect ?? {},
    reviewOnly: Boolean(q.review_only),
    source: q.source != null ? sourceName(ds, q.source) : undefined,
  }));
}

function readCase(root: string, id: string, locale: string, experiments: ExperimentData[]): CaseData {
  const dir = path.join(root, 'cases', id);
  const spec = YAML.parse(fs.readFileSync(path.join(dir, 'case.yaml'), 'utf8'));
  const evidence = spec.evidence ?? id;
  const briefingFile = path.join(dir, 'briefing.md');
  const briefing = fs.existsSync(briefingFile)
    ? fs.readFileSync(briefingFile, 'utf8').split('${EVIDENCE}').join(`/evidence/${evidence}`).trim()
    : '';
  const ds = readDataset(root, spec);
  return {
    id,
    name: localized(spec, 'name', locale) || localized(spec, 'title', locale) || id,
    title: localized(spec, 'title', locale) || id,
    purpose: localized(spec, 'purpose', locale),
    answersSource: spec.answers_source,
    evidence,
    briefing,
    dataset: ds && {
      id: spec.dataset,
      title: String(ds.title ?? spec.dataset),
      source: ds.source,
      contributor: ds.contributor,
      answers: ds.answers,
      // The script under datasets/ named in `prepare` (which may be a whole command).
      prepare: String(ds.prepare ?? '').match(/datasets\/\S+/)?.[0],
      notes: localized(ds, 'notes', locale).trim(),
      files: (ds.files ?? []).map((f: any) => ({name: String(f.name), note: localized(f, 'note', locale)})),
      questions: (ds.questions ?? []).map((q: any) => ({
        source: sourceName(ds, q.n),
        text: localized(q, 'text', locale),
        used: (spec.questions ?? []).find((c: any) => c.source === q.n)?.id,
      })),
    },
    questions: readQuestions(spec, locale, ds),
    experiments: experiments
      .filter(e => e.case.id === id)
      .map(e => ({code: e.code, id: e.id, title: e.title, status: e.status, models: e.models})),
  };
}

// Lines added and removed per file, from a git diff.
function diffFiles(diff: string): {path: string; added: number; removed: number}[] {
  const files: {path: string; added: number; removed: number}[] = [];
  for (const line of diff.split('\n')) {
    const m = /^diff --git a\/(.+?) b\//.exec(line);
    if (m) files.push({path: m[1], added: 0, removed: 0});
    else if (files.length && line.startsWith('+') && !line.startsWith('+++')) files[files.length - 1].added++;
    else if (files.length && line.startsWith('-') && !line.startsWith('---')) files[files.length - 1].removed++;
  }
  return files;
}

function readUpstream(m: any, server: string): Upstream | undefined {
  const u = m?.upstream;
  if (!u) return undefined;
  return {
    repo: String(u.repo ?? SERVER_REPOS[server] ?? ''),
    pr: u.pr != null ? Number(u.pr) : undefined,
    issue: u.issue != null ? Number(u.issue) : undefined,
    status: u.status === 'merged' ? 'merged' : 'proposed',
    merged: u.merged ? String(u.merged) : undefined,
    mergedAt: u.merged_at ? String(u.merged_at) : undefined,
  };
}

// Every server's patches, server by server.
function readPatches(root: string, locale: string, experiments: ExperimentData[]): PatchData[] {
  return servers(root).flatMap(s => readServerPatches(root, s, locale, experiments));
}

// One server's patches in patches/ and changes already upstream (entries of
// patches.yaml with a stored `diff`), as one list.
function readServerPatches(root: string, server: string, locale: string, experiments: ExperimentData[]): PatchData[] {
  const base = path.join(root, 'servers', server);
  const dir = path.join(base, 'patches');
  const metaFile = path.join(base, 'patches.yaml');
  const meta = fs.existsSync(metaFile) ? YAML.parse(fs.readFileSync(metaFile, 'utf8')) ?? {} : {};
  const variantDir = path.join(base, 'variants');
  const variants = fs
    .readdirSync(variantDir)
    .filter(f => f.endsWith('.env'))
    .map(f => readVariant(root, '', f.replace(/\.env$/, '')));
  const build = (name: string, kind: PatchData['kind'], diff: string, uses: (v: Variant) => boolean): PatchData => {
    const files = diffFiles(diff);
    const m = meta[name] ?? {};
    return {
      slug: `${server}/${name.replace(/\.patch$/, '')}`,
      name,
      kind,
      server,
      upstream: readUpstream(m, server),
      title: localized(m, 'title', locale) || name,
      summary: localized(m, 'summary', locale),
      changes: localizedList(m, 'changes', locale),
      knownIssues: localized(m, 'known_issues', locale),
      diff,
      files,
      added: files.reduce((n, f) => n + f.added, 0),
      removed: files.reduce((n, f) => n + f.removed, 0),
      variants: variants.filter(uses).map(v => v.name),
      experiments: experiments
        .map(e => ({code: e.code, id: e.id, title: e.title, labels: e.variants.filter(uses).map(v => v.label)}))
        .filter(e => e.labels.length > 0),
    };
  };
  // Patches in the order the variants apply them; patches no variant lists come last.
  const position = (name: string) =>
    Math.min(...variants.map(v => v.patches.split(/\s+/).indexOf(name)).filter(i => i >= 0), Infinity);
  const patches = (fs.existsSync(dir) ? fs.readdirSync(dir) : [])
    .filter(f => f.endsWith('.patch'))
    .sort((a, b) => position(a) - position(b) || a.localeCompare(b))
    .map(name =>
      build(name, 'patch', fs.readFileSync(path.join(dir, name), 'utf8'), v => v.patches.split(/\s+/).includes(name)),
    );
  // Changes already upstream, newest pull request first.
  const upstream = Object.entries<any>(meta)
    .filter(([name, m]) => !name.endsWith('.patch') && m?.diff)
    .sort(([, a], [, b]) => Number(b.upstream?.pr ?? 0) - Number(a.upstream?.pr ?? 0))
    .map(([name, m]) => {
      const listed: string[] = (m.variants ?? []).map(String);
      return build(name, 'upstream', fs.readFileSync(path.join(base, String(m.diff)), 'utf8'), v => listed.includes(v.name));
    });
  return [...patches, ...upstream];
}

const mean = (xs: number[]) => (xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null);

function summarize(c: ExperimentData): ExperimentSummary {
  return {
    number: c.number,
    code: c.code,
    id: c.id,
    title: c.title,
    status: c.status,
    caseId: c.case.id,
    caseName: c.case.name,
    server: c.server ?? '',
    problem: /^poc-(P\d{4})-\d+$/.exec(c.case.id)?.[1] ?? '',
    models: c.models,
    labels: c.variants.map(v => v.label),
    groups: c.groups.map(g => ({
      label: g.label,
      model: g.model,
      runs: g.runs.length,
      turns: g.model === 'scripted' ? null : mean(g.runs.map(r => r.info.turns ?? 0)),
    })),
  };
}

export default function benchDataPlugin(
  context: LoadContext,
): Plugin<{experiments: ExperimentData[]; cases: CaseData[]; patches: PatchData[]; pocs: PocData[]; renames: [string, string][]}> {
  const root = path.resolve(context.siteDir, '..');
  return {
    name: 'bench-data',

    getPathsToWatch() {
      return [
        path.join(root, 'experiments', '**', '*.{json,jsonl,md,yaml}'),
        path.join(root, 'cases', '**', '*.{yaml,md}'),
        path.join(root, 'datasets', '**', '*.yaml'),
        path.join(root, 'servers', '*', 'variants', '*.env'),
        path.join(root, 'servers', '*', 'patches', '*.patch'),
        path.join(root, 'servers', '*', 'patches.yaml'),
        path.join(root, 'servers', '*', 'upstream', '*.diff'),
        path.join(root, 'pocs', '**', '*.{json,yaml}'),
        path.join(root, 'manual-pocs', '**', '*.{json,yaml}'),
        path.join(root, 'pocs', 'case_renames.csv'),
      ];
    },

    async loadContent() {
      const locale = context.i18n.currentLocale;
      const dir = path.join(root, 'experiments');
      const experiments = fs
        .readdirSync(dir)
        .filter(id => fs.existsSync(path.join(dir, id, 'experiment.yaml')))
        .map(id => readExperiment(root, id, locale))
        .sort((a, b) => a.number - b.number);
      const caseDir = path.join(root, 'cases');
      const cases = fs
        .readdirSync(caseDir)
        .filter(id => fs.existsSync(path.join(caseDir, id, 'case.yaml')))
        .map(id => readCase(root, id, locale, experiments))
        .sort((a, b) => a.name.localeCompare(b.name));
      // A PoC's server repository: from the variant it runs on, else the server's.
      const repo = (server: string, variant: string) =>
        (variant && fs.existsSync(path.join(root, 'servers', server, 'variants', `${variant}.env`))
          ? readVariant(root, '', variant).repo
          : '') || (SERVER_REPOS[server] ?? '');
      return {experiments, cases, patches: readPatches(root, locale, experiments), pocs: readPocs(root, locale, repo), renames: readCaseRenames(root)};
    },

    async contentLoaded({content, actions}) {
      const {experiments, cases, patches, pocs, renames} = content;
      actions.setGlobalData({
        experiments: experiments.map(summarize),
        cases: cases.map(
          (c): CaseSummary => ({
            id: c.id,
            name: c.name,
            title: c.title,
            questions: c.questions.length,
            experiments: c.experiments.map(e => e.code),
          }),
        ),
        patches: patches.map(
          ({diff, summary, knownIssues, ...p}): PatchSummary => ({...p, experimentCodes: p.experiments.map(e => e.code)}),
        ),
        pocs: pocs.map(summarizePoc),
        caseRenames: Object.fromEntries(renames),
      });
      const pocData = new Map<string, string>();
      for (const p of pocs) {
        const data = await actions.createData(`poc-${p.caseId}.json`, JSON.stringify(p));
        pocData.set(p.caseId, data);
        actions.addRoute({
          path: `${context.baseUrl}pocs/${p.caseId}`,
          component: '@site/src/components/PocPage',
          modules: {data},
          exact: true,
        });
      }
      // Old addresses (links in older notes) go on to the current page; see MovedPage.
      const moved = async (route: string, from: string, targets: {to: string; label: string}[]) => {
        const data = await actions.createData(`moved-${route.replace(/\//g, '--')}.json`, JSON.stringify({from, targets}));
        actions.addRoute({
          path: `${context.baseUrl}${route}`,
          component: '@site/src/components/MovedPage',
          modules: {data},
          exact: true,
        });
      };
      // A renamed case's old ID.
      for (const [oldId, newId] of renames) {
        if (!pocData.has(newId) || pocData.has(oldId)) continue;
        await moved(`pocs/${oldId}`, oldId, [{to: `/pocs/${newId}`, label: newId}]);
      }
      for (const p of patches) {
        const data = await actions.createData(`patch-${p.slug.replace(/\//g, '--')}.json`, JSON.stringify(p));
        actions.addRoute({
          path: `${context.baseUrl}patches/${p.slug}`,
          component: '@site/src/components/PatchPage',
          modules: {data},
          exact: true,
        });
      }
      // A patch page's address before the server was part of it (/patches/<name>);
      // a name more than one server uses lists those servers.
      const byName = new Map<string, {to: string; label: string}[]>();
      for (const p of patches) {
        const name = p.slug.split('/').slice(1).join('/');
        byName.set(name, [...(byName.get(name) ?? []), {to: `/patches/${p.slug}`, label: `${p.server} / ${name}`}]);
      }
      for (const [name, targets] of byName) await moved(`patches/${name}`, name, targets);
      for (const c of cases) {
        const data = await actions.createData(`case-${c.id}.json`, JSON.stringify(c));
        actions.addRoute({
          path: `${context.baseUrl}cases/${c.id}`,
          component: '@site/src/components/CasePage',
          modules: {data},
          exact: true,
        });
      }
      for (const c of experiments) {
        const data = await actions.createData(`experiment-${c.id}.json`, JSON.stringify(c));
        actions.addRoute({
          path: `${context.baseUrl}experiments/${c.id}`,
          component: '@site/src/components/ExperimentPage',
          modules: {data},
          exact: true,
        });
      }
    },
  };
}
