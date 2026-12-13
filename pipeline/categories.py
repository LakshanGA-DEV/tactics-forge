"""Category catalogue for the chess tactics trainer.

Every category maps to Lichess puzzle theme tags.
  all  : every tag listed must be present
  any  : at least one of these tags must be present (optional)
  prefer: tags that rank a puzzle higher when picking (e.g. master games)
  n    : target number of puzzles
"""

MASTER = ["superGM", "masterVsMaster", "master"]

T = []  # (section, key, name, all, any, n, blurb)

def add(section, key, name, all_=(), any_=(), n=50, blurb="", prefer=()):
    T.append(dict(section=section, key=key, name=name, all=list(all_), any=list(any_),
                  n=n, blurb=blurb, prefer=list(prefer)))

# ---------------- Tactics: core motifs ----------------
S = "tactics"
add(S, "fork", "Fork", ["fork"], n=100, blurb="One piece attacks two or more targets at once.")
add(S, "pin", "Pin", ["pin"], n=100, blurb="A piece can't move without exposing something more valuable behind it.")
add(S, "skewer", "Skewer", ["skewer"], n=100, blurb="Attack a valuable piece so it moves and exposes the one behind it.")
add(S, "discoveredAttack", "Discovered attack", ["discoveredAttack"], n=100, blurb="Move one piece to unleash an attack from the piece behind it.")
add(S, "doubleCheck", "Double check", ["doubleCheck"], blurb="Check with two pieces at once, so only the king can move.")
add(S, "deflection", "Deflection", ["deflection"], n=100, blurb="Lure a defender away from the square or piece it guards.")
add(S, "attraction", "Attraction (decoy)", ["attraction"], blurb="Force an enemy piece, often the king, onto a fatal square.")
add(S, "capturingDefender", "Removing the defender", ["capturingDefender"], blurb="Capture the piece that holds the position together.")
add(S, "clearance", "Clearance", ["clearance"], blurb="Vacate a square, file or diagonal with tempo for another piece.")
add(S, "interference", "Interference", ["interference"], blurb="Drop a piece between an enemy piece and what it defends.")
add(S, "intermezzo", "Intermezzo (zwischenzug)", ["intermezzo"], blurb="Insert a stronger in-between move instead of the expected recapture.")
add(S, "xRayAttack", "X-ray attack", ["xRayAttack"], blurb="A piece attacks or defends through an enemy piece.")
add(S, "trappedPiece", "Trapped piece", ["trappedPiece"], blurb="Win a piece that has run out of safe squares.")
add(S, "hangingPiece", "Hanging piece", ["hangingPiece"], blurb="Spot and take an undefended piece, or punish one left loose.")
add(S, "sacrifice", "Sacrifice", ["sacrifice"], n=100, blurb="Give material now to win more, or mate, a few moves later.")
add(S, "quietMove", "Quiet move", ["quietMove"], blurb="A non-check, non-capture move that sets up an unstoppable threat.")
add(S, "defensiveMove", "Defensive move", ["defensiveMove"], blurb="Find the only move that keeps your position alive.")
add(S, "exposedKing", "Exposed king", ["exposedKing"], blurb="Hunt a king stripped of its pawn shield.")
add(S, "attackingF2F7", "Attacking f2 / f7", ["attackingF2F7"], blurb="Strike the weakest square next to the uncastled king.")
add(S, "kingsideAttack", "Kingside attack", ["kingsideAttack"], blurb="Break open a king that has castled short.")
add(S, "queensideAttack", "Queenside attack", ["queensideAttack"], blurb="Break open a king that has castled long.")
add(S, "advancedPawn", "Advanced pawn", ["advancedPawn"], blurb="Use a pawn on the 6th or 7th rank to decide the game.")
add(S, "zugzwang", "Zugzwang", ["zugzwang"], blurb="Every move the opponent makes worsens their position.")
add(S, "promotion", "Promotion", ["promotion"], blurb="Push a pawn through to queen, or win by threatening to.")
add(S, "underPromotion", "Underpromotion", ["underPromotion"], blurb="Promote to a knight, bishop or rook because a queen would fail.")
add(S, "enPassant", "En passant", ["enPassant"], blurb="The special pawn capture is the key to the tactic.")
add(S, "castling", "Castling", ["castling"], blurb="Castling itself is the winning move.")
add(S, "windmill", "Windmill & see-saw", ["windmill"], blurb="One piece shuttles back and forth with discovered checks, grabbing material each time. Found by scanning puzzle lines.")
add(S, "equality", "Save the draw", ["equality"], blurb="Losing position: find perpetual check, stalemate or a fortress.")

