#!/usr/bin/env python3
"""Q14 Part A: contact model for the numbering event.

A quire is a vertical stack of layers. Each bifolium (i, j), i < j, is in one of:
  fold_i  : folded, leaf i above leaf j
  fold_j  : folded, leaf j above leaf i
  open_in : open flat, inner side up   (up: i.v | j.r ; down: i.r | j.v)
  open_out: open flat, outer side up   (up: i.r | j.v ; down: i.v | j.r)
A page pair is in contact when one page is the bottom surface of a layer and the
other is the top surface of the next layer, at the same lateral position.

Families:
  BOOK        : nested order, closed front-up, closed back-up, open at every opening
  CLOSED_PILE : every permutation of bifolia x fold_i/fold_j per bifolium
  OPEN_PILE   : every permutation x open_in/open_out per bifolium
  MIXED       : one open sheet at every depth, the rest folded (4-bifolium quires),
                folded stack placed on lateral position 0 and on position 1
"""
import json
from itertools import permutations, product
from collections import Counter

HALF = 0  # lateral position of folded leaves in homogeneous piles


def bif_layer(i, j, state):
    """Layers top->bottom for one bifolium in a state."""
    if state == 'fold_i':   # leaf i on top
        return [({HALF: f'{i}r'}, {HALF: f'{i}v'}),
                ({HALF: f'{j}r'}, {HALF: f'{j}v'})]
    if state == 'fold_j':   # leaf j on top
        return [({HALF: f'{j}v'}, {HALF: f'{j}r'}),
                ({HALF: f'{i}r'}, {HALF: f'{i}v'})]
    if state == 'open_in':
        return [({0: f'{i}v', 1: f'{j}r'}, {0: f'{i}r', 1: f'{j}v'})]
    if state == 'open_out':
        return [({0: f'{i}r', 1: f'{j}v'}, {0: f'{i}v', 1: f'{j}r'})]
    raise ValueError(state)


def contacts_of_stack(layers):
    out = []
    for k in range(len(layers) - 1):
        bot = layers[k][1]
        top = layers[k + 1][0]
        for p in sorted(set(bot) & set(top)):
            out.append((bot[p], top[p]))
    return out


def has_pair(contacts, a, b):
    s = set()
    for x, y in contacts:
        s.add((x, y)); s.add((y, x))
    return (a, b) in s


def book_arrangements(n):
    """n leaves. Yield (label, contacts) for book-like arrangements."""
    def full_stack(order, side_up):
        layers = []
        for k in order:
            if side_up == 'r':
                layers.append(({HALF: f'{k}r'}, {HALF: f'{k}v'}))
            else:
                layers.append(({HALF: f'{k}v'}, {HALF: f'{k}r'}))
        return layers
    yield 'closed_front', contacts_of_stack(full_stack(range(1, n + 1), 'r'))
    yield 'closed_back', contacts_of_stack(full_stack(range(n, 0, -1), 'v'))
    for k in range(0, n + 1):   # open at opening k (k leaves flipped left)
        left = []
        for leaf in range(k, 0, -1):
            left.append(({0: f'{leaf}v'}, {0: f'{leaf}r'}))
        right = []
        for leaf in range(k + 1, n + 1):
            right.append(({1: f'{leaf}r'}, {1: f'{leaf}v'}))
        yield f'open_{k}', contacts_of_stack(left) + contacts_of_stack(right)


