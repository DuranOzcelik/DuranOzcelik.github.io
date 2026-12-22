# Sokak sayfasını kullanır gibi dener: açılış ışıkları, ayrıntı penceresi, denemeler, liste, klavye, dil. python sokak_dene.py <masa|tel> [kök]
import sys
from playwright.sync_api import sync_playwright
kip = sys.argv[1]; kok = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:5199/'; tel = kip == 'tel'; w, h = (390, 844) if tel else (1440, 900); OUT = __file__.replace('\\', '/').rpartition('/')[0] + '/cikti/'
PRJ = ['hookguard', 'land-change', 'kerf', 'pano', 'docfiller', 'mini-redis', 'load-balancer', 'git-from-scratch', 'dns-resolver', 'infrared', 'fiat-shamir']
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=2 if tel else 1, has_touch=tel, is_mobile=tel); s = c.new_page(); H = []; I = []
    s.on('console', lambda m: H.append(f'{m.type}: {m.text[:400]}') if m.type in ('error', 'warning') else None); s.on('pageerror', lambda e: H.append('HATA ' + str(e)[:400])); s.on('requestfailed', lambda r: None if 'ERR_ABORTED' in str(r.failure) else H.append('istek düştü ' + r.url[-80:] + ' ' + str(r.failure)) if 'ERR_ABORTED' not in str(r.failure) else None); s.on('response', lambda r: H.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    cek = lambda ad: s.screenshot(path=f'{OUT}sk-{kip}-{ad}.png')
    def dogru(ad, x): I.append(('tamam ' if x else 'OLMADI ') + ad)
    s.goto(kok); s.wait_for_timeout(900); cek('acilis1'); s.wait_for_timeout(1500); cek('acilis2'); s.wait_for_timeout(3600); cek('acilis3')
    durak = lambda: s.evaluate("(() => { const b = [...document.querySelectorAll('main section[id]')]; const y = innerWidth >= 1100 ? innerHeight / 2 : innerHeight * .72; return b.find((q) => { const r = q.getBoundingClientRect(); return r.top <= y && r.bottom > y })?.id })()")
    if tel:
        s.tap('.menu-tus'); s.wait_for_timeout(400); cek('menu'); dogru('liste açıldı', s.locator('.liste a').first.is_visible()); s.tap('.liste a[href="#mini-redis"]')
    else:
        s.hover('.liste a[href="#kerf"]'); s.wait_for_timeout(700); cek('vurgu'); s.click('.liste a[href="#mini-redis"]')
    s.wait_for_timeout(1500); cek('atlama'); dogru('listeden mini-redis', durak() == 'mini-redis')
    dogru('listede işaretli', s.locator('.liste a[aria-current]').get_attribute('href') == '#mini-redis')
    for ad in PRJ:   # her projenin ayrıntısı: deneme, notlar, taşma
        s.evaluate("(i) => document.getElementById(i).scrollIntoView({ behavior: 'instant' })", ad); s.wait_for_timeout(500); s.locator(f'#{ad} .tus-ana').click(); s.wait_for_timeout(1100)
        d = s.evaluate("(() => { const d = document.querySelector('dialog.ayrinti'); return { acik: d.open, tasma: d.scrollWidth - d.clientWidth, sim: d.querySelector('.sim')?.childElementCount ?? null, simBoy: d.querySelector('.sim')?.clientHeight ?? 0, not: d.querySelectorAll('.notlar li').length, arac: d.querySelectorAll('.araclar span').length, odak: d.contains(document.activeElement) } })()"); print(ad, d)
        dogru(ad + ' ayrıntı', d['acik'] and d['tasma'] <= 0 and d['not'] > 3 and d['sim'] != 0 and d['odak']); cek('ay-' + ad)
        if d['sim']: s.evaluate("document.querySelector('dialog.ayrinti .sim').closest('section').scrollIntoView({ block: 'start', behavior: 'instant' })"); s.wait_for_timeout(1200); cek('sim-' + ad)
        s.keyboard.press('Escape'); s.wait_for_timeout(550); dogru(ad + ' Esc kapattı', not s.evaluate("document.querySelector('dialog.ayrinti').open"))
    s.click('.dil button[lang=tr]'); s.wait_for_timeout(700); s.evaluate("document.getElementById('infrared').scrollIntoView({ behavior: 'instant' })"); s.wait_for_timeout(1500); cek('tr-infrared'); dogru('Türkçe', s.evaluate('document.documentElement.lang') == 'tr' and 'incele' in s.inner_text('#infrared .tus-ana'))
    s.evaluate("document.getElementById('hakkimda').scrollIntoView({ behavior: 'instant' })"); s.wait_for_timeout(1200); cek('tr-hakkimda'); s.evaluate("scrollTo({ top: 1e6, behavior: 'instant' })"); s.wait_for_timeout(1300); cek('tr-iletisim'); dogru('son bölüm iletişim', durak() == 'iletisim')
    if not tel:
        s.evaluate('scrollTo(0, 0)'); s.wait_for_timeout(600); s.evaluate('document.activeElement.blur()'); sira = []
        for _ in range(17): s.keyboard.press('Tab'); sira.append(s.evaluate("document.activeElement.textContent.trim().slice(0, 24) || document.activeElement.tagName"))
        print('sekme sırası:', sira); s.keyboard.press('Enter'); s.wait_for_timeout(900)
    dogru('yana taşma yok', s.evaluate('document.documentElement.scrollWidth - innerWidth') <= 0)
    print('\n'.join(I)); print('\n'.join(dict.fromkeys(H)) or 'hata yok'); b.close()
