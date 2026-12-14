// Tactics Forge board adapter.
// cm-chessboard (MIT) draws the board, pieces, markers and arrows. Move input (tap-to-move and drag)
// is handled here with Pointer Events and plain geometry, so it works the same with a mouse, a trackpad
// and a finger, also inside an embedded page on a phone.
// Interface used by the app:
//   set({ fen, orientation, lastMove, check, highlight: { custom }, movable: { color, dests, events: { after } } })
//   move(from, to), setAutoShapes([{ orig, dest, brush }]), toggleOrientation(), orientation(), destroy()
import { Chessboard, COLOR, BORDER_TYPE, Markers, Arrows } from './cm-chessboard.js';

const MK = {
  last: { class: 'mk-last', slice: 'markerSquare' },
  check: { class: 'mk-check', slice: 'markerCircleFilled' },
  hint: { class: 'mk-hint', slice: 'markerFrame' },
  wrong: { class: 'mk-wrong', slice: 'markerSquare' },
  good: { class: 'mk-good', slice: 'markerSquare' },
  sel: { class: 'mk-sel', slice: 'markerSquare' },
  hover: { class: 'mk-hover', slice: 'markerFrame' },
  dest: { class: 'mk-dest', slice: 'markerDot', position: 'above' },
  take: { class: 'mk-take', slice: 'markerCircle' }
};
const ARROW = { yellow: { class: 'arrow-warning' }, green: { class: 'arrow-success' }, red: { class: 'arrow-danger' } };
const FILES = 'abcdefgh';
const DRAG_START_PX = 6;
const toColor = c => (c === 'black' ? COLOR.black : COLOR.white);