def main():
    root = __file__.rsplit('/src/', 1)[0]
    q3 = [(17, 24), (18, 23), (19, 22), (20, 21)]
    q1 = [(1, 8), (2, 7), (3, 6), (4, 5)]
    q4 = [(25, 32), (26, 31), (27, 30), (28, 29)]
    folds = ['fold_i', 'fold_j']
    opens = ['open_in', 'open_out']
    res = {}

    # ---------- BOOK family ----------
    book = dict(book_arrangements(8))
    all_book = set()
    for cs in book.values():
        for a, b in cs:
            all_book.add((a, b)); all_book.add((b, a))
    res['book_q3'] = {k: [list(p) for p in v] for k, v in book.items()}
    res['book_q3_predicts'] = {
        '24v-23v': ('24v', '23v') in all_book,
        '8v-7v': ('8v', '7v') in all_book,
        '23v-24r': ('23v', '24r') in all_book,
        '17v-18r': ('17v', '18r') in all_book,
    }

    # ---------- CLOSED_PILE ----------
    total = 0; h2423 = 0; co = Counter()
    for perm_ in permutations(q3):
        for st in product(folds, repeat=len(q3)):
            total += 1
            cs = contacts_of_stack([l for (i, j), s in zip(perm_, st)
                                    for l in bif_layer(i, j, s)])
            if has_pair(cs, '24v', '23v'):
                h2423 += 1
                owner = {}
                for (i, j), stt in zip(perm_, st):
                    for pg in (f'{i}r', f'{i}v', f'{j}r', f'{j}v'):
                        owner[pg] = (i, j)
                for a, b in cs:
                    kind = 'inter' if owner[a] != owner[b] else 'intra'
                    co[(kind, frozenset((a, b)))] += 1
    res['closed_pile_q3'] = {'total': total, 'n_24v_23v': h2423,
                             'frac_24v_23v': h2423 / total}

    total1 = 0; h87 = 0
    for perm_ in permutations(q1):
        for st in product(folds, repeat=len(q1)):
            total1 += 1
            cs = contacts_of_stack([l for (i, j), s in zip(perm_, st)
                                    for l in bif_layer(i, j, s)])
            if has_pair(cs, '8v', '7v'):
                h87 += 1
    res['closed_pile_q1'] = {'total': total1, 'n_8v_7v': h87, 'frac_8v_7v': h87 / total1}

    # ---------- OPEN_PILE ----------
    total = 0; h2423o = 0; co_open = Counter()
    for perm_ in permutations(q3):
        for st in product(opens, repeat=len(q3)):
            total += 1
            cs = contacts_of_stack([l for (i, j), s in zip(perm_, st)
                                    for l in bif_layer(i, j, s)])
            if has_pair(cs, '24v', '23v'):
                h2423o += 1
                owner = {}
                for (i, j), stt in zip(perm_, st):
                    for pg in (f'{i}r', f'{i}v', f'{j}r', f'{j}v'):
                        owner[pg] = (i, j)
                for a, b in cs:
                    kind = 'inter' if owner[a] != owner[b] else 'intra'
                    co_open[(kind, frozenset((a, b)))] += 1
    res['open_pile_q3'] = {'total': total, 'n_24v_23v': h2423o,
                           'frac_24v_23v': h2423o / total}

    # ---------- MIXED ----------
    total = 0; hm = 0
    by_pos = {0: [0, 0], 1: [0, 0]}
    for perm_ in permutations(q3):
        for open_idx in range(len(q3)):
            others = [b for k, b in enumerate(perm_) if k != open_idx]
            for st_f in product(folds, repeat=len(others)):
                for st_o in opens:
                    for pos in (0, 1):
                        layers = []
                        fi = 0
                        for depth in range(len(q3)):
                            if depth == open_idx:
                                layers.extend(bif_layer(*perm_[open_idx], st_o))
                            else:
                                i, j = others[fi]
                                ls = bif_layer(i, j, st_f[fi]); fi += 1
                                layers.extend([({pos: l[0][HALF]}, {pos: l[1][HALF]})
                                               for l in ls])
                        total += 1
                        by_pos[pos][1] += 1
                        if has_pair(contacts_of_stack(layers), '24v', '23v'):
                            hm += 1
                            by_pos[pos][0] += 1
    res['mixed_q3'] = {'total': total, 'n_24v_23v': hm,
                       'frac_24v_23v': hm / total,
                       'by_pos': {str(k): {'hits': v[0], 'total': v[1],
                                           'frac': v[0] / v[1]}
                                  for k, v in by_pos.items()}}

    # ---------- cross-quire marginals ----------
    def marginal(quire, page, surface):
        tot = 0; hit = 0
        for perm_ in permutations(quire):
            for st in product(folds, repeat=len(quire)):
                layers = [l for (i, j), s in zip(perm_, st)
                          for l in bif_layer(i, j, s)]
                tot += 1
                surf = layers[-1][1] if surface == 'bottom' else layers[0][0]
                if page in surf.values():
                    hit += 1
        return {'frac': hit / tot, 'hits': hit, 'total': tot}
    res['closed_pile_q3_23v_bottom'] = marginal(q3, '23v', 'bottom')
    res['closed_pile_q4_32v_top'] = marginal(q4, '32v', 'top')
    res['cross_quire_32v_23v_product'] = (res['closed_pile_q3_23v_bottom']['frac'] *
                                          res['closed_pile_q4_32v_top']['frac'])

    # partner distribution of 24v / 8v / 23v, and writability
    def partner_dist(quire, page):
        dist = Counter(); tot = 0; writable = 0; contact_and_writable = 0
        for perm_ in permutations(quire):
            for st in product(folds, repeat=len(quire)):
                layers = [l for (i, j), s2 in zip(perm_, st)
                          for l in bif_layer(i, j, s2)]
                tot += 1
                # writable: page is the topmost surface at its position
                pos_of = None
                for pos in (0, 1):
                    if page in layers[0][0].values() and layers[0][0].get(pos) == page:
                        pos_of = pos
                is_w = pos_of is not None
                writable += is_w
                in_contact = False
                for k in range(len(layers) - 1):
                    bot, top = layers[k][1], layers[k + 1][0]
                    for pos in set(bot) & set(top):
                        if bot[pos] == page:
                            dist[top[pos]] += 1; in_contact = True
                        if top[pos] == page:
                            dist[bot[pos]] += 1; in_contact = True
                if is_w and in_contact:
                    contact_and_writable += 1
        return {'total': tot, 'n_writable': writable,
                'n_contact_and_writable': contact_and_writable,
                'partners': [{'page': p2, 'count': c, 'frac': c / tot}
                             for p2, c in dist.most_common()]}
    res['closed_pile_partners_24v'] = partner_dist(q3, '24v')
    res['closed_pile_partners_8v'] = partner_dist(q1, '8v')
    res['closed_pile_partners_23v'] = partner_dist(q3, '23v')

    res['cooccurring_closed'] = [{'kind': k[0], 'pair': sorted(k[1]), 'count': v}
                                 for k, v in co.most_common(40)]
    res['cooccurring_open'] = [{'kind': k[0], 'pair': sorted(k[1]), 'count': v}
                               for k, v in co_open.most_common(40)]

    with open(root + '/data/stacking_results.json', 'w') as f:
        json.dump(res, f, indent=2, default=str)
    summary = {k: v for k, v in res.items()
               if k not in ('book_q3', 'cooccurring_closed', 'cooccurring_open')}
    print(json.dumps(summary, indent=2, default=str))
    print('\nbook_q3 contacts:')
    for k, v in res['book_q3'].items():
        print(' ', k, v)
    print('\nco-occurring with 24v-23v (closed pile):', res['cooccurring_closed'][:8])
    print('co-occurring with 24v-23v (open pile):', res['cooccurring_open'][:8])


if __name__ == '__main__':
    main()
