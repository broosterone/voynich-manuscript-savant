import re, html, sys, os

def to_text(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<script.*?</script>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<style.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<br\s*/?>', '\n', t, flags=re.I)
    t = re.sub(r'</(p|div|tr|li|h[1-6]|table|blockquote|dd|dt)>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()

if __name__ == '__main__':
    for p in sys.argv[1:]:
        base = os.path.splitext(os.path.basename(p))[0]
        out = os.path.join('data', base + '.txt')
        open(out, 'w', encoding='utf-8').write(to_text(p) + '\n')
        print(out, os.path.getsize(out))