export function createBoard(el, cfg = {}) {
  const cb = new Chessboard(el, {
    position: cfg.fen || '8/8/8/8/8/8/8/8',
    orientation: toColor(cfg.orientation),
    assetsUrl: './',
    assetsCache: true, // the sprites are already in the page, so nothing is downloaded
    style: { cssClass: 'tforge', borderType: BORDER_TYPE.none, showCoordinates: true, animationDuration: 220 },
    extensions: [{ class: Markers, props: { autoMarkers: null } }, { class: Arrows }]
  });
  const movable = { color: null, dests: new Map(), after: null };
  let selected = null; // square of the piece picked up by a tap
  let press = null; // { id, from, x, y, dragging, ghost, hidden }

  // ---- geometry: which square is under a point ----
  const svg = () => el.querySelector('svg.cm-chessboard');
  function squareAt(x, y) {
    const s = svg(); if (!s) return null;
    const r = s.getBoundingClientRect();
    const f = Math.floor((x - r.left) / (r.width / 8)), k = Math.floor((y - r.top) / (r.height / 8));
    if (f < 0 || f > 7 || k < 0 || k > 7) return null;
    return cb.getOrientation() === COLOR.white ? FILES[f] + (8 - k) : FILES[7 - f] + (k + 1);
  }
  const mine = sq => { const p = sq && cb.getPiece(sq); return !!p && !!movable.color && p[0] === movable.color[0]; };

  // ---- markers ----
  const clearDests = () => { cb.removeMarkers(MK.dest); cb.removeMarkers(MK.take); cb.removeMarkers(MK.sel); cb.removeMarkers(MK.hover); };
  function select(sq) {
    clearDests(); selected = sq;
    if (!sq) return;
    cb.addMarker(MK.sel, sq);
    for (const to of movable.dests.get(sq) || []) cb.addMarker(cb.getPiece(to) ? MK.take : MK.dest, to);
  }
  function commit(from, to, animate) {
    select(null);
    cb.movePiece(from, to, animate);
    const after = movable.after;
    if (after) setTimeout(() => after(from, to), 0);
  }
  const legal = (from, to) => (movable.dests.get(from) || []).includes(to);

  // ---- dragging: a copy of the piece follows the pointer ----
  function startDrag(p) {
    p.dragging = true;
    const piece = cb.getPiece(p.from), s = svg(), size = s.getBoundingClientRect().width / 8;
    const g = s.querySelector(`.pieces g[data-square="${p.from}"]`);
    if (g) { g.style.opacity = '0.25'; p.hidden = g; }
    const ghost = document.createElement('div');
    ghost.setAttribute('aria-hidden', 'true');
    ghost.style.cssText = `position:fixed;left:0;top:0;width:${size}px;height:${size}px;pointer-events:none;z-index:70;will-change:transform`;
    ghost.innerHTML = `<svg viewBox="0 0 40 40" width="100%" height="100%"><use href="#${piece}"></use></svg>`;
    document.body.appendChild(ghost);
    p.ghost = ghost; p.size = size;
  }
  function moveGhost(p, x, y) {
    if (!p.ghost) return;
    p.ghost.style.transform = `translate(${x - p.size / 2}px, ${y - p.size / 2}px)`;
    cb.removeMarkers(MK.hover);
    const sq = squareAt(x, y);
    if (sq && legal(p.from, sq)) cb.addMarker(MK.hover, sq);
  }
  function endDrag(p) {
    if (p.ghost) p.ghost.remove();
    if (p.hidden) p.hidden.style.opacity = '';
    p.ghost = p.hidden = null;
  }

  // ---- pointer events ----
  function down(e) {
    if (!movable.color || (e.pointerType === 'mouse' && e.button !== 0) || press) return;
    const sq = squareAt(e.clientX, e.clientY);
    if (!sq) return;
    if (selected && sq !== selected && legal(selected, sq)) { e.preventDefault(); commit(selected, sq, true); return; }
    if (mine(sq) && movable.dests.has(sq)) {
      e.preventDefault();
      if (sq !== selected) select(sq);
      press = { id: e.pointerId, from: sq, x: e.clientX, y: e.clientY, dragging: false };
      try { el.setPointerCapture(e.pointerId); } catch (err) {}
      return;
    }
    if (selected) select(null);
  }
  function move(e) {
    if (!press || e.pointerId !== press.id) return;
    e.preventDefault();
    if (!press.dragging && Math.hypot(e.clientX - press.x, e.clientY - press.y) > DRAG_START_PX) startDrag(press);
    if (press.dragging) moveGhost(press, e.clientX, e.clientY);
  }
  function up(e) {
    if (!press || e.pointerId !== press.id) return;
    const p = press; press = null;
    try { el.releasePointerCapture(e.pointerId); } catch (err) {}
    if (!p.dragging) return; // a tap: the piece stays selected until the next tap
    endDrag(p);
    const sq = squareAt(e.clientX, e.clientY);
    if (sq && sq !== p.from && legal(p.from, sq)) commit(p.from, sq, false);
    else select(p.from); // dropped back or off the board: keep it selected
  }
  function cancel(e) {
    if (!press || (e && e.pointerId !== press.id)) return;
    endDrag(press); press = null; select(null);
  }
  el.addEventListener('pointerdown', down);
  el.addEventListener('pointermove', move);
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', cancel);
  el.addEventListener('lostpointercapture', e => { if (press && e.pointerId === press.id && press.dragging) cancel(e); });
  el.addEventListener('contextmenu', e => e.preventDefault());

  const kingSquare = color => {
    const want = color === 'white' ? 'wk' : 'bk';
    for (const f of FILES) for (let r = 1; r <= 8; r++) if (cb.getPiece(f + r) === want) return f + r;
    return null;
  };

  return {
    set(c) {
      if (c.orientation) cb.setOrientation(toColor(c.orientation));
      if (c.fen) cb.setPosition(c.fen, true);
      if (c.lastMove) { cb.removeMarkers(MK.last); cb.addMarker(MK.last, c.lastMove[0]); cb.addMarker(MK.last, c.lastMove[1]); }
      if ('check' in c) { cb.removeMarkers(MK.check); const k = c.check ? kingSquare(c.check) : null; if (k) cb.addMarker(MK.check, k); }
      if (c.highlight && c.highlight.custom) {
        for (const t of ['hint', 'wrong', 'good']) cb.removeMarkers(MK[t]);
        for (const [sq, t] of c.highlight.custom) if (MK[t]) cb.addMarker(MK[t], sq);
      }
      if (c.movable) {
        if ('dests' in c.movable) movable.dests = c.movable.dests || new Map();
        if (c.movable.events && c.movable.events.after) movable.after = c.movable.events.after;
        if ('color' in c.movable) {
          movable.color = c.movable.color || null;
          if (press) cancel();
          select(null);
        }
      }
    },
    move(from, to) { cb.movePiece(from, to, true); },
    setAutoShapes(shapes) {
      cb.removeArrows();
      for (const s of shapes || []) cb.addArrow(ARROW[s.brush] || ARROW.yellow, s.orig, s.dest);
    },
    toggleOrientation() { cb.setOrientation(cb.getOrientation() === COLOR.white ? COLOR.black : COLOR.white, true); },
    orientation() { return cb.getOrientation() === COLOR.white ? 'white' : 'black'; },
    destroy() { if (press) cancel(); cb.destroy(); }
  };
}
