import type { MouseEvent } from 'react';
import wiki from './wiki-data.json';

/** Link nội bộ trong bài (#prefab) mở thẳng mục tương ứng. */
export function followLink(event: MouseEvent, open: (originalTitle: string) => void) {
  const link = (event.target as HTMLElement).closest('a[href^="#"]');
  if (!link) return;
  event.preventDefault();
  const code = decodeURIComponent(link.getAttribute('href')!.slice(1));
  const target = wiki.items.find((item) => item.anchor === code);
  if (target) open(target.originalTitle);
}
