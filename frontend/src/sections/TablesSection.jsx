import { useEffect, useRef, useState } from 'react';
import editor from './tables.html?raw';

// Keep the grid's keyboard handlers and styles inside its own document.
// Only static markup goes into srcDoc; data is passed as objects after load.
export default function TablesSection({ api }) {
  const [error, setError] = useState('');
  const frame = useRef(null);
  const latest = useRef(api);
  useEffect(() => { latest.current = api; }, [api]);
  useEffect(() => {
    function guard(event) {
      if (frame.current?.contentWindow?.hasChanges?.()) {
        event.preventDefault();
        event.returnValue = true;
      }
    }
    window.addEventListener('beforeunload', guard);
    return () => window.removeEventListener('beforeunload', guard);
  }, []);

  async function load() {
    try {
      const data = await latest.current.readTables();
      if (!frame.current) return;
      let revision = data.revision;
      frame.current.contentWindow.openBooks(data.books, async books => {
        const result = await latest.current.saveTables(revision, books);
        revision = result.revision;
      });
    } catch {
      setError('Не удалось загрузить таблицы.');
    }
  }

  if (error) return <div role="alert">{error} <button onClick={() => setError('')}>Повторить</button></div>;
  return <iframe ref={frame} id="tables-editor" title="Таблицы" srcDoc={editor}
    onLoad={load} style={{ display: 'block', border: 0, width: '100%', height: '100%', minHeight: 450 }} />;
}
