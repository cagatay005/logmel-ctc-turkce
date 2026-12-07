#!/usr/bin/env bash
# Raporu iki geçişte üretir: (1) docx -> PDF, başlıkların sayfa numaralarını PDF'ten oku; (2) içindekilerle yeniden üret.
# Gerekenler: node + docx (npm), LibreOffice (soffice), pdftotext (Poppler).
set -euo pipefail
cd "$(dirname "$0")"
node rapor_olustur.js
for pass in 1 2; do
  soffice --headless --convert-to pdf rapor.docx >/dev/null 2>&1
  python3 - <<'EOF'
import json, re, subprocess
toc = re.findall(r"\[\d, '([^']+)'\]", open('rapor_olustur.js', encoding='utf-8').read())
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', 'rapor.pdf'], capture_output=True, text=True).stdout).group(1))
found = {}
for p in range(3, n + 1):   # 1: kapak, 2: içindekiler
    text = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', 'rapor.pdf', '-'], capture_output=True, text=True).stdout
    lines = [' '.join(l.split()) for l in text.splitlines()]
    for t in toc:
        if t not in found and any(l.startswith(' '.join(t.split())) for l in lines):
            found[t] = p
json.dump(found, open('sayfalar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{n} sayfa; içerik sayfası (kapak ve içindekiler hariç): {n - 2}; bulunan başlık {len(found)}/{len(toc)}')
EOF
  node rapor_olustur.js sayfalar.json >/dev/null
done
soffice --headless --convert-to pdf rapor.docx >/dev/null 2>&1
echo "rapor.docx ve rapor.pdf hazır"
