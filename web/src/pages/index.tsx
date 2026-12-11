import {useEffect, useMemo, useRef, useState, type KeyboardEvent} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import {useHistory, useLocation} from '@docusaurus/router';
import Layout from '@theme/Layout';
import Translate, {translate} from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import useIsBrowser from '@docusaurus/useIsBrowser';
import {usePluginData} from '@docusaurus/useGlobalData';
import type {ExperimentData, ExperimentSummary} from '../../plugins/bench-data';
import {ExperimentDetail} from '../components/ExperimentPage';
import poc from '../components/PocPage/styles.module.css';
import problemNames from '../data/problems.json';

// Home: the verifications, laid out like the PoC list. Filters on top, the
// verifications on the left, the selected one on the right. The selection is
// ?exp=<id>, so a link opens it and back/forward move between them. Each one's
// data is loaded when it is opened, from the module its own page uses.

const names = problemNames as Record<string, string>;
// Chapter of the matrix problem; the scenario experiments (EXP-001..) have none.
const SCENARIO = 's';
const chapterOf = (e: ExperimentSummary) => (e.problem ? e.problem.slice(1, 2) : SCENARIO);

// "claude-opus-4-6" -> "Opus 4.6"; other names are shown as they are.
function modelName(id: string): string {
  const m = /^claude-([a-z]+)-(\d+)-(\d+)$/.exec(id);
  return m ? `${m[1][0].toUpperCase()}${m[1].slice(1)} ${m[2]}.${m[3]}` : id;
}

const loaded = new Map<string, ExperimentData>();
function loadExperiment(id: string): Promise<ExperimentData> {
  const hit = loaded.get(id);
  if (hit) return Promise.resolve(hit);
  return import(`@generated/bench-data/default/experiment-${id}.json`).then((m: {default: ExperimentData}) => {
    loaded.set(id, m.default);
    return m.default;
  });
}

// Wide screens show the list and the verification side by side (the CSS uses the same width).
function useWide(): boolean {
  const [wide, setWide] = useState(false);
  useEffect(() => {
    const q = window.matchMedia('(min-width: 997px)');
    const on = () => setWide(q.matches);
    on();
    q.addEventListener('change', on);
    return () => q.removeEventListener('change', on);
  }, []);
  return wide;
}

function Detail({id}: {id: string}) {
  const [data, setData] = useState<ExperimentData | null>(loaded.get(id) ?? null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let live = true;
    setFailed(false);
    setData(loaded.get(id) ?? null);
    loadExperiment(id).then(
      d => live && setData(d),
      () => live && setFailed(true),
    );
    return () => {
      live = false;
    };
  }, [id]);
  if (failed)
    return <p className={poc.paneHint}>{translate({id: 'home.loadFailed', message: 'This verification could not be loaded.'})}</p>;
  if (!data || data.id !== id)
    return <p className={poc.paneHint}>{translate({id: 'pocs.loading', message: 'Loading…'})}</p>;
  return <ExperimentDetail key={id} data={data} as="h2" />;
}

type Filters = {server: string; chapter: string; problem: string; model: string; q: string};
const NO_FILTERS: Filters = {server: '', chapter: '', problem: '', model: '', q: ''};

function Select({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: [string, string][];
}) {
  return (
    <label className={poc.filter}>
      {label}
      <select value={value} onChange={e => onChange(e.target.value)}>
        <option value="">{translate({id: 'pocs.filter.all', message: 'All'})}</option>
        {options.map(([v, t]) => (
          <option key={v} value={v}>
            {t}
          </option>
        ))}
      </select>
    </label>
  );
}

