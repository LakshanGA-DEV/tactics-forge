// Tactics Forge board adapter.
// Wraps cm-chessboard (MIT) behind the small interface the app uses:
//   set({ fen, orientation, lastMove, check, highlight: { custom }, movable: { color, dests, events: { after } } })
//   move(from, to), setAutoShapes([{ orig, dest, brush }]), toggleOrientation(), destroy()
import { Chessboard, COLOR, INPUT_EVENT_TYPE, BORDER_TYPE, Markers, Arrows } from './cm-chessboard.js';

const MK = {
  last: { class: 'mk-last', slice: 'markerSquare' },
  check: { class: 'mk-check', slice: 'markerCircleFilled' },
  hint: { class: 'mk-hint', slice: 'markerFrame' },
  wrong: { class: 'mk-wrong', slice: 'markerSquare' },
  good: { class: 'mk-good', slice: 'markerSquare' },
  sel: { class: 'mk-sel', slice: 'markerSquare' },
  dest: { class: 'mk-dest', slice: 'markerDot', position: 'above' },
  take: { class: 'mk-take', slice: 'markerCircle' }
};
const ARROW = { yellow: { class: 'arrow-warning' }, green: { class: 'arrow-success' }, red: { class: 'arrow-danger' } };
const toColor = c => (c === 'black' ? COLOR.black : COLOR.white);

export function createBoard(el, cfg = {}) {
  const cb = new Chessboard(el, {
    position: cfg.fen || '8/8/8/8/8/8/8/8',
    orientation: toColor(cfg.orientation),
    assetsUrl: './',
    assetsCache: true, // sprites are already in the page, so nothing is downloaded
    style: { cssClass: 'tforge', borderType: BORDER_TYPE.none, showCoordinates: true, animationDuration: 220 },
    extensions: [{ class: Markers, props: { autoMarkers: null } }, { class: Arrows }]
  });
  let movable = { color: null, dests: new Map(), after: null };

  const clearDests = () => { cb.removeMarkers(MK.dest); cb.removeMarkers(MK.take); cb.removeMarkers(MK.sel); };
  const showDests = from => {
    clearDests();
    cb.addMarker(MK.sel, from);
    for (const to of movable.dests.get(from) || []) cb.addMarker(cb.getPiece(to) ? MK.take : MK.dest, to);
  };
  const onInput = e => {
    switch (e.type) {
      case INPUT_EVENT_TYPE.moveInputStarted:
        if (!movable.dests.has(e.squareFrom)) return false;
        showDests(e.squareFrom);
        return true;
      case INPUT_EVENT_TYPE.validateMoveInput: {
        clearDests();
        const ok = (movable.dests.get(e.squareFrom) || []).includes(e.squareTo);
        if (ok && movable.after) { const cbk = movable.after, f = e.squareFrom, t = e.squareTo; setTimeout(() => cbk(f, t), 0); }
        return ok;
      }
      case INPUT_EVENT_TYPE.moveInputCanceled:
        clearDests();
        return true;
      default:
        return true;
    }
  };
  const kingSquare = color => {
    const want = color === 'white' ? 'wk' : 'bk';
    for (const f of 'abcdefgh') for (let r = 1; r <= 8; r++) if (cb.getPiece(f + r) === want) return f + r;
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
          if (cb.isMoveInputEnabled()) cb.disableMoveInput();
          clearDests();
          if (movable.color) cb.enableMoveInput(onInput, toColor(movable.color));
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
    destroy() { try { if (cb.isMoveInputEnabled()) cb.disableMoveInput(); } catch (e) {} cb.destroy(); }
  };
}
