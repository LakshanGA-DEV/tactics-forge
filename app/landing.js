(function () {
        "use strict";
        var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

        /* ============ marquee ============ */
        var words = ["Fork", "Pin", "Windmill", "Skewer", "Deflection", "Mate in 2", "Decoy", "Discovered check", "Zugzwang", "Back rank"];
        var half = words.map(function (w) { return "<span>" + w + "<i>♞</i></span>"; }).join("");
        document.getElementById("marqueeTrack").innerHTML = half + half;

        /* ============ rating ladder ============ */
        var ladder = document.getElementById("ladder");
        var ladderVal = document.getElementById("ladderVal");
        var ladderName = document.getElementById("ladderName");
        var ladderNote = document.getElementById("ladderNote");
        var bands = [
          [1200, "Beginner", "Hanging pieces and one-move mates. The patterns every player meets first."],
          [1500, "Improving club player", "Forks and pins on sight. Combinations start running two moves deep."],
          [1800, "Club player", "One-move tactics stop being free. Two-move combinations start appearing."],
          [2100, "Expert track", "Quiet moves, decoys and deflection — the tactic hides behind a threat."],
          [2400, "Master", "Long forcing lines where every reply has been calculated in advance."],
          [2650, "Grandmaster", "Combinations that look like positional play until the hammer falls."],
          [2801, "World-class", "The top of the forge. Puzzles from the sharpest games ever played."]
        ];
        function updateLadder() {
          var v = parseInt(ladder.value, 10);
          ladderVal.textContent = v;
          for (var i = 0; i < bands.length; i++) {
            if (v < bands[i][0]) { ladderName.textContent = bands[i][1]; ladderNote.textContent = bands[i][2]; break; }
          }
        }
        ladder.addEventListener("input", updateLadder);
        updateLadder();

        /* ============ accordion rows ============ */
        document.querySelectorAll(".row-btn").forEach(function (btn) {
          btn.addEventListener("click", function () {
            var row = btn.parentElement;
            var open = row.classList.toggle("open");
            btn.setAttribute("aria-expanded", open ? "true" : "false");
          });
        });

        /* ============ reveal on scroll ============ */
        if ("IntersectionObserver" in window && !reduced) {
          var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
          }, { threshold: 0.12 });
          document.querySelectorAll(".reveal").forEach(function (el) { io.observe(el); });
        } else {
          document.querySelectorAll(".reveal").forEach(function (el) { el.classList.add("in"); });
        }

        /* ============ chessboard ============ */
        var GLYPH = { k: "♚", q: "♛", r: "♜", b: "♝", n: "♞", p: "♟" };

        // Pieces: square -> [type, colour]. Steps: [from, to, notation, note]
        var MOTIFS = {
          fork: {
            name: "The Fork",
            intro: "White to move. The black king and rook sit on the same rank — <b>one knight can attack both.</b>",
            hintPiece: "Hint 1 — the piece: the <b>knight on d5</b> does the damage.",
            hintArrow: "Hint 2 — the arrow: check the king, and the rook is forked.",
            solved: "<b>Fork complete.</b> Check, king steps away, rook falls. One knight, two targets.",
            pieces: { g1: ["k","w"], d5: ["n","w"], f2: ["p","w"], g2: ["p","w"], h2: ["p","w"],
                      e8: ["k","b"], a8: ["r","b"], a7: ["p","b"], b7: ["p","b"], e6: ["p","b"], f7: ["p","b"] },
            steps: [
              ["d5", "c7", "Nc7+", "Check — and the knight also attacks the rook on a8. That's the fork."],
              ["e8", "e7", "…Ke7", "The king must step out of check. It can't defend the rook too."],
              ["c7", "a8", "Nxa8", "Rook captured. The fork wins a whole rook for nothing."]
            ]
          },
          pin: {
            name: "The Pin",
            intro: "White to move. The black queen stands directly in front of her king — <b>pin her to him.</b>",
            hintPiece: "Hint 1 — the piece: the <b>rook on d1</b> swings to the e-file.",
            hintArrow: "Hint 2 — the arrow: Re1 pins the queen against the king. She cannot move.",
            solved: "<b>Pin complete.</b> A queen for a rook — the pinned piece was never really free.",
            pieces: { g1: ["k","w"], d1: ["r","w"], c3: ["b","w"], f2: ["p","w"], g2: ["p","w"], h2: ["p","w"],
                      e8: ["k","b"], e7: ["q","b"], d7: ["p","b"], f7: ["p","b"], g7: ["p","b"], h7: ["p","b"] },
            steps: [
              ["d1", "e1", "Re1!", "The queen is pinned to the king — moving her exposes check. (Qxe1 fails to Bxe1.)"],
              ["d7", "d6", "…d6", "Black shuffles a pawn. The pin doesn't care."],
              ["e1", "e7", "Rxe7+", "The rook takes the pinned queen with check."],
              ["e8", "e7", "…Kxe7", "King recaptures the rook — but a queen for a rook is a rout."]
            ]
          },
          windmill: {
            name: "The Windmill",
            intro: "White to move. The bishop on b2 aims at the corner, masked by its own rook — <b>turn the windmill.</b>",
            hintPiece: "Hint 1 — the piece: the <b>rook on g7</b> is the blade of the windmill.",
            hintArrow: "Hint 2 — the arrow: every rook move uncovers check from the bishop.",
            solved: "<b>The windmill turns.</b> Check, return, check, capture — the king just watches his army fall.",
            pieces: { g1: ["k","w"], b2: ["b","w"], g7: ["r","w"], f2: ["p","w"], g2: ["p","w"], h2: ["p","w"],
                      h8: ["k","b"], a8: ["r","b"], a7: ["p","b"], b7: ["p","b"], f7: ["p","b"] },
            steps: [
              ["g7", "f7", "Rxf7+", "Discovered check from the bishop — and a pawn falls for free."],
              ["h8", "g8", "…Kg8", "The king's only move."],
              ["f7", "g7", "Rg7+", "The rook returns with check, re-masking the bishop."],
              ["g8", "h8", "…Kh8", "Back to the corner. The windmill resets."],
              ["g7", "b7", "Rxb7+", "Another discovered check, another pawn harvested."],
              ["h8", "g8", "…Kg8", "Only move again."],
              ["b7", "g7", "Rg7+", "And back it comes. Torre beat Lasker exactly like this in 1925."],
              ["g8", "h8", "…Kh8", "The king shuttles. The rook collects. That's the windmill."]
            ]
          },
          mate: {
            name: "Arabian Mate",
            intro: "White to move. Knight and rook against a cornered king — <b>mate in one.</b>",
            hintPiece: "Hint 1 — the piece: the <b>rook on h3</b> delivers it; the knight covers the escape.",
            hintArrow: "Hint 2 — the arrow: Rh8 is checkmate. The knight guards h8 and h6.",
            solved: "<b>Checkmate.</b> The Arabian mate — rook and knight, the oldest mating pattern in chess.",
            pieces: { g1: ["k","w"], f7: ["n","w"], h3: ["r","w"], f2: ["p","w"], g2: ["p","w"],
                      h8: ["k","b"], g7: ["p","b"], a7: ["p","b"], b7: ["p","b"] },
            steps: [
              ["h3", "h8", "Rh8#", "Checkmate. Kxh8 is illegal — the knight on f7 covers h8. No flight, no block, no capture."]
            ]
          }
        };

        var canvas = document.getElementById("board");
        var ctx = canvas.getContext("2d");
        var caption = document.getElementById("caption");
        var notation = document.getElementById("notation");
        var hintBtn = document.getElementById("hintBtn");
        var motifName = document.getElementById("motifName");
        var toMove = document.getElementById("toMove");
        var dots = [document.getElementById("hd1"), document.getElementById("hd2"), document.getElementById("hd3")];

        var current = "fork";
        var board = {};          // square -> [type, colour]
        var stage = 0;           // 0 idle, 1 piece, 2 arrow, 3 playing/done
        var playing = false;
        var anim = null;         // {piece, fromXY, toXY, t, capturedSq, capturedPiece}
        var lastMove = null;     // [from, to]
        var checkSq = null;
        var mateStamp = false;
        var pulseStart = performance.now();
        var rafId = null;

        function sqXY(sq) { return [sq.charCodeAt(0) - 97, 8 - parseInt(sq[1], 10)]; } // file, rank-from-top
        function colors() {
          var cs = getComputedStyle(document.documentElement);
          return {
            light: cs.getPropertyValue("--sq-light").trim(),
            dark: cs.getPropertyValue("--sq-dark").trim(),
            pw: cs.getPropertyValue("--piece-w").trim(),
            pwe: cs.getPropertyValue("--piece-w-edge").trim(),
            pb: cs.getPropertyValue("--piece-b").trim(),
            pbe: cs.getPropertyValue("--piece-b-edge").trim(),
            ember: cs.getPropertyValue("--ember").trim()
          };
        }

        function draw(now) {
          var size = canvas.width;
          var cell = size / 8;
          var c = colors();
          ctx.clearRect(0, 0, size, size);

          for (var f = 0; f < 8; f++) {
            for (var r = 0; r < 8; r++) {
              ctx.fillStyle = (f + r) % 2 === 0 ? c.light : c.dark;
              ctx.fillRect(f * cell, r * cell, cell, cell);
            }
          }
          // last-move tint
          if (lastMove) {
            ctx.fillStyle = "rgba(255,106,38,0.35)";
            lastMove.forEach(function (sq) {
              var xy = sqXY(sq);
              ctx.fillRect(xy[0] * cell, xy[1] * cell, cell, cell);
            });
          }
          // check glow
          if (checkSq) {
            var cxy = sqXY(checkSq);
            var grad = ctx.createRadialGradient((cxy[0] + 0.5) * cell, (cxy[1] + 0.5) * cell, cell * 0.1, (cxy[0] + 0.5) * cell, (cxy[1] + 0.5) * cell, cell * 0.72);
            grad.addColorStop(0, "rgba(255,60,20,0.75)");
            grad.addColorStop(1, "rgba(255,60,20,0)");
            ctx.fillStyle = grad;
            ctx.fillRect(cxy[0] * cell, cxy[1] * cell, cell, cell);
          }
          // coordinates
          ctx.font = "600 " + Math.round(cell * 0.2) + "px 'IBM Plex Mono', monospace";
          for (var i = 0; i < 8; i++) {
            ctx.fillStyle = i % 2 === 0 ? c.dark : c.light;
            ctx.textAlign = "left"; ctx.textBaseline = "top";
            ctx.fillText(String(8 - i), 4, i * cell + 3);
            ctx.fillStyle = i % 2 === 0 ? c.light : c.dark;
            ctx.textAlign = "right"; ctx.textBaseline = "bottom";
            ctx.fillText("abcdefgh"[i], (i + 1) * cell - 4, size - 3);
          }

          var motif = MOTIFS[current];
          var firstStep = motif.steps[0];

          // hint stage 1: pulse ring on the piece to move
          if (stage === 1 && !playing) {
            var pxy = sqXY(firstStep[0]);
            var t = reduced ? 0.5 : ((now - pulseStart) % 1400) / 1400;
            ctx.strokeStyle = c.ember;
            ctx.lineWidth = 4;
            ctx.globalAlpha = 0.95 - t * 0.55;
            ctx.beginPath();
            ctx.arc((pxy[0] + 0.5) * cell, (pxy[1] + 0.5) * cell, cell * (0.34 + t * 0.16), 0, Math.PI * 2);
            ctx.stroke();
            ctx.globalAlpha = 1;
            ctx.fillStyle = "rgba(255,106,38,0.28)";
            ctx.fillRect(pxy[0] * cell, pxy[1] * cell, cell, cell);
          }

          // pieces (skip the one being animated; draw captured fading under it)
          Object.keys(board).forEach(function (sq) {
            if (anim && sq === anim.fromSq) return;
            var xy = sqXY(sq);
            var alpha = 1;
            if (anim && sq === anim.toSq && anim.captured) alpha = Math.max(0, 1 - anim.t * 1.6);
            drawPiece(board[sq], (xy[0] + 0.5) * cell, (xy[1] + 0.54) * cell, cell, c, alpha);
          });

          // hint stage 2: arrow
          if (stage === 2 && !playing) {
            drawArrow(firstStep[0], firstStep[1], cell, c.ember);
            // pin line extension: show the line through to the king
            if (current === "pin") drawArrow("e1", "e8", cell, c.ember, true);
            if (current === "fork") { drawArrow("c7", "e8", cell, c.ember, true); drawArrow("c7", "a8", cell, c.ember, true); }
            if (current === "windmill") drawArrow("b2", "h8", cell, c.ember, true);
          }

          // animated piece on top
          if (anim) {
            var e = easeInOut(Math.min(anim.t, 1));
            var x = anim.fx + (anim.tx - anim.fx) * e;
            var y = anim.fy + (anim.ty - anim.fy) * e;
            if (anim.piece[0] === "n") y -= Math.sin(e * Math.PI) * cell * 0.45; // knight hop
            drawPiece(anim.piece, x, y, cell * (1 + Math.sin(e * Math.PI) * 0.12), c, 1);
          }

          if (mateStamp) {
            ctx.save();
            ctx.translate(size / 2, size / 2);
            ctx.rotate(-0.14);
            ctx.font = Math.round(size * 0.16) + "px Anton, sans-serif";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.lineWidth = 6; ctx.strokeStyle = c.ember;
            var w = ctx.measureText("MATE").width;
            ctx.strokeRect(-w / 2 - 26, -size * 0.105, w + 52, size * 0.21);
            ctx.fillStyle = c.ember;
            ctx.fillText("MATE", 0, 4);
            ctx.restore();
          }
        }

        function drawPiece(piece, x, y, cell, c, alpha) {
          ctx.save();
          ctx.globalAlpha = alpha;
          ctx.font = Math.round(cell * 0.78) + "px 'Segoe UI Symbol', 'Noto Sans Symbols 2', 'DejaVu Sans', sans-serif";
          ctx.textAlign = "center"; ctx.textBaseline = "middle";
          ctx.shadowColor = "rgba(0,0,0,0.35)";
          ctx.shadowBlur = cell * 0.06;
          ctx.shadowOffsetY = cell * 0.045;
          ctx.lineWidth = Math.max(1.6, cell * 0.028);
          ctx.strokeStyle = piece[1] === "w" ? c.pwe : c.pbe;
          ctx.fillStyle = piece[1] === "w" ? c.pw : c.pb;
          var g = GLYPH[piece[0]];
          ctx.strokeText(g, x, y);
          ctx.fillText(g, x, y);
          ctx.restore();
        }

        function drawArrow(fromSq, toSq, cell, color, dashed) {
          var a = sqXY(fromSq), b = sqXY(toSq);
          var x1 = (a[0] + 0.5) * cell, y1 = (a[1] + 0.5) * cell;
          var x2 = (b[0] + 0.5) * cell, y2 = (b[1] + 0.5) * cell;
          var ang = Math.atan2(y2 - y1, x2 - x1);
          var shrink = cell * 0.34;
          var sx = x1 + Math.cos(ang) * cell * 0.18, sy = y1 + Math.sin(ang) * cell * 0.18;
          var ex = x2 - Math.cos(ang) * shrink, ey = y2 - Math.sin(ang) * shrink;
          ctx.save();
          ctx.strokeStyle = color; ctx.fillStyle = color;
          ctx.lineWidth = cell * (dashed ? 0.07 : 0.13);
          ctx.lineCap = "round";
          ctx.globalAlpha = dashed ? 0.55 : 0.92;
          if (dashed) ctx.setLineDash([cell * 0.14, cell * 0.11]);
          ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.stroke();
          ctx.setLineDash([]);
          var head = cell * (dashed ? 0.2 : 0.3);
          ctx.beginPath();
          ctx.moveTo(x2 - Math.cos(ang) * cell * 0.06, y2 - Math.sin(ang) * cell * 0.06);
          ctx.lineTo(ex + Math.cos(ang + 2.55) * head, ey + Math.sin(ang + 2.55) * head);
          ctx.lineTo(ex + Math.cos(ang - 2.55) * head, ey + Math.sin(ang - 2.55) * head);
          ctx.closePath(); ctx.fill();
          ctx.restore();
        }

        function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }

        function loop(now) {
          draw(now || performance.now());
          if (stage === 1 && !playing && !reduced) rafId = requestAnimationFrame(loop);
        }
        function kick() { if (rafId) cancelAnimationFrame(rafId); rafId = requestAnimationFrame(loop); }

        function fitCanvas() {
          var rect = canvas.getBoundingClientRect();
          var dpr = Math.min(window.devicePixelRatio || 1, 2);
          var px = Math.max(280, Math.round(rect.width * dpr));
          if (canvas.width !== px) { canvas.width = px; canvas.height = px; }
          kick();
        }

        function findKing(colour) {
          var found = null;
          Object.keys(board).forEach(function (sq) {
            if (board[sq][0] === "k" && board[sq][1] === colour) found = sq;
          });
          return found;
        }

        function setStageUI() {
          dots.forEach(function (d, i) { d.classList.toggle("on", stage > i); });
          if (stage === 0) hintBtn.textContent = "Hint 1 — which piece?";
          else if (stage === 1) hintBtn.textContent = "Hint 2 — show the arrow";
          else if (stage === 2) hintBtn.textContent = "Hint 3 — play the solution";
          else hintBtn.textContent = "↺ Replay the solution";
          hintBtn.disabled = playing;
        }

        function reset(motifKey) {
          current = motifKey || current;
          var motif = MOTIFS[current];
          board = JSON.parse(JSON.stringify(motif.pieces));
          stage = 0; playing = false; anim = null; lastMove = null; checkSq = null; mateStamp = false;
          motifName.textContent = motif.name;
          toMove.textContent = "White to move";
          caption.innerHTML = motif.intro;
          notation.innerHTML = motif.steps.map(function (s, i) {
            return (i % 2 === 0 ? Math.floor(i / 2) + 1 + ". " : "") + "···";
          }).join("  ");
          document.querySelectorAll(".motif-btn").forEach(function (b) {
            b.setAttribute("aria-pressed", b.dataset.motif === current ? "true" : "false");
          });
          setStageUI();
          kick();
        }

        function playSequence() {
          var motif = MOTIFS[current];
          board = JSON.parse(JSON.stringify(motif.pieces));
          lastMove = null; checkSq = null; mateStamp = false;
          playing = true;
          setStageUI();
          var idx = 0;
          var played = [];

          function nextStep() {
            if (idx >= motif.steps.length) {
              playing = false;
              caption.innerHTML = motif.solved;
              toMove.textContent = current === "mate" ? "Checkmate" : "Puzzle solved";
              setStageUI();
              kick();
              return;
            }
            var step = motif.steps[idx];
            var from = step[0], to = step[1], note = step[2], text = step[3];
            var piece = board[from];
            var captured = board[to] || null;
            var cell = canvas.width / 8;
            var a = sqXY(from), b = sqXY(to);
            anim = {
              piece: piece, fromSq: from, toSq: to, captured: !!captured, t: 0,
              fx: (a[0] + 0.5) * cell, fy: (a[1] + 0.54) * cell,
              tx: (b[0] + 0.5) * cell, ty: (b[1] + 0.54) * cell
            };
            caption.innerHTML = text;
            toMove.textContent = piece[1] === "w" ? "White plays " + note : "Black replies " + note;
            var dur = reduced ? 60 : (piece[0] === "n" ? 620 : 540);
            var start = performance.now();
            function frame(now) {
              anim.t = Math.min(1, (now - start) / dur);
              draw(now);
              if (anim.t < 1) { requestAnimationFrame(frame); return; }
              // commit move
              delete board[from];
              board[to] = piece;
              anim = null;
              lastMove = [from, to];
              played.push(note);
              notation.innerHTML = motif.steps.map(function (s, i) {
                var prefix = i % 2 === 0 ? Math.floor(i / 2) + 1 + ". " : "";
                return prefix + (i < played.length ? '<span class="played">' + played[i] + "</span>" : "···");
              }).join("  ");
              checkSq = /[+#]$/.test(note) ? findKing(piece[1] === "w" ? "b" : "w") : null;
              if (note.slice(-1) === "#") mateStamp = true;
              draw(performance.now());
              idx++;
              setTimeout(nextStep, reduced ? 120 : 780);
            }
            requestAnimationFrame(frame);
          }
          setTimeout(nextStep, reduced ? 60 : 350);
        }

        hintBtn.addEventListener("click", function () {
          if (playing) return;
          var motif = MOTIFS[current];
          if (stage === 0) {
            stage = 1;
            pulseStart = performance.now();
            caption.innerHTML = motif.hintPiece;
          } else if (stage === 1) {
            stage = 2;
            caption.innerHTML = motif.hintArrow;
          } else {
            stage = 3;
            playSequence();
          }
          setStageUI();
          kick();
        });

        document.getElementById("resetBtn").addEventListener("click", function () {
          if (!playing) reset(current);
        });
        document.querySelectorAll(".motif-btn").forEach(function (b) {
          b.addEventListener("click", function () { if (!playing) reset(b.dataset.motif); });
        });

        window.addEventListener("resize", fitCanvas);
        if (window.matchMedia) {
          var mq = window.matchMedia("(prefers-color-scheme: dark)");
          if (mq.addEventListener) mq.addEventListener("change", kick);
        }
        reset("fork");
        fitCanvas();
        // fonts may load after first paint; redraw so glyphs/coordinates settle
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(kick);
      })();
