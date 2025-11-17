def idx_of(headers, names):
    """Find index of first header matching any name candidate.

    headers: list of header strings (original case preserved)
    names: list of candidate substrings (e.g. ['season', 'year'])

    The function first looks for exact (case-insensitive) matches, then
    for substring matches. Returns the index or None if not found.
    """
    low = [h.lower() for h in headers]
    # exact-match pass
    for n in names:
        nl = n.lower()
        if nl in low:
            return low.index(nl)
    # substring-match pass
    for n in names:
        nl = n.lower()
        for i, h in enumerate(low):
            if nl in h:
                return i
    return None

def tofloat(s):
    """Safe float conversion.

    Returns a float if possible, otherwise None. Keeps the conversion terse
    so the rest of the script can treat None as "not a number".
    """
    try:
        return float(s)
    except Exception:
        return None

def main():
    # Open the CSV file. Keep error handling minimal but informative.
    try:
        f = open('basketball.csv', 'r', encoding='utf-8')
    except Exception as e:
        print('Open error:', e)
        return

    # Read non-empty lines and strip whitespace/newline characters.
    lines = [l.strip() for l in f if l.strip()]
    f.close()
    if not lines:
        print('Empty file')
        return

    # Parse header row and determine column indices we care about.
    # The script assumes a simple comma-separated file (no quoted commas).
    headers = [h.strip() for h in lines[0].split(',')]
    si = idx_of(headers, ['season', 'year'])
    pi = idx_of(headers, ['player', 'name'])
    oi = idx_of(headers, ['overall', 'rating', 'ovr', 'score'])
    if si is None or pi is None:
        # Can't proceed without season and player columns.
        print('Need Season and Player columns. Found:', headers)
        return

    # Prepare fallback stat columns (if no Overall column exists).
    stat_names = ['pts', 'reb', 'ast', 'stl', 'blk']
    stat_idx = [idx_of(headers, [n]) for n in stat_names]

    # best: map season -> (score, player). We'll update this while scanning rows.
    best = {}

    # Process each data row.
    for line in lines[1:]:
        # split on commas and trim each field
        parts = [p.strip() for p in line.split(',')]
        # pad short rows so indexing below is safe
        if len(parts) < len(headers):
            parts += [''] * (len(headers) - len(parts))

        season = parts[si]
        player = parts[pi]
        if not season or not player:
            # skip rows missing season or player
            continue

        # Determine player's score: either from an Overall column, or computed
        # as a simple sum of available basic stats.
        if oi is not None:
            score = tofloat(parts[oi])
            # treat missing/non-numeric as very low so it won't win
            score = score if score is not None else float('-inf')
        else:
            score = 0.0
            for si2 in stat_idx:
                if si2 is not None and si2 < len(parts):
                    v = tofloat(parts[si2])
                    if v:
                        score += v

        # Keep the player with the highest score for each season.
        if season not in best or score > best[season][0]:
            best[season] = (score, player)

    # Write results: one row per season with the best player's name.
    out = open('best_players_by_season.csv', 'w', encoding='utf-8')
    out.write('Season,Player\n')
    for s in sorted(best):
        out.write(s + ',' + best[s][1] + '\n')
    out.close()

    # Also print a simple mapping to the console for quick inspection.
    print({s: best[s][1] for s in sorted(best)})


if __name__ == '__main__':
    main()
