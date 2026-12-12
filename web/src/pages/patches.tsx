import {useEffect, useMemo, useRef, useState, type KeyboardEvent} from 'react';
import clsx from 'clsx';
import {useHistory, useLocation} from '@docusaurus/router';
import Layout from '@theme/Layout';
import Translate, {translate} from '@docusaurus/Translate';
import useIsBrowser from '@docusaurus/useIsBrowser';
import {usePluginData} from '@docusaurus/useGlobalData';
import type {PatchData, PatchSummary} from '../../plugins/bench-data';
import {PatchDetail} from '../components/PatchPage';
import {patchStatus} from '../components/PatchPage/status';
import poc from '../components/PocPage/styles.module.css';
import {SortTh, sortRows, useSort, type SortKeys} from '../components/ListSort';
import SideDrawer from '../components/SideDrawer';

// Patches: the changes to the MCP servers that the verifications test, whether
// a patch applied here or a change already merged upstream. Laid out like the
// PoC list: filters on top, the patches on the left, the selected one on the
// right. The selection is ?patch=<server>/<name>; each patch's data is loaded
// when it is opened, from the module its own page uses.

const SORT_KEYS: SortKeys<PatchSummary> = {
  server: p => p.server,
  title: p => p.title,
  size: p => p.added + p.removed,
  experiments: p => p.experimentCodes.length,
};

const loaded = new Map<string, PatchData>();
function loadPatch(slug: string): Promise<PatchData> {
  const hit = loaded.get(slug);
  if (hit) return Promise.resolve(hit);
  return import(`@generated/bench-data/default/patch-${slug.replace(/\//g, '--')}.json`).then(
    (m: {default: PatchData}) => {
      loaded.set(slug, m.default);
      return m.default;
    },
  );
}


function Detail({slug}: {slug: string}) {
  const [data, setData] = useState<PatchData | null>(loaded.get(slug) ?? null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let live = true;
    setFailed(false);
    setData(loaded.get(slug) ?? null);
    loadPatch(slug).then(
      d => live && setData(d),
      () => live && setFailed(true),
    );
    return () => {
      live = false;
    };
  }, [slug]);
  if (failed)
    return <p className={poc.paneHint}>{translate({id: 'patches.loadFailed', message: 'This patch could not be loaded.'})}</p>;
  if (!data || data.slug !== slug)
    return <p className={poc.paneHint}>{translate({id: 'pocs.loading', message: 'Loading…'})}</p>;
  return <PatchDetail key={slug} data={data} as="h2" />;
}

// Verification numbers shown in a row; the rest are counted.
const CHIPS = 3;

type Filters = {server: string; status: string; q: string};
const NO_FILTERS: Filters = {server: '', status: '', q: ''};

