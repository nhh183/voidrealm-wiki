'use client';

import { useEffect, useMemo, useRef, useState } from 'react';
import wiki from './wiki-data.json';
import { followLink } from './links';

type Item = (typeof wiki.items)[number];
// 'Tất cả' và 'Cơ chế' đứng đầu, còn lại theo thứ tự trong dữ liệu
const categories = [
  { name: 'Tất cả', count: wiki.items.length },
  ...wiki.categories.filter((item) => item.count > 0).sort((a, b) => Number(b.name === 'Cơ chế') - Number(a.name === 'Cơ chế')),
];

function ItemImage({ item, large = false }: { item: Item; large?: boolean }) {
  const [failed, setFailed] = useState(false);
  if (!item.image || failed) return <span className={large ? 'image-fallback large' : 'image-fallback'}>◈</span>;
  return <img className={large ? 'item-image large' : 'item-image'} src={item.image} alt={`Ảnh ${item.title}`} loading={large ? 'eager' : 'lazy'} onError={() => setFailed(true)} />;
}

function ItemCard({ item, onOpen }: { item: Item; onOpen: (item: Item) => void }) {
  return (
    <button className="item-card" onClick={() => onOpen(item)}>
      <div className="card-cover"><ItemImage item={item} /></div>
      <div className="card-body">
        <h3>{item.title}</h3>
        {item.category !== 'Thay đổi bản gốc' && item.title !== item.originalTitle && <p className="original-title">{item.originalTitle}</p>}
        {item.category !== 'Thay đổi bản gốc' && <>
          <div className="property"><span className="property-dot" />{item.category}</div>
          <code>{item.code || `Không có`}</code>
        </>}
        <p className="summary">{item.summary || 'Chưa có mô tả.'}</p>
      </div>
    </button>
  );
}

const PANEL_KEY = 'peek-width';
const PANEL_DEFAULT = 720;
const clampWidth = (width: number) => Math.round(Math.max(420, Math.min(width, window.innerWidth - 40)));

// Chỉ được render sau khi bấm vào thẻ (phía client) nên đọc localStorage ngay được
function usePanelWidth() {
  const [width, setWidth] = useState(() => Number(window.localStorage.getItem(PANEL_KEY)) || PANEL_DEFAULT);
  const resize = (next: number) => {
    const value = clampWidth(next);
    setWidth(value);
    window.localStorage.setItem(PANEL_KEY, String(value));
  };
  return [width, resize] as const;
}

function DetailPanel({ item, onClose, onKeyword }: { item: Item; onClose: () => void; onKeyword: (title: string) => void }) {
  const [width, resize] = usePanelWidth();
  useEffect(() => {
    const close = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    window.addEventListener('keydown', close);
    return () => window.removeEventListener('keydown', close);
  }, [onClose]);

  return (
    <div className="peek-backdrop" onMouseDown={onClose}>
      <article className="peek" style={{ width }} role="dialog" aria-modal="true" aria-labelledby="detail-title" onMouseDown={(event) => event.stopPropagation()}>
        <div
          className="peek-resizer" role="separator" aria-orientation="vertical" aria-label="Chỉnh độ rộng bảng" aria-valuenow={width} tabIndex={0}
          title="Kéo để chỉnh độ rộng, nhấp đúp để về mặc định"
          onPointerDown={(event) => { event.preventDefault(); event.currentTarget.setPointerCapture(event.pointerId); }}
          onPointerMove={(event) => { if (event.currentTarget.hasPointerCapture(event.pointerId)) resize(event.currentTarget.parentElement!.getBoundingClientRect().right - event.clientX); }}
          onDoubleClick={() => resize(PANEL_DEFAULT)}
          onKeyDown={(event) => {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
            event.preventDefault(); resize(clampWidth(width) + (event.key === 'ArrowLeft' ? 40 : -40));
          }}
        />
        <div className="peek-scroll">
        <header className="peek-toolbar">
          <button onClick={onClose}>‹ <span>Quay lại danh sách</span></button>
        </header>
        <div className="peek-content">
          <div className="page-icon"><ItemImage item={item} large /></div>
          <p className="detail-kicker">{item.category}</p>
          <h1 id="detail-title">{item.title}</h1>
          {item.category !== 'Thay đổi bản gốc' && item.title !== item.originalTitle && <p className="chinese-title">{item.originalTitle}</p>}
          {item.category !== 'Thay đổi bản gốc' && <dl className="properties">
            <div><dt>Phân loại</dt><dd><span className="tag">{item.category}</span></dd></div>
            <div><dt>Mã prefab</dt><dd><code>{item.code || 'Không có'}</code></dd></div>
          </dl>}
          <div className="divider" />
          <section className="source-document">
            <h2>Thông tin</h2>
            <div className="rich-text" onClick={(event) => followLink(event, onKeyword)} dangerouslySetInnerHTML={{ __html: item.html }} />
          </section>
          {item.keywords.length > 0 && (
            <section className="relations">
              <h2>Vật phẩm liên quan</h2>
              <div>{item.keywords.map((keyword) => (
                <button key={`${keyword.originalTitle}-${keyword.title}`} onClick={() => onKeyword(keyword.originalTitle)}>
                  {keyword.image ? <img src={keyword.image} alt="" loading="lazy" /> : <span>◈</span>}<strong>{keyword.title}</strong>
                </button>
              ))}</div>
            </section>
          )}
        </div>
        </div>
      </article>
    </div>
  );
}

