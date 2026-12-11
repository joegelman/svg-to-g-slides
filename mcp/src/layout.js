// Where shapes land on the slide, in points on a default 16:9 deck (720 × 405 pt). The same
// arithmetic as svgslid.es/icons (icons.js copyForSlides, gridLayout) and /copy (copy.js), so an
// icon copied here lands where it would from the site.
import { DOMParser } from 'linkedom';

export const SLIDE_W = 720, SLIDE_H = 405;
export const SIZES = { small: 36, medium: 72, large: 144 };

// The root's viewBox, as the converter reads it (default 0 0 100 100).
export function viewBoxOf(svg) {
  const root = new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement;
  const p = String((root && root.getAttribute && root.getAttribute('viewBox')) || '0 0 100 100').trim().split(/\s+/).map(Number);
  return p.length === 4 && p.every(Number.isFinite) ? p : [0, 0, 100, 100];
}

// One SVG: its longest side `s` points, centered.
export function single(svg, s) {
  const [, , w, h] = viewBoxOf(svg);
  const bw = w >= h ? s : s * w / h, bh = h >= w ? s : s * h / w;
  return { kind: 'box', x: (SLIDE_W - bw) / 2, y: (SLIDE_H - bh) / 2, w: bw, h: bh };
}

// Several: a centered grid of equal cells, as many columns as suit the slide, cells no larger than
// `s` and small enough to fit inside a half-inch margin, the gap half a cell.
export function grid(n, s) {
  const M = 36, R = 0.5;
  const cols = Math.min(n, Math.max(1, Math.ceil(Math.sqrt(n * SLIDE_W / SLIDE_H))));
  const rows = Math.ceil(n / cols);
  const cell = Math.min(s, (SLIDE_W - 2 * M) / (cols + (cols - 1) * R), (SLIDE_H - 2 * M) / (rows + (rows - 1) * R));
  const gap = cell * R;
  return { kind: 'grid', cols, cell, gap, x: (SLIDE_W - (cols * cell + (cols - 1) * gap)) / 2, y: (SLIDE_H - (rows * cell + (rows - 1) * gap)) / 2 };
}

// size: small | medium | large; size_pt wins when given. Icons default to medium, other SVGs to large.
export function sizePt({ size, size_pt } = {}, allIcons = true) {
  if (Number.isFinite(size_pt) && size_pt >= 8 && size_pt <= 700) return size_pt;
  return SIZES[size] || (allIcons ? SIZES.medium : SIZES.large);
}

export function layoutFor(svgs, s) {
  return svgs.length === 1 ? single(svgs[0], s) : grid(svgs.length, s);
}
