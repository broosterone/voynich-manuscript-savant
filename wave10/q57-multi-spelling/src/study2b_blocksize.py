"""Exploratory (not pre-registered): block-size dependence of R and Timm 30-line pages."""
import sys
sys.path.insert(0, 'src')
import corpora, repertoire as rp

PROJ, VOY = corpora.PROJ, corpora.VOY
texts = {
    'ZL-A': [w for p in rp.truncate_pages(rp.voynich_pages(VOY + '/ZL3b-n.txt', 'A'), 9000) for w in p],
    'LATIN-AUG': corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/augustine_confessiones_latin.txt')[:9000],
    'ITALIAN': corpora.plain_text_tokens(PROJ + '/wave3/c4-battery/data/pg45334_raw.txt')[:9000],
    'TIMM': corpora.plain_text_tokens(PROJ + '/wave7/g1-position-dependence/data/timm_selfcitation.txt')[:9000],
    'NAIBBE-C': corpora.plain_text_tokens(PROJ + '/wave1/c1-naibbe/data/naibbe_ciphertext.txt')[:9000],
}
print('%-10s' % 'size', ' '.join('%9s' % k for k in texts))
for size in (30, 50, 100, 150, 300, 600, 1000, 9000):
    row = []
    for k, t in texts.items():
        r, _, _ = rp.R_blocks(rp.paginate(t, size))
        row.append('%9.3f' % r)
    print('%-10d' % size, ' '.join(row))

# Timm with 30-line pages (source protocol)
lines = [l.split() for l in open(PROJ + '/wave7/g1-position-dependence/data/timm_selfcitation.txt') if l.strip()]
words = [w for l in lines for w in l][:9000]
# rebuild 30-line pages from the truncated word stream
pages, i, kept = [], 0, 0
for start in range(0, len(lines), 30):
    chunk = [w for l in lines[start:start + 30] for w in l]
    if kept >= 9000: break
    chunk = chunk[:9000 - kept]
    pages.append(chunk)
    kept += len(chunk)
print('TIMM 30-line pages R =', rp.R_blocks(pages)[0], 'words', kept, 'pages', len(pages))
# Voynich with 150-word blocks for comparability with the panel
for tr in ('ZL', 'IT'):
    for lang in ('A', 'B'):
        t = [w for p in rp.truncate_pages(rp.voynich_pages(VOY + '/%s3b-n.txt' % tr if tr == 'ZL' else VOY + '/IT2a-n.txt', lang), 9000) for w in p]
        print('Voynich', tr, lang, '150-word blocks R =', rp.R_blocks(rp.paginate(t, 150))[0])