export default function Home() {
  const [category, setCategory] = useState('Tất cả');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<Item | null>(null);
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const shortcut = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault(); searchRef.current?.focus();
      }
    };
    window.addEventListener('keydown', shortcut);
    return () => window.removeEventListener('keydown', shortcut);
  }, []);

  const filtered = useMemo(() => {
    const needle = query.trim().toLocaleLowerCase('vi');
    return wiki.items.filter((item) => {
      if (category !== 'Tất cả' && !item.tags.includes(category)) return false;
      if (!needle) return true;
      return `${item.title} ${item.originalTitle} ${item.code} ${item.tags.join(' ')} ${item.summary}`.toLocaleLowerCase('vi').includes(needle);
    });
  }, [category, query]);
  function openKeyword(title: string) {
    const target = wiki.items.find((item) => item.originalTitle === title);
    if (target) setSelected(target); else { setSelected(null); setQuery(title); }
  }

  return (
    <div className="notion-app">
      <main className="workspace-main">
        <header className="page-topbar">
          <div className="topbar-brand"><span>Hư Không Dị Giới</span><b>/</b><strong>{category}</strong></div>
          <nav className="topbar-links" aria-label="Link Steam Workshop">
            <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=2526778484" target="_blank" rel="noreferrer">Mở link mod ↗</a>
            <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3849022794" target="_blank" rel="noreferrer">Mod Việt hóa ↗</a>
          </nav>
        </header>
        <div className="page">
          <div className="page-cover" />
          <div className="page-body">
            <div className="database-icon"><img src="/modicon.png" alt="Biểu tượng Hư Không Dị Giới" /></div>
            <h1>Hư Không Dị Giới</h1>
            <p className="page-description mod-intro">Hư Không Dị Giới (Void Realm) đưa thế giới Terraria vào Don&apos;t Starve Together với một kho nội dung lớn gồm vũ khí, trang bị, phụ kiện, sinh vật và boss. Mod còn mở rộng lối chơi bằng nhân vật riêng, hệ thống triệu hồi, rèn lại trang bị, Hex và chế độ Hành lang Hư không.</p>
            <section className="database">
              <div className="database-toolbar">
                <label className="database-search"><span>⌕</span><input ref={searchRef} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Tìm tên, mã prefab hoặc nội dung…" /><kbd>Ctrl K</kbd></label>
                <span className="result-count">{filtered.length} mục</span>
              </div>
              <nav className="database-tabs" aria-label="Danh mục">
                {categories.map((item) => <button key={item.name} className={category === item.name ? 'active' : ''} aria-pressed={category === item.name} onClick={() => setCategory(item.name)}>{item.name}<small>{item.count}</small></button>)}
              </nav>
              <div className="database-grid">{filtered.map((item) => <ItemCard key={item.id} item={item} onOpen={setSelected} />)}</div>
              {!filtered.length && <div className="empty-state"><span>⌕</span><h2>Không tìm thấy trang phù hợp</h2><p>Thử tên tiếng Việt, tiếng Trung hoặc mã prefab.</p></div>}
            </section>
          </div>
        </div>
      </main>
      {selected && <DetailPanel item={selected} onClose={() => setSelected(null)} onKeyword={openKeyword} />}
    </div>
  );
}
