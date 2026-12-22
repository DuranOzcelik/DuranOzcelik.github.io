// dist/index.html içine sayfanın İngilizce hâlini yazar (npm run build sonunda çalışır).
import { readFileSync, writeFileSync } from 'node:fs'
import { createServer } from 'vite'
const s = await createServer({ server: { middlewareMode: true, hmr: false, ws: false }, appType: 'custom', logLevel: 'error' })
try {
  const { html } = await s.ssrLoadModule('/src/sokak/onyaz.jsx'), yol = 'dist/index.html', bos = '<div id="kok"></div>', d = readFileSync(yol, 'utf8')
  if (!d.includes(bos)) throw new Error('kok bulunamadı')
  const ic = html(); if (!ic.includes('id="iletisim"')) throw new Error('sayfa eksik yazıldı')
  writeFileSync(yol, d.replace(bos, () => `<div id="kok">${ic}</div>`))
} finally { await s.close() }
