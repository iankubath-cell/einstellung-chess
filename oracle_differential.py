#!/usr/bin/env python3
"""
oracle_differential.py -- differential test of oracle.Solver.len_after.

WHAT THIS IS
    A comparison between oracle.Solver.len_after and a mate-in-n recursion
    written from scratch in this file (no shared helpers, no python-chess
    mate search).  It does not judge positions, re-run the censuses, or test
    the loud/quiet predicate.

WHAT THIS IS NOT
    The recursion here was written in the same audit as the oracle it
    checks.  A match shows two implementations agree; it is not an
    independent certification of the oracle, and it does not replace the
    corpus solver check (commit 3c64d61, 1,945 root moves).

SCOPE
    * first moves only, mate length capped at --cap (default 3)
    * positions of 4-7 pieces, pawns included
    * no castling rights, so the D16/D19 exceptions are not covered
    * the engine/Stockfish path is never invoked

USAGE, from the repository root:

    python oracle_differential.py

OPTIONS:
    --positions N     stop after N accepted positions       (default 1200)
    --moves N         stop after N first moves              (default 1500)
    --seed N          RNG seed, recorded in results.json    (default 1)
    --cap N           mate-length cap (1-4)                 (default 3)
    --oracle PATH     path to oracle.py                     (default ./oracle.py)
    --out DIR         output folder                         (default
                       mini_worlds/oracle_differential)
    --force           overwrite an existing results.json
    --quiet           summary only

Exit status: 0 no differences, 1 differences found, 2 could not start.
"""

import argparse
import datetime
import hashlib
import json
import os
import platform
import random
import sys
import time

import chess

UNEXPECTED = object()

# --------------------------------------------------------------------------
# Anchor keys: the eight keys of the paper's three worked examples.
#
# These are used ONLY to identify the call form that drives
# Solver.len_after.  They are not a test of the oracle: they are the
# published results of the same solver, and a match here proves nothing
# about the random positions.
# --------------------------------------------------------------------------

_w1 = "5Q2/5p2/p4R2/3P2pp/1PP4k/P6P/4R2K/8 w - - 0 1"
_w2 = "7k/p4Qp1/1p5p/2p1p3/8/2P1b3/PP4PP/3R3K w - - 0 1"
_w3 = "r2q1rk1/5pb1/p4p2/1p5p/2p2B1P/3P4/PPP1Q3/2K3RR w - - 0 1"

ANCHORS = [
    ("example1 Qd8",   _w1, "f8d8", 2),    # queen f8 -> d8
    ("example1 Qe7",   _w1, "f8e7", 2),    # queen f8 -> e7
    ("example1 Re4+",  _w1, "e2e4", 3),    # rook e2 -> e4
    ("example1 Rf4+",  _w1, "f6f4", 3),    # rook f6 -> f4
    ("example2 Rd7",   _w2, "d1d7", 2),    # rook d1 -> d7
    ("example2 Rd8+",  _w2, "d1d8", 3),    # rook d1 -> d8
    ("example3 Qg2",   _w3, "e2g2", 2),    # queen e2 -> g2
    ("example3 Rxg7+", _w3, "g1g7", 3),    # rook g1 -> g7 (capture)
]


# --------------------------------------------------------------------------
# Normalising whatever len_after returns.
# None and 0 both mean "no forced mate within the cap" in practice, so both
# map to None.  Anything else unrecognised is flagged, never silently matched.
# --------------------------------------------------------------------------

def _norm(value, cap):
    if value is None:
        return None
    if isinstance(value, bool):
        return UNEXPECTED
    if isinstance(value, int):
        return value if 1 <= value <= cap else None
    if isinstance(value, (tuple, list)) and value:
        head = value[0]
        if isinstance(head, int) and not isinstance(head, bool):
            return head if 1 <= head <= cap else None
    return UNEXPECTED


# --------------------------------------------------------------------------
# The independent recursion.
# --------------------------------------------------------------------------

def black_loses_in(buf, n, memo):
    """buf: black to move.  True iff White forces mate within n further
    White moves against every legal Black defence.  Stalemate is not a loss."""
    key = (buf.fen(), n)
    hit = memo.get(key)
    if hit is not None:
        return hit

    if buf.is_checkmate():
        result = True
    elif buf.is_stalemate():
        result = False
    elif n == 0:
        result = False
    else:
        result = True
        for black_move in buf.legal_moves:
            buf.push(black_move)
            found = False
            for white_move in buf.legal_moves:
                buf.push(white_move)
                if black_loses_in(buf, n - 1, memo):
                    found = True
                buf.pop()
                if found:
                    break
            buf.pop()
            if not found:
                result = False
                break

    memo[key] = result
    return result