# ---------------- Tactics: mating patterns ----------------
add(S, "mateIn1", "Mate in 1", ["mateIn1"], blurb="Deliver checkmate in one move.")
add(S, "mateIn2", "Mate in 2", ["mateIn2"], n=100, blurb="Force checkmate in two moves.")
add(S, "mateIn3", "Mate in 3", ["mateIn3"], n=100, blurb="Force checkmate in three moves.")
add(S, "mateIn4", "Mate in 4", ["mateIn4"], blurb="Force checkmate in four moves.")
add(S, "mateIn5", "Mate in 5+", ["mateIn5"], blurb="Long forced mating sequences.")
add(S, "backRankMate", "Back-rank mate", ["backRankMate"], blurb="Mate a king trapped behind its own pawns.")
add(S, "smotheredMate", "Smothered mate", ["smotheredMate"], blurb="A knight mates a king boxed in by its own pieces.")
add(S, "anastasiaMate", "Anastasia's mate", ["anastasiaMate"], blurb="Knight and rook (or queen) trap the king on the edge.")
add(S, "arabianMate", "Arabian mate", ["arabianMate"], blurb="Knight and rook mate the king in the corner.")
add(S, "bodenMate", "Boden's mate", ["bodenMate"], blurb="Two crossing bishops mate the king.")
add(S, "doubleBishopMate", "Double bishop mate", ["doubleBishopMate"], blurb="Two bishops on adjacent diagonals mate the king.")
add(S, "dovetailMate", "Dovetail mate", ["dovetailMate"], blurb="Queen mates a king whose escape squares are blocked by its own pieces.")
add(S, "hookMate", "Hook mate", ["hookMate"], blurb="Rook, knight and pawn hook the king.")
add(S, "epauletteMate", "Epaulette mate", ["epauletteMate"], blurb="The king's own pieces on both sides block its escape.")
add(S, "swallowstailMate", "Swallow's tail mate", ["swallowstailMate"], blurb="Queen mates a king whose retreat is blocked diagonally.")
add(S, "morphysMate", "Morphy's mate", ["morphysMate"], blurb="Bishop mates a cornered king while a rook cuts it off.")
add(S, "operaMate", "Opera mate", ["operaMate"], blurb="Rook mates on the back rank, protected by a bishop.")
add(S, "pillsburysMate", "Pillsbury's mate", ["pillsburysMate"], blurb="Rook and bishop mate a castled king.")
add(S, "vukovicMate", "Vukovic mate", ["vukovicMate"], blurb="Rook and knight mate the king on the edge.")
add(S, "cornerMate", "Corner mate", ["cornerMate"], blurb="Rook and knight mate the king stuck in the corner.")
add(S, "blindSwineMate", "Blind swine mate", ["blindSwineMate"], blurb="Two rooks on the 7th rank mate the king.")
add(S, "killBoxMate", "Kill box mate", ["killBoxMate"], blurb="Rook and queen build a box the king can't escape.")
add(S, "triangleMate", "Triangle mate", ["triangleMate"], blurb="Queen and rook form a triangle around the king.")
add(S, "balestraMate", "Balestra mate", ["balestraMate"], blurb="Bishop delivers mate while the queen covers the escape squares.")

