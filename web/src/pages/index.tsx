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
import {SortTh, sortRows, useSort, type SortKeys} from '../components/ListSort';
import SideDrawer from '../components/SideDrawer';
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

const SORT_KEYS: SortKeys<ExperimentSummary> = {
  number: e => e.number,
  problem: e => e.problem || `~${e.caseName}`,
  title: e => e.title,
  model: e => e.models.length,
};

const loaded = new Map<string, ExperimentData>();
function loadExperiment(id: string): Promise<ExperimentData> {
  const hit = loaded.get(id);
  if (hit) return Promise.resolve(hit);
  return import(`@generated/bench-data/default/experiment-${id}.json`).then((m: {default: ExperimentData}) => {
    loaded.set(id, m.default);
    return m.default;
  });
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
  const [f, setF] = useState<Filters>(NO_FILTERS);
  const set = (k: keyof Filters) => (v: string) =>
    setF(old => ({...old, [k]: v, ...(k === 'chapter' && v && old.problem.slice(1, 2) !== v ? {problem: ''} : {})}));
  // ?problem=<id> opens the list filtered to that problem, as on the PoC list.
  useEffect(() => {
    const p = new URLSearchParams(location.search).get('problem');
    if (p) setF(old => ({...old, chapter: p.slice(1, 2), problem: p}));
  }, []);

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
  const [sort, onSort] = useSort();
  const shown = sortRows(f.server ? unserved.filter(e => e.server === f.server) : unserved, sort, SORT_KEYS);
  const filtered = shown.length !== all.length;

  // The open item is in the URL; it shows in the side panel.
  const asked = isBrowser ? new URLSearchParams(location.search).get('exp') : null;
  const selected = asked && all.some(e => e.id === asked) ? asked : null;
  const current = selected;

  // The keyboard cursor in the list; Enter opens the verification under it.
  const [cursor, setCursor] = useState(-1);
  useEffect(() => {
    setCursor(shown.findIndex(e => e.id === current));
  }, [current, shown.length, f]);
  const rows = useRef<(HTMLTableRowElement | null)[]>([]);
  const list = useRef<HTMLDivElement>(null);
  // Keep the cursor row in view.
  useEffect(() => {
    rows.current[cursor]?.scrollIntoView({block: 'nearest'});
  }, [cursor]);

  const pushed = useRef(false);
  const open = (id: string) => {
    if (id === selected) return;
    pushed.current = true;
    history.push({pathname: location.pathname, search: `?exp=${id}`});
  };
  const close = () => {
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
            {'The same case run on a server before and after a change, and the results compared. The cases of the scenario experiments are in {link}.'}
          </Translate>
        </p>
        <div className={poc.filters}>
          <label className={poc.filter}>
            {translate({id: 'pocs.col.server', message: 'Server'})}
            <select value={f.server} onChange={e => set('server')(e.target.value)}>
              <option value="">{translate({id: 'pocs.filter.all', message: 'All'})}</option>
              {servers.map(s => (
                <option key={s} value={s}>
                  {s} ({unserved.filter(e => e.server === s).length})
                </option>
              ))}
            </select>
          </label>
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
        <div className={poc.tableBox}>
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
                  <SortTh k="number" sort={sort} onSort={onSort} className={poc.colId}>
                    <Translate id="home.col.number">No.</Translate>
                  </SortTh>
                  <SortTh k="problem" sort={sort} onSort={onSort} className={poc.colProblem}>
                    <Translate id="pocs.col.problem">Problem</Translate>
                  </SortTh>
                  <SortTh k="title" sort={sort} onSort={onSort}>
                    <Translate id="home.col.title">Title</Translate>
                  </SortTh>
                  <SortTh k="model" sort={sort} onSort={onSort} className={poc.colRealism}>
                    <Translate id="home.col.model">Model</Translate>
                  </SortTh>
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
        </div>
        {selected && (
          <SideDrawer title={`${all.find(e => e.id === selected)?.code ?? selected}`} openUrl={`/experiments/${selected}`} onClose={close}>
            <Detail id={selected} />
          </SideDrawer>
        )}
      </main>
    </Layout>
  );
}