export default function Patches() {
  const {patches} = usePluginData('bench-data') as {patches: PatchSummary[]};
  const history = useHistory();
  const location = useLocation();
  const isBrowser = useIsBrowser();
  const [f, setF] = useState<Filters>(NO_FILTERS);
  const set = (k: keyof Filters) => (v: string) => setF(old => ({...old, [k]: v}));

  const all = useMemo(() => [...patches].sort((a, b) => a.server.localeCompare(b.server)), [patches]);
  const servers = [...new Set(all.map(p => p.server))].sort();
  const statuses = [...new Set(all.map(p => patchStatus(p)).filter(Boolean))];

  const q = f.q.trim().toLowerCase();
  // Every filter but the server: the server chips count these.
  const unserved = all.filter(
    p =>
      (!f.status || patchStatus(p) === f.status) &&
      (!q || `${p.name} ${p.title} ${p.experimentCodes.join(' ')}`.toLowerCase().includes(q)),
  );
  const [sort, onSort] = useSort();
  const shown = sortRows(f.server ? unserved.filter(p => p.server === f.server) : unserved, sort, SORT_KEYS);
  const filtered = shown.length !== all.length;

  // The open item is in the URL; it shows in the side panel.
  const asked = isBrowser ? new URLSearchParams(location.search).get('patch') : null;
  const selected = asked && all.some(p => p.slug === asked) ? asked : null;
  const current = selected;

  // The keyboard cursor in the list; Enter opens the patch under it.
  const [cursor, setCursor] = useState(-1);
  useEffect(() => {
    setCursor(shown.findIndex(p => p.slug === current));
  }, [current, shown.length, f]);
  const rows = useRef<(HTMLTableRowElement | null)[]>([]);
  const list = useRef<HTMLDivElement>(null);
  // Keep the cursor row in view.
  useEffect(() => {
    rows.current[cursor]?.scrollIntoView({block: 'nearest'});
  }, [cursor]);

  const pushed = useRef(false);
  const open = (slug: string) => {
    if (slug === selected) return;
    pushed.current = true;
    history.push({pathname: location.pathname, search: `?patch=${slug}`});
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
      if (e.currentTarget.tagName === 'INPUT') document.getElementById('patch-list')?.focus();
    } else if (e.key === 'Enter' && cursor >= 0 && shown[cursor]) {
      e.preventDefault();
      open(shown[cursor].slug);
    }
  };


  return (
    <Layout
      noFooter
      title={translate({id: 'patches.title', message: 'Patches'})}
      description={translate({id: 'patches.description', message: 'Changes to the MCP servers tested in the experiments'})}>
      <main className={poc.browser}>
        <h1>
          <Translate id="patches.title">Patches</Translate>
        </h1>
        <p className={poc.intro}>
          <Translate id="patches.intro">
            The changes put into the servers for the verifications. Those merged upstream show their pull request.
          </Translate>
        </p>
        <div className={poc.filters}>
          <label className={poc.filter}>
            {translate({id: 'pocs.col.server', message: 'Server'})}
            <select value={f.server} onChange={e => set('server')(e.target.value)}>
              <option value="">{translate({id: 'pocs.filter.all', message: 'All'})}</option>
              {servers.map(s => (
                <option key={s} value={s}>
                  {s} ({unserved.filter(p => p.server === s).length})
                </option>
              ))}
            </select>
          </label>
          {statuses.length > 0 && (
            <label className={poc.filter}>
              <Translate id="patches.col.status">Status</Translate>
              <select value={f.status} onChange={e => set('status')(e.target.value)}>
                <option value="">{translate({id: 'pocs.filter.all', message: 'All'})}</option>
                {statuses.map(s => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </label>
          )}
          <label className={clsx(poc.filter, poc.searchFilter)}>
            <Translate id="pocs.filter.search">Search</Translate>
            <input
              type="search"
              className={poc.searchInput}
              value={f.q}
              onChange={e => set('q')(e.target.value)}
              onKeyDown={onKey}
              placeholder={translate({id: 'patches.search', message: 'name, title or verification number'})}
            />
          </label>
        </div>
        <p className={poc.counts}>
          {filtered
            ? translate({id: 'pocs.count.shown', message: '{n} of {total} shown'}, {n: shown.length, total: all.length})
            : translate({id: 'pocs.count.all', message: '{n} cases'}, {n: all.length})}
          {filtered && (
            <button type="button" className={poc.reset} onClick={() => setF(NO_FILTERS)}>
              <Translate id="pocs.filter.reset">Clear filters</Translate>
            </button>
          )}
        </p>
        <div className={poc.tableBox}>
          <div
            id="patch-list"
            ref={list}
            className={poc.listBox}
            tabIndex={0}
            role="listbox"
            aria-label={translate({id: 'patches.title', message: 'Patches'})}
            aria-activedescendant={shown[cursor] ? `patch-row-${shown[cursor].slug}` : undefined}
            onKeyDown={onKey}>
            <table className={poc.caseTable}>
              <thead>
                <tr>
                  <SortTh k="server" sort={sort} onSort={onSort} className={poc.colId}>
                    <Translate id="pocs.col.server">Server</Translate>
                  </SortTh>
                  <SortTh k="title" sort={sort} onSort={onSort}>
                    <Translate id="patches.col.patch">Patch</Translate>
                  </SortTh>
                  <SortTh k="size" sort={sort} onSort={onSort} className={poc.colRealism}>
                    <Translate id="patches.col.size">Size</Translate>
                  </SortTh>
                  <SortTh k="experiments" sort={sort} onSort={onSort} className={poc.colRealism}>
                    <Translate id="patches.col.experiments">Experiments</Translate>
                  </SortTh>
                </tr>
              </thead>
              <tbody>
                {shown.map((p, i) => (
                  <tr
                    key={p.slug}
                    id={`patch-row-${p.slug}`}
                    ref={el => {
                      rows.current[i] = el;
                    }}
                    role="option"
                    aria-selected={p.slug === current}
                    className={clsx(p.slug === current && poc.selected, i === cursor && poc.active)}
                    onClick={() => {
                      setCursor(i);
                      open(p.slug);
                    }}>
                    <td className={poc.colId}>
                      <span className={poc.caseId}>{p.server}</span>
                      {patchStatus(p) && (
                        <span className={poc.sub}>
                          {patchStatus(p)}
                          {p.upstream?.pr ? ` #${p.upstream.pr}` : ''}
                        </span>
                      )}
                    </td>
                    <td>
                      <span className={poc.summaryCell} title={p.title}>
                        {p.title}
                      </span>
                    </td>
                    <td className={poc.colRealism}>
                      <span className={poc.sub}>
                        <Translate id="patches.files" values={{n: p.files.length}}>
                          {'{n} files'}
                        </Translate>
                      </span>
                      <span className={poc.sub}>
                        +{p.added} −{p.removed}
                      </span>
                    </td>
                    <td className={poc.colRealism}>
                      <span className={poc.modelChips}>
                        {p.experimentCodes.slice(0, CHIPS).map(e => (
                          <span key={e} className={poc.chip}>
                            {e}
                          </span>
                        ))}
                        {p.experimentCodes.length > CHIPS && (
                          <span className={poc.sub} title={p.experimentCodes.slice(CHIPS).join(', ')}>
                            +{p.experimentCodes.length - CHIPS}
                          </span>
                        )}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!shown.length && (
              <p className={poc.empty}>
                <Translate id="patches.none">No patch matches the filters.</Translate>
              </p>
            )}
          </div>
        </div>
        {selected && (
          <SideDrawer title={`${all.find(p => p.slug === selected)?.server ?? ''} · ${all.find(p => p.slug === selected)?.name ?? selected}`} openUrl={`/patches/${selected}`} onClose={close}>
            <Detail slug={selected} />
          </SideDrawer>
        )}
      </main>
    </Layout>
  );
}
