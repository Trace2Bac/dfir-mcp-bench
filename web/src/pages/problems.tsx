import {useMemo} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import Translate, {translate} from '@docusaurus/Translate';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {usePluginData} from '@docusaurus/useGlobalData';
import type {ExperimentSummary, PatchSummary} from '../../plugins/bench-data';
import type {PocSummary} from '../../plugins/poc-data';
import poc from '../components/PocPage/styles.module.css';
import problemNames from '../data/problems.json';
import matrixLayout from '../data/matrix.json';
import styles from './problems.module.css';

// Problems: the DFIR MCP problem matrix in its own order (chapter, section,
// subheading), and for each problem what this bench has on it: the PoCs that
// reproduce it, the patches that fix it and the verifications that compare a
// server before and after. Each problem links to its page on the matrix site.
// The layout and names come from the matrix (runner/bench/problem_names.py).

const MATRIX = 'https://trace2bac.github.io/dfir-mcp-matrix';
const names = problemNames as Record<string, string>;
type Chapter = {
  id: string;
  name: string;
  cells: {id: string; name: string; heads: {id: string; name: string; problems: string[]}[]}[];
};
const chapters = matrixLayout as Chapter[];

type Bench = {pocs: PocSummary[]; patches: PatchSummary[]; experiments: ExperimentSummary[]};
const NONE: Bench = {pocs: [], patches: [], experiments: []};

export default function Problems() {
  const {pocs, patches, experiments} = usePluginData('bench-data') as Bench;
  const {i18n} = useDocusaurusContext();
  const ko = i18n.currentLocale !== 'en';

  // What the bench has, by problem. A patch belongs to the problems of the
  // verifications that test it.
  const byProblem = useMemo(() => {
    const map = new Map<string, Bench>();
    const get = (id: string) => {
      if (!map.has(id)) map.set(id, {pocs: [], patches: [], experiments: []});
      return map.get(id)!;
    };
    for (const p of pocs) if (p.problem) get(p.problem).pocs.push(p);
    for (const e of experiments) if (e.problem) get(e.problem).experiments.push(e);
    for (const p of patches)
      for (const problem of new Set(experiments.filter(e => p.experimentCodes.includes(e.code)).map(e => e.problem)))
        if (problem) get(problem).patches.push(p);
    return map;
  }, [pocs, patches, experiments]);

  const total = chapters.flatMap(c => c.cells.flatMap(s => s.heads.flatMap(h => h.problems))).length;

  return (
    <Layout
      title={translate({id: 'problems.title', message: 'Problems'})}
      description={translate({id: 'problems.description', message: 'The DFIR MCP problem matrix and what this bench has on each problem'})}>
      <main className={styles.page}>
        <h1>
          <Translate id="problems.title">Problems</Translate>
        </h1>
        <p className={poc.intro}>
          <Translate
            id="problems.intro"
            values={{
              matrix: (
                <a href={`${MATRIX}/`} target="_blank" rel="noreferrer">
                  <Translate id="problems.matrix">DFIR MCP problem matrix</Translate>
                </a>
              ),
            }}>
            {'The problems of the {matrix}, in its order, and what this bench has on each: the PoCs that reproduce it on a server, the patches that fix it and the verifications that compare a server before and after the patch.'}
          </Translate>
        </p>
        <p className={poc.counts}>
          {translate(
            {id: 'problems.counts', message: '{total} problems · {pocs} PoC cases · {patches} patches · {verified} verifications'},
            {
              total,
              pocs: pocs.filter(p => p.problem).length,
              patches: patches.length,
              verified: experiments.filter(e => e.problem).length,
            },
          )}
        </p>
        {chapters.map(ch => {
          // Sections with no problem yet are left out.
          const cells = ch.cells.filter(s => s.heads.length);
          return (
            <section key={ch.id}>
              <h2 className={styles.chapter}>
                {translate({id: 'pocs.chapter', message: 'Chapter {n}'}, {n: ch.id})}
                {ko && <span className={styles.chapterName}>{ch.name}</span>}
              </h2>
              {cells.map(s => (
                <div key={s.id} className={styles.cell}>
                  <h3>
                    <a href={`${MATRIX}/problems/${ch.id}/${s.id}/`} target="_blank" rel="noreferrer">
                      {s.id}
                      {ko && ` ${s.name}`}
                    </a>
                  </h3>
                  <table className={styles.table}>
                    <thead>
                      <tr>
                        <th className={styles.colProblem}>
                          <Translate id="pocs.col.problem">Problem</Translate>
                        </th>
                        <th className={styles.colPocs}>
                          <Translate id="problems.col.pocs">PoCs</Translate>
                        </th>
                        <th>
                          <Translate id="problems.col.patches">Patches</Translate>
                        </th>
                        <th>
                          <Translate id="problems.col.verified">Verification</Translate>
                        </th>
                      </tr>
                    </thead>
                    {s.heads.map(h => (
                      <tbody key={h.id}>
                        <tr className={styles.head}>
                          <td colSpan={4}>
                            {h.id}
                            {ko && ` ${h.name}`}
                          </td>
                        </tr>
                        {h.problems.map(id => (
                          <Row key={id} id={id} chapter={ch.id} cell={s.id} name={ko ? (names[id] ?? '') : ''} bench={byProblem.get(id) ?? NONE} />
                        ))}
                      </tbody>
                    ))}
                  </table>
                </div>
              ))}
            </section>
          );
        })}
      </main>
    </Layout>
  );
}

function Row({id, chapter, cell, name, bench}: {id: string; chapter: string; cell: string; name: string; bench: Bench}) {
  const servers = new Set(bench.pocs.map(p => p.server)).size;
  return (
    <tr>
      <td className={styles.colProblem}>
        <a className={poc.problemId} href={`${MATRIX}/problems/${chapter}/${cell}/${id}`} target="_blank" rel="noreferrer">
          {id}
        </a>
        {name && <span className={styles.name}>{name}</span>}
      </td>
      <td className={styles.colPocs}>
        {bench.pocs.length ? (
          <Link to={`/pocs?problem=${id}`}>
            {translate(
              {id: 'problems.pocs', message: '{cases} cases · {servers} servers'},
              {cases: bench.pocs.length, servers},
            )}
          </Link>
        ) : (
          <span className={styles.none}>–</span>
        )}
      </td>
      <td>
        <Chips
          items={bench.patches.map(p => ({key: p.slug, to: `/patches?patch=${p.slug}`, label: p.slug, title: p.title}))}
        />
      </td>
      <td>
        <Chips
          items={bench.experiments.map(e => ({key: e.id, to: `/?exp=${e.id}`, label: e.code, title: `${e.server} · ${e.title}`}))}
        />
      </td>
    </tr>
  );
}

function Chips({items}: {items: {key: string; to: string; label: string; title: string}[]}) {
  if (!items.length) return <span className={styles.none}>–</span>;
  return (
    <span className={styles.chips}>
      {items.map(i => (
        <Link key={i.key} to={i.to} title={i.title} className={clsx(poc.chip, styles.chip)}>
          {i.label}
        </Link>
      ))}
    </span>
  );
}