def my_len_after(board, move, cap, memo):
    """Minimal number of White moves to mate after `move`, or None if no mate
    within `cap`.  1 means the move mates immediately."""
    buf = board.copy(stack=False)
    buf.push(move)
    for n in range(cap):
        if black_loses_in(buf, n, memo):
            return n + 1
    return None


# --------------------------------------------------------------------------
# Driving oracle.Solver.len_after: the signature is discovered, not assumed.
#
# Measured on this oracle.py (sha256 c89dbbaf...ec36):
#     Solver(board).len_after(mv, maxn)
# The other forms are kept so the discovery is auditable, and because a
# future revision of the file could change the signature.
# --------------------------------------------------------------------------

CALL_FORMS = [
    ("Solver(board).len_after(move, cap)",
     lambda cls, b, m, cap: cls(b.copy(stack=False)).len_after(m, cap)),
    ("Solver(board).len_after(move, maxn=cap)",
     lambda cls, b, m, cap: cls(b.copy(stack=False)).len_after(m, maxn=cap)),
    ("Solver(board).len_after(mv=move, maxn=cap)",
     lambda cls, b, m, cap: cls(b.copy(stack=False)).len_after(mv=m, maxn=cap)),
    ("Solver().len_after(board, move, cap)",
     lambda cls, b, m, cap: cls().len_after(b.copy(stack=False), m, cap)),
    ("Solver(board).len_after(move)",
     lambda cls, b, m, cap: cls(b.copy(stack=False)).len_after(m)),
    ("Solver().len_after(board, move)",
     lambda cls, b, m, cap: cls().len_after(b.copy(stack=False), m)),
]


def probe_api(solver_cls):
    """Return (label, callable, table).  `table` lists what every call form
    returned, so the choice can be audited."""
    table = []
    chosen = None
    for label, fn in CALL_FORMS:
        row = {"form": label, "results": [], "ok": True}
        for name, fen, uci, expect in ANCHORS:
            board = chess.Board(fen)
            move = chess.Move.from_uci(uci)
            try:
                got = _norm(fn(solver_cls, board, move, 3), 3)
            except Exception as exc:                      # noqa: BLE001
                row["results"].append(
                    {"anchor": name, "expected": expect,
                     "got": "raised %s: %s" % (type(exc).__name__, exc)})
                row["ok"] = False
                continue
            row["results"].append(
                {"anchor": name, "expected": expect, "got": got})
            if got != expect:
                row["ok"] = False
        table.append(row)
        if row["ok"] and chosen is None:
            chosen = (label, fn)
    if chosen is None:
        return None, None, table
    return chosen[0], chosen[1], table


# --------------------------------------------------------------------------
# Random positions.
# --------------------------------------------------------------------------

PIECE_TYPES = [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT,
               chess.PAWN, chess.PAWN]          # pawns weighted slightly


