import {useState, type ReactNode} from 'react';
import clsx from 'clsx';
import styles from './styles.module.css';

// Sorting for the list tables: a click on a header sorts by that column,
// a second click reverses it, a third goes back to the list's own order.

export type Sort = {key: string; dir: 1 | -1} | null;
export type SortKeys<T> = Record<string, (row: T) => string | number>;

export function useSort(): [Sort, (key: string) => void] {
  const [sort, setSort] = useState<Sort>(null);
  const toggle = (key: string) =>
    setSort(s => (!s || s.key !== key ? {key, dir: 1} : s.dir === 1 ? {key, dir: -1} : null));
  return [sort, toggle];
}

export function sortRows<T>(rows: T[], sort: Sort, keys: SortKeys<T>): T[] {
  const by = sort && keys[sort.key];
  if (!sort || !by) return rows;
  return [...rows].sort((a, b) => {
    const x = by(a);
    const y = by(b);
    const c =
      typeof x === 'number' && typeof y === 'number'
        ? x - y
        : String(x).localeCompare(String(y), undefined, {numeric: true});
    return c * sort.dir;
  });
}

export function SortTh({
  k,
  sort,
  onSort,
  className,
  children,
}: {
  k: string;
  sort: Sort;
  onSort: (key: string) => void;
  className?: string;
  children: ReactNode;
}) {
  const on = sort?.key === k;
  return (
    <th className={className} aria-sort={on ? (sort.dir === 1 ? 'ascending' : 'descending') : 'none'}>
      <button type="button" className={clsx(styles.sort, on && styles.on)} onClick={() => onSort(k)}>
        {children}
        <span className={styles.arrow} aria-hidden="true">
          {on ? (sort.dir === 1 ? '↑' : '↓') : '↕'}
        </span>
      </button>
    </th>
  );
}