export default function Home() {
  const {experiments} = usePluginData('bench-data') as {experiments: ExperimentSummary[]};
  const {i18n} = useDocusaurusContext();
  const problemName = (id: string) => (i18n.currentLocale === 'en' ? '' : (names[id] ?? ''));
  const history = useHistory();
  const location = useLocation();
  const isBrowser = useIsBrowser();
  const wide = useWide();
  const [f, setF] = useState<Filters>(NO_FILTERS);
  const set = (k: keyof Filters) => (v: string) =>
    setF(old => ({...old, [k]: v, ...(k === 'chapter' && v && old.problem.slice(1, 2) !== v ? {problem: ''} : {})}));

  const all = useMemo(() => [...experiments].sort((a, b) => a.number - b.number), [experiments]);
  const servers = [...new Set(all.map(e => e.server).filter(Boolean))].sort();
  const chapters = [...new Set(all.map(chapterOf))].sort();
  const problems = [
    ...new Set(all.filter(e => e.problem && (!f.chapter || chapterOf(e) === f.chapter)).map(e => e.problem)),
  ].sort();

  const q = f.q.trim().toLowerCase();
  // Every filter but the server: the server chips count these.
  const unserved = all.filter(
    e =>
      (!f.chapter || chapterOf(e) === f.chapter) &&
      (!f.problem || e.problem === f.problem) &&
      (!f.model || (f.model === 'yes') === e.models.length > 0) &&
      (!q || `${e.code} ${e.title} ${e.caseName}`.toLowerCase().includes(q)),
  );
  const shown = f.server ? unserved.filter(e => e.server === f.server) : unserved;
  const filtered = shown.length !== all.length;

  // The verification in the URL; on a wide screen with none, the first one shown.
  const asked = isBrowser ? new URLSearchParams(location.search).get('exp') : null;
  const selected = asked && all.some(e => e.id === asked) ? asked : null;
  const current = selected ?? (wide ? (shown[0]?.id ?? null) : null);

  // The keyboard cursor in the list; Enter opens the verification under it.
  const [cursor, setCursor] = useState(-1);
  useEffect(() => {
    setCursor(shown.findIndex(e => e.id === current));
  }, [current, shown.length, f]);
  const rows = useRef<(HTMLTableRowElement | null)[]>([]);
  const list = useRef<HTMLDivElement>(null);
  // Keep the cursor row in view inside the list only; the page itself never moves.
  useEffect(() => {
    const row = rows.current[cursor];
    const box = list.current;
    if (!row || !box || box.scrollHeight <= box.clientHeight) return;
    const r = row.getBoundingClientRect();
    const b = box.getBoundingClientRect();
    const head = box.querySelector('thead')?.offsetHeight ?? 0;
    if (r.bottom < b.top || r.top > b.bottom) box.scrollTop += r.top - b.top - (b.height - r.height) / 2;
    else if (r.top < b.top + head) box.scrollTop -= b.top + head - r.top;
    else if (r.bottom > b.bottom) box.scrollTop += r.bottom - b.bottom;
  }, [cursor]);

  const pane = useRef<HTMLDivElement>(null);
  const pushed = useRef(false);
  const open = (id: string) => {
    if (id === selected) return;
    pushed.current = true;
    history.push({pathname: location.pathname, search: `?exp=${id}`});
    pane.current?.scrollTo({top: 0});
    if (!wide) window.scrollTo({top: 0});
  };
  const backToList = () => {
    if (pushed.current) history.goBack();
    else history.replace({pathname: location.pathname, search: ''});
  };

  const onKey = (e: KeyboardEvent<HTMLElement>) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const d = e.key === 'ArrowDown' ? 1 : -1;
      setCursor(c => Math.max(0, Math.min(shown.length - 1, (c < 0 ? (d > 0 ? -1 : shown.length) : c) + d)));
      if (e.currentTarget.tagName === 'INPUT') document.getElementById('exp-list')?.focus();
    } else if (e.key === 'Enter' && cursor >= 0 && shown[cursor]) {
      e.preventDefault();
      open(shown[cursor].id);
    }
  };

  // One chip per server with verifications under the other filters; a click filters by it.
  const serverCounts = servers
    .map(s => [s, unserved.filter(e => e.server === s).length] as const)
    .filter(([s, n]) => n > 0 || s === f.server);

  return (
    <Layout
      noFooter
      title={translate({id: 'home.title', message: 'Verification'})}
      description={translate({id: 'home.description', message: 'DFIR MCP verification'})}>
      <main className={poc.browser}>
        <h1>
          <Translate id="home.title">Verification</Translate>
        </h1>
        <p className={poc.intro}>
          <Translate
            id="home.intro"
            values={{
              link: (
                <Link to="/cases">
                  <Translate id="home.cases.link">the case list</Translate>
                </Link>
              ),
            }}>
            {
              'Each verification runs the same case on a server before and after a change and compares what came back. Most take a reproduced PoC and test a patch for its defect; some also ask models the PoC question on each version. The scenario experiments ask several questions of one case; their cases are in {link}.'
            }
          </Translate>
        </p>
        <div className={poc.filters}>
          <Select
            label={translate({id: 'pocs.filter.chapter', message: 'Chapter'})}
            value={f.chapter}
            onChange={set('chapter')}
            options={chapters.map(c => [
              c,
              c === SCENARIO
                ? translate({id: 'home.scenario', message: 'Scenario'})
                : translate({id: 'pocs.chapter', message: 'Chapter {n}'}, {n: c}),
            ])}
          />
          <Select
            label={translate({id: 'pocs.col.problem', message: 'Problem'})}
            value={f.problem}
            onChange={set('problem')}
            options={problems.map(p => [p, problemName(p) ? `${p} ${problemName(p)}` : p])}
          />
          <Select
            label={translate({id: 'home.filter.model', message: 'Model runs'})}
            value={f.model}
            onChange={set('model')}
            options={[
              ['yes', translate({id: 'pocs.filter.model.yes', message: 'with'})],
              ['no', translate({id: 'pocs.filter.model.no', message: 'without'})],
            ]}
          />
          <label className={clsx(poc.filter, poc.searchFilter)}>
            <Translate id="pocs.filter.search">Search</Translate>
            <input
              type="search"
              className={poc.searchInput}
              value={f.q}
              onChange={e => set('q')(e.target.value)}
              onKeyDown={onKey}
              placeholder={translate({id: 'home.search', message: 'Search by number or title'})}
            />
          </label>
        </div>
        <div className={poc.serverChips} role="group" aria-label={translate({id: 'pocs.col.server', message: 'Server'})}>
          <button
            type="button"
            className={clsx(poc.serverChip, !f.server && poc.serverChipOn)}
            aria-pressed={!f.server}
            onClick={() => set('server')('')}>
            <Translate id="pocs.filter.allServers">All servers</Translate> <span>{unserved.length}</span>
          </button>
          {serverCounts.map(([s, n]) => (
            <button
              key={s}
              type="button"
              className={clsx(poc.serverChip, f.server === s && poc.serverChipOn)}
              aria-pressed={f.server === s}
              onClick={() => set('server')(f.server === s ? '' : s)}>
              {s} <span>{n}</span>
            </button>
          ))}
        </div>
        <p className={poc.counts}>
          {filtered
            ? translate({id: 'pocs.count.shown', message: '{n} of {total} shown'}, {n: shown.length, total: all.length})
            : translate({id: 'pocs.count.all', message: '{n} cases'}, {n: all.length})}
          {' · '}
          {translate({id: 'home.count.model', message: 'with model runs'})} {shown.filter(e => e.models.length).length}
          {filtered && (
            <button type="button" className={poc.reset} onClick={() => setF(NO_FILTERS)}>
              <Translate id="pocs.filter.reset">Clear filters</Translate>
            </button>
          )}
        </p>
        <div className={clsx(poc.columns, selected && poc.showDetail)}>
          <div
            id="exp-list"
            ref={list}
            className={poc.listBox}
            tabIndex={0}
            role="listbox"
            aria-label={translate({id: 'home.title', message: 'Verification'})}
            aria-activedescendant={shown[cursor] ? `exp-row-${shown[cursor].id}` : undefined}
            onKeyDown={onKey}>
            <table className={poc.caseTable}>
              <thead>
                <tr>
                  <th className={poc.colId}>
                    <Translate id="home.col.number">No.</Translate>
                  </th>
                  <th className={poc.colProblem}>
                    <Translate id="pocs.col.problem">Problem</Translate>
                  </th>
                  <th>
                    <Translate id="home.col.title">Title</Translate>
                  </th>
                  <th className={poc.colRealism}>
                    <Translate id="home.col.model">Model</Translate>
                  </th>
                </tr>
              </thead>
              <tbody>
                {shown.map((e, i) => (
                  <tr
                    key={e.id}
                    id={`exp-row-${e.id}`}
                    ref={el => {
                      rows.current[i] = el;
                    }}
                    role="option"
                    aria-selected={e.id === current}
                    className={clsx(e.id === current && poc.selected, i === cursor && poc.active)}
                    onClick={() => {
                      setCursor(i);
                      open(e.id);
                    }}>
                    <td className={poc.colId}>
                      <span className={poc.caseId}>{e.code}</span>
                      <span className={poc.sub}>{e.server}</span>
                    </td>
                    <td className={poc.colProblem}>
                      {e.problem ? (
                        <>
                          <span className={poc.problemId}>{e.problem}</span>
                          {problemName(e.problem) && (
                            <span className={poc.problemName} title={problemName(e.problem)}>
                              {problemName(e.problem)}
                            </span>
                          )}
                        </>
                      ) : (
                        <span className={poc.problemName}>{e.caseName}</span>
                      )}
                    </td>
                    <td>
                      <span className={poc.summaryCell} title={e.title}>
                        {e.title}
                      </span>
                    </td>
                    <td className={poc.colRealism}>
                      <span className={poc.modelChips}>
                        {e.models.map(m => (
                          <span key={m} className={poc.chip}>
                            {modelName(m)}
                          </span>
                        ))}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!shown.length && (
              <p className={poc.empty}>
                <Translate id="home.noMatch">No verification matches.</Translate>
              </p>
            )}
          </div>
          <div className={poc.pane} ref={pane}>
            {selected && (
              <button type="button" className={poc.backButton} onClick={backToList}>
                ← <Translate id="pocs.back">Back to the list</Translate>
              </button>
            )}
            {current ? (
              <Detail id={current} />
            ) : (
              <p className={poc.paneHint}>
                <Translate id="home.pick">Pick a verification from the list.</Translate>
              </p>
            )}
          </div>
        </div>
      </main>
    </Layout>
  );
}