def random_position(rng, n_pieces, tries=400):
    """A legal position, White to move, neither king in check, with at least
    one legal move.  Returns None if nothing acceptable was found."""
    for _ in range(tries):
        board = chess.Board(None)
        squares = rng.sample(range(64), n_pieces)
        board.set_piece_at(squares[0], chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(squares[1], chess.Piece(chess.KING, chess.BLACK))
        for sq in squares[2:]:
            piece_type = rng.choice(PIECE_TYPES)
            if piece_type == chess.PAWN and chess.square_rank(sq) in (0, 7):
                piece_type = chess.KNIGHT       # no pawns on the back rank
            board.set_piece_at(
                sq, chess.Piece(piece_type, rng.choice([chess.WHITE, chess.BLACK])))
        board.turn = chess.WHITE
        if not board.is_valid():
            continue
        if board.is_check():                    # side to move must not be in check
            continue
        if board.is_stalemate() or board.is_checkmate():
            continue
        return board
    return None


# --------------------------------------------------------------------------

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--positions", type=int, default=1200)
    p.add_argument("--moves", type=int, default=1500)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--cap", type=int, default=3, choices=[1, 2, 3, 4])
    p.add_argument("--oracle", default="oracle.py")
    p.add_argument("--out", default=os.path.join("mini_worlds", "oracle_differential"))
    p.add_argument("--force", action="store_true")
    p.add_argument("--quiet", action="store_true")
    args = p.parse_args()

    oracle_path = os.path.abspath(args.oracle)
    if not os.path.isfile(oracle_path):
        print("oracle.py not found at %s" % oracle_path)
        return 2

    sys.path.insert(0, os.path.dirname(oracle_path))
    try:
        import oracle
    except Exception as exc:                          # noqa: BLE001
        print("could not import oracle: %s: %s" % (type(exc).__name__, exc))
        return 2

    if not hasattr(oracle, "Solver"):
        print("oracle.py has no attribute Solver; found: %s"
              % ", ".join(n for n in dir(oracle) if not n.startswith("_")))
        return 2

    results_path = os.path.join(args.out, "results.json")
    if os.path.exists(results_path) and not args.force:
        print("%s already exists; pass --force to overwrite "
              "(evidence folders are not overwritten by default)" % results_path)
        return 2

    print("python        %s" % platform.python_version())
    print("python-chess  %s" % chess.__version__)
    print("oracle.py     %s" % oracle_path)
    print("oracle sha256 %s" % sha256_file(oracle_path))
    print("script sha256 %s" % sha256_file(os.path.abspath(__file__)))
    print("seed          %d" % args.seed)
    print()

    label, solver_len_after, table = probe_api(oracle.Solver)
    if solver_len_after is None:
        print("No call form reproduced the anchor keys.  Table "
              "(first anchor of each form):")
        for row in table:
            first = row["results"][0] if row["results"] else {}
            print("  %-46s %s: expected %s got %s"
                  % (row["form"], first.get("anchor"), first.get("expected"),
                     first.get("got")))
        return 2

    print("Solver API    %s" % label)
    print("anchors       %d/%d keys reproduced" % (len(ANCHORS), len(ANCHORS)))
    print()

    rng = random.Random(args.seed)
    started = time.time()

    accepted = 0
    rejected = 0
    moves_tested = 0
    mate_moves = 0
    mismatches = []
    errors = []
    fens_used = []

    while accepted < args.positions and moves_tested < args.moves:
        n_pieces = rng.randint(4, 7)
        board = random_position(rng, n_pieces)
        if board is None:
            rejected += 1
            if rejected > 20000:
                break
            continue
        accepted += 1
        fens_used.append(board.fen())
        memo = {}
        for move in list(board.legal_moves):
            if moves_tested >= args.moves:
                break
            mine = my_len_after(board, move, args.cap, memo)
            try:
                theirs = _norm(
                    solver_len_after(oracle.Solver, board, move, args.cap), args.cap)
            except Exception as exc:                  # noqa: BLE001
                errors.append({"fen": board.fen(), "move": move.uci(),
                               "error": "%s: %s" % (type(exc).__name__, exc)})
                moves_tested += 1
                continue
            moves_tested += 1
            if mine is not None:
                mate_moves += 1
            if theirs is UNEXPECTED:
                errors.append({"fen": board.fen(), "move": move.uci(),
                               "error": "unexpected return type from len_after"})
                continue
            if mine != theirs:
                mismatches.append({"fen": board.fen(), "move": move.uci(),
                                   "independent": mine, "oracle": theirs})

    elapsed = time.time() - started

    result = {
        "tool": "oracle_differential.py",
        "utc": datetime.datetime.now(datetime.timezone.utc)
                     .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "python_chess": chess.__version__,
        "oracle_path": oracle_path,
        "oracle_sha256": sha256_file(oracle_path),
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "seed": args.seed,
        "cap": args.cap,
        "positions_requested": args.positions,
        "positions_accepted": accepted,
        "positions_rejected": rejected,
        "moves_requested": args.moves,
        "moves_tested": moves_tested,
        "moves_mating_within_cap": mate_moves,
        "mismatches": len(mismatches),
        "errors": len(errors),
        "elapsed_s": round(elapsed, 1),
        "solver_api_form": label,
        "anchor_table": table,
        "scope_note": ("first moves only; cap %d; no castling rights; "
                       "engine path not exercised" % args.cap),
        "mismatch_detail": mismatches[:50],
        "error_detail": errors[:50],
        "fens": fens_used,
    }

    os.makedirs(args.out, exist_ok=True)
    with open(results_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")

    print("positions accepted     %d  (rejected %d)" % (accepted, rejected))
    print("first moves tested     %d  (mating within cap: %d)" % (moves_tested, mate_moves))
    print("mismatches             %d" % len(mismatches))
    print("errors                 %d" % len(errors))
    print("elapsed                %.1fs" % elapsed)
    print()

    if mismatches and not args.quiet:
        print("MISMATCHES (first 20):")
        for row in mismatches[:20]:
            print("  %s  %s  independent=%s oracle=%s"
                  % (row["fen"], row["move"], row["independent"], row["oracle"]))
        print()
    if errors and not args.quiet:
        print("ERRORS (first 20):")
        for row in errors[:20]:
            print("  %s  %s  %s" % (row["fen"], row["move"], row["error"]))
        print()

    print("ALL MATCH" if not mismatches and not errors else "DIFFERENCES FOUND")
    print("wrote %s" % results_path)
    print("results sha256 %s" % sha256_file(results_path))
    return 0 if (not mismatches and not errors) else 1


if __name__ == "__main__":
    sys.exit(main())
