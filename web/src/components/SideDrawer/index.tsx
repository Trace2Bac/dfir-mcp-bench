import {useEffect, useRef, useState, type PointerEvent as ReactPointerEvent, type ReactNode} from 'react';
import {createPortal} from 'react-dom';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import {translate} from '@docusaurus/Translate';
import styles from './styles.module.css';

// A panel on the right of the screen over a full-width list, as on the matrix
// site: the list stays where it was, Esc or a click outside closes the panel,
// and its left edge drags to change the width (kept in localStorage).

const WIDTH_KEY = 'bench-drawer-width';
const MIN_WIDTH = 360;
const clampWidth = (w: number) => Math.max(MIN_WIDTH, Math.min(w, window.innerWidth - 80));

function savedWidth(): number {
  let saved = 0;
  try {
    saved = Number(localStorage.getItem(WIDTH_KEY));
  } catch {
    // storage blocked: the default width
  }
  return clampWidth(saved || Math.round(window.innerWidth * 0.55));
}

export default function SideDrawer({
  title,
  openUrl,
  onClose,
  children,
}: {
  title: string;
  openUrl: string; // the item's own page, for "open in a new tab"
  onClose: () => void;
  children: ReactNode;
}) {
  const [width, setWidth] = useState(savedWidth);
  const [dragging, setDragging] = useState(false);
  // A drag released outside the panel ends as a click on the overlay: that one does not close it.
  const resized = useRef(false);
  const body = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', onKey);
      document.body.style.overflow = overflow;
    };
  }, [onClose]);

  // A new item starts at its top.
  useEffect(() => {
    body.current?.scrollTo({top: 0});
  }, [openUrl]);

  const startResize = (e: ReactPointerEvent) => {
    e.preventDefault();
    setDragging(true);
    resized.current = true;
    let last = width;
    const onMove = (ev: PointerEvent) => {
      last = clampWidth(window.innerWidth - ev.clientX);
      setWidth(last);
    };
    const onUp = () => {
      setDragging(false);
      try {
        localStorage.setItem(WIDTH_KEY, String(last));
      } catch {
        // storage blocked: the width lasts until the page is left
      }
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      window.removeEventListener('pointercancel', onUp);
      window.removeEventListener('blur', onUp);
      setTimeout(() => (resized.current = false));
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    window.addEventListener('pointercancel', onUp);
    window.addEventListener('blur', onUp);
  };

  return createPortal(
    <div className={clsx(styles.overlay, dragging && styles.dragging)} onClick={() => !resized.current && onClose()}>
      <aside
        className={styles.panel}
        style={{width}}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onClick={e => e.stopPropagation()}>
        <div className={styles.resizer} onPointerDown={startResize} aria-hidden="true" />
        <header className={styles.header}>
          <span className={styles.title}>{title}</span>
          <Link className={styles.action} to={openUrl} target="_blank" rel="noopener noreferrer">
            {translate({id: 'drawer.open', message: 'Open in a new tab'})} ↗
          </Link>
          <button
            type="button"
            className={styles.action}
            onClick={onClose}
            title={translate({id: 'drawer.close', message: 'Close (Esc)'})}
            aria-label={translate({id: 'drawer.close', message: 'Close (Esc)'})}>
            ✕
          </button>
        </header>
        <div ref={body} className={styles.body}>
          {children}
        </div>
      </aside>
    </div>,
    document.body,
  );
}