# ---------------- Middlegame combinations (real games) ----------------
S = "middlegame"
P = MASTER
add(S, "mg_superGM", "Super-GM combinations", ["middlegame", "superGM"], n=100, blurb="Combinations from games between top players.", prefer=P)
add(S, "mg_sacrifice", "Master sacrifices", ["middlegame", "sacrifice"], n=100, blurb="Sound sacrifices from titled-player games.", prefer=P)
add(S, "mg_mate", "Mating attacks", ["middlegame", "mate"], n=100, blurb="Middlegame attacks that end in forced mate.", prefer=P)
add(S, "mg_kingside", "Kingside assault", ["middlegame", "kingsideAttack"], n=100, blurb="Break through to the castled king.", prefer=P)
add(S, "mg_discovered", "Discovered blows", ["middlegame"], ["discoveredAttack", "doubleCheck"], n=100, blurb="Discovered attacks and double checks.", prefer=P)
add(S, "mg_deflect", "Deflection & decoy", ["middlegame"], ["deflection", "attraction"], n=100, blurb="Overload, deflect and decoy defenders.", prefer=P)
add(S, "mg_fork", "Forks", ["middlegame", "fork"], n=100, blurb="Double attacks in complex positions.", prefer=P)
add(S, "mg_pinskewer", "Pins & skewers", ["middlegame"], ["pin", "skewer"], n=100, blurb="Line tactics in the middlegame.", prefer=P)
add(S, "mg_clearance", "Clearance & interference", ["middlegame"], ["clearance", "interference", "xRayAttack"], n=100, blurb="Open and block lines at the right moment.", prefer=P)
add(S, "mg_quiet", "Quiet killers", ["middlegame", "quietMove"], n=100, blurb="The silent move that wins.", prefer=P)
add(S, "mg_intermezzo", "In-between moves", ["middlegame", "intermezzo"], n=100, blurb="Zwischenzug in sharp positions.", prefer=P)
add(S, "mg_defence", "Only-move defence", ["middlegame"], ["defensiveMove", "equality"], n=100, blurb="Survive the attack with the only move.", prefer=P)

# ---------------- Endgame tactics ----------------
S = "endgame"
add(S, "eg_pawn", "Pawn endgames", ["pawnEndgame"], n=100, blurb="Kings and pawns: opposition, breakthroughs, races.")
add(S, "eg_rook", "Rook endgames", ["rookEndgame"], n=100, blurb="The most common endgame: activity, cutting off, checks.")
add(S, "eg_bishop", "Bishop endgames", ["bishopEndgame"], n=100, blurb="Good and bad bishops, colour complexes.")
add(S, "eg_knight", "Knight endgames", ["knightEndgame"], n=100, blurb="Knight forks and tricky manoeuvres.")
add(S, "eg_queen", "Queen endgames", ["queenEndgame"], n=100, blurb="Checks, shelters and queen trades.")
add(S, "eg_queenRook", "Queen + rook endgames", ["queenRookEndgame"], n=100, blurb="Heavy pieces against the king.")
add(S, "eg_zugzwang", "Endgame zugzwang", ["endgame", "zugzwang"], n=100, blurb="Win by running the opponent out of good moves.")
add(S, "eg_promotion", "Promotion races", ["endgame", "promotion"], n=100, blurb="Get the pawn home first.")
add(S, "eg_underpromo", "Endgame underpromotion", ["endgame", "underPromotion"], n=50, blurb="Knight or rook promotion that wins or saves the game.")
add(S, "eg_advpawn", "Passed-pawn power", ["endgame", "advancedPawn"], n=100, blurb="Advanced passed pawns decide the game.")
add(S, "eg_draw", "Save the endgame", ["endgame", "equality"], n=100, blurb="Stalemate tricks, fortresses and perpetual check.")
add(S, "eg_mate", "Endgame mates", ["endgame", "mate"], n=100, blurb="Mating nets with few pieces left.")
add(S, "eg_quiet", "Endgame quiet moves", ["endgame", "quietMove"], n=100, blurb="The calm move that decides the ending.")
add(S, "eg_defence", "Endgame defence", ["endgame", "defensiveMove"], n=100, blurb="Hold the position with the only move.")

CATEGORIES = T
