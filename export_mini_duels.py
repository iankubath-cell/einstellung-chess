import hashlib, json, os, sys
import embed_census as E

FRAMES = [
    ('mini_worlds/embed_4x4_k1', 4, 116, 'm4k1'),
    ('mini_worlds/embed_5x5_k1', 5, 232, 'm5k1'),
    ('mini_worlds/embed_4x4_k2_exact', 4, 6008, 'm4k2'),
]
FILES = 'abcdefgh'


def piece_lines(items, n):
    """One human line per colour, e.g. 'white: Kb1 Qa3 | black: kd2'."""
    w = [t + sqname(rc) for rc, (col, t) in items if col == 'w']
    b = [t.lower() + sqname(rc) for rc, (col, t) in items if col == 'b']
    return '; '.join(x for x in ('white: ' + ' '.join(w) if w else '',
                                 'black: ' + ' '.join(b) if b else '') if x)


def parse(line, n):
    items = []
    for tok in line.split():
        ch = tok[0]
        sq = tok[1:]
        if len(sq) < 2 or sq[0] not in FILES or not sq[1:].isdigit():
            sys.exit('STOP: bad token %r in %r' % (tok, line))
        c = ord(sq[0]) - ord('a')
        r = int(sq[1:]) - 1
        if not (0 <= r < n and 0 <= c < n):
            sys.exit('STOP: square out of %dx%d board: %r in %r' % (n, n, tok, line))
        col = 'w' if ch.isupper() else 'b'
        items.append(((r, c), (col, ch.upper())))
    return tuple(items)


def sqname(rc):
    return FILES[rc[1]] + str(rc[0] + 1)


def fen(items, n):
    g = [['' for _ in range(n)] for _ in range(n)]
    for (r, c), (col, t) in items:
        g[r][c] = t if col == 'w' else t.lower()
    ranks = []
    for r in range(n - 1, -1, -1):
        row = ''
        empty = 0
        for c in range(n):
            if g[r][c]:
                if empty:
                    row += str(empty)
                    empty = 0
                row += g[r][c]
            else:
                empty += 1
        if empty:
            row += str(empty)
        ranks.append(row)
    return '/'.join(ranks) + ' w - - 0 1'


def keys_for(items, n, M):
    board = {rc: lab for rc, lab in items}
    quiet, check = [], []
    for mv, nb in M.legal(board, 'w'):
        cap = board.get(mv[1]) is not None
        chk = M.attacks_king(nb, 'w')
        if M.mates(nb, 'b', 1):
            L = 1
        elif M.mates(nb, 'b', 2):
            L = 2
        elif chk:
            L = 3 if M.mates(nb, 'b', 3) else None
        else:
            L = None
        t = board[mv[0]][1]
        san = t + ('x' if cap else '') + sqname(mv[1])
        if L == 1:
            san += '#'
        elif chk:
            san += '+'
        uci = sqname(mv[0]) + sqname(mv[1])
        if (not cap) and (not chk) and L == 2:
            quiet.append({'uci': uci, 'san': san, 'mate_in': 2})
        if chk and L == 3:
            check.append({'uci': uci, 'san': san, 'mate_in': 3})
    return quiet, check


def sha256_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    out_dir = 'mini_worlds/mini_duels_export'
    if os.path.exists(out_dir):
        sys.exit('STOP: output folder exists: ' + out_dir)
    records = []
    meta = []
    for folder, n, expected, tag in FRAMES:
        path = os.path.join(folder, 'small_duels.txt')
        raw = open(path, 'rb').read()
        h = hashlib.sha256(raw).hexdigest()
        lines = [l.strip() for l in raw.decode('utf-8').splitlines() if l.strip()]
        if len(lines) != expected:
            sys.exit('STOP %s: %d duels, expected %d' % (path, len(lines), expected))
        M = E.Mini(n)
        bad, nokeys = 0, 0
        for i, line in enumerate(lines, 1):
            items = parse(line, n)
            cat = E.CODEMAP[M.classify({rc: lab for rc, lab in items})]
            if cat != 'DUEL':
                bad += 1
                if bad <= 3:
                    print('NOT DUEL:', folder, i, line, cat)
                continue
            q, c = keys_for(items, n, M)
            if not q or not c:
                nokeys += 1
                if nokeys <= 3:
                    print('MISSING KEYS:', folder, i, line, len(q), len(c))
            all_roots = [{'uci': sqname(mv[0]) + sqname(mv[1]), 'piece': board_piece(items, mv[0])}
                         for mv, _ in M.legal({rc: lab for rc, lab in items}, 'w')]
            records.append({
                'id': '%s-%04d' % (tag, i),
                'board': n,
                'pieces': line,
                'piece_lines': piece_lines(items, n),
                'fen': fen(items, n),
                'quiet_keys': q,
                'check_keys': c,
                'legal_first_moves': len(all_roots),
                'source': folder,
            })
        if bad:
            sys.exit('STOP: %d of %d positions in %s did not classify as DUEL' % (bad, len(lines), folder))
        if nokeys:
            sys.exit('STOP: %d positions in %s are DUEL but lack a quiet or checking key' % (nokeys, folder))
        meta.append({'folder': folder, 'board': n, 'duels': len(lines), 'small_duels_sha256': h})
        print('OK %s: %d duels, all classified DUEL, all keys found' % (folder, len(lines)))
    os.makedirs(out_dir)
    bundle = {
        'generated_by': 'export_mini_duels.py',
        'predicate': 'strict duel: quiet first move mate in exactly 2; checking first move mate in exactly 3',
        'sources': meta,
        'count': len(records),
        'records': records,
    }
    p = os.path.join(out_dir, 'mini_duels_bundle.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(bundle, f, indent=1, ensure_ascii=False)
    sums = []
    for name in sorted(os.listdir(out_dir)):
        if name.startswith('SHA256SUMS'):
            continue
        sums.append('%s  %s' % (sha256_file(os.path.join(out_dir, name)), name))
    sums.append('%s  %s' % (sha256_file(os.path.abspath(__file__)) if os.path.exists(os.path.abspath(__file__)) else '', 'export_mini_duels.py'))
    with open(os.path.join(out_dir, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(sums) + '\n')
    print('total records', len(records), 'written', p)


def board_piece(items, rc):
    for (r, c), (col, t) in items:
        if (r, c) == rc:
            return (t if col == 'w' else t.lower())
    return ''


if __name__ == '__main__':
    main()