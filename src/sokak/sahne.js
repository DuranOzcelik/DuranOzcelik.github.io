// Sağdaki resim: durak kareleri, aradaki kısa yürüyüş kayıtları ve girişte tek tek yanan dükkânlar.
import { yol } from '../ortak/veri.js'
import yer from './yer.json'
import { DURAK, kareAdi } from './duraklar.js'

const az = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
const TR_AYRI = new Set(['infrared'])   // tabelası çevrilen durak
const bekle = (ms) => new Promise((r) => setTimeout(r, ms))
const TR_YOL = new Set(['dns-resolver', 'infrared'])   // bu duraktan sonraki yürüyüşte tabela okunuyor

export class Sahne {
  constructor(kok, { hazir }) {
    this.kok = kok; this.i = 0; this.hedef = 0; this.atla = false; this.dil = 0; this.kareler = new Map(); this.klipler = new Map(); this.hazir = hazir
    this.kat = kok.querySelector('.kareler'); this.isiklar = kok.querySelector('.isiklar')
  }
  kareYolu(i, boy) { const a = kareAdi(i); return yol(`sokak/${a}${this.dil && TR_AYRI.has(a) ? '-tr' : ''}-${boy}.webp`) }
  kare(i) {
    const k = i + '/' + this.dil
    if (!this.kareler.has(k)) {
      const m = new Image(); m.decoding = 'async'; m.alt = ''; m.sizes = '(min-width: 1100px) max(100vh, calc(100vw - 640px)), (min-width: 640px) and (orientation: landscape) max(100vh, 54vw), max(100vw, 46vh)'; m.srcset = `${this.kareYolu(i, 900)} 900w, ${this.kareYolu(i, 1800)} 1800w`; m.src = this.kareYolu(i, 900)
      this.kareler.set(k, { m, tamam: m.decode().then(() => true, () => false) })
    }
    return this.kareler.get(k)
  }
  klip(i, yon) {   // i ile i+1 arası; yon -1 ise geriye doğru çekilmiş kopya
    const a = DURAK[i].id, ad = `${kareAdi(i)}${this.dil && TR_YOL.has(a) ? '-tr' : ''}${yon < 0 ? '-geri' : ''}`
    if (!this.klipler.has(ad)) {
      const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = yol(`sokak/yol/${ad}.mp4`); v.className = 'yuru'; v.disableRemotePlayback = true; v.setAttribute('aria-hidden', 'true')
      this.kat.append(v); this.klipler.set(ad, v)
      if (this.klipler.size > 6) { const [eski, e] = this.klipler.entries().next().value; e.remove(); e.removeAttribute('src'); e.load(); this.klipler.delete(eski) }
    } else { const v = this.klipler.get(ad); this.klipler.delete(ad); this.klipler.set(ad, v) }
    return this.klipler.get(ad)
  }
  async goster(i, sure) {
    const { m, tamam } = this.kare(i); await Promise.race([tamam, bekle(2500)])
    if (this.ust === m) return
    m.className = 'kare'; this.kat.append(m); const eski = this.ust; this.ust = m
    if (sure && eski) await m.animate([{ opacity: 0 }, { opacity: 1 }], { duration: sure, easing: 'ease' }).finished.catch(() => {})
    if (eski && eski !== this.ust) eski.remove()
  }
  async yuru(i, yon) {
    const v = this.klip(yon > 0 ? i : i - 1, yon), sonra = this.kare(i + yon)
    if (v.readyState < 3) await Promise.race([new Promise((r) => v.addEventListener('canplaythrough', r, { once: true })), bekle(450)])
    if (v.readyState < 3) return false
    this.kat.append(v); v.currentTime = 0; v.playbackRate = this.acele ? 1.7 : 1
    try { await v.play() } catch { return false }
    await Promise.race([new Promise((r) => (v.requestVideoFrameCallback ? v.requestVideoFrameCallback(r) : r())), bekle(200)])
    v.classList.add('acik'); this.isikKapat()
    await Promise.race([new Promise((r) => v.addEventListener('ended', r, { once: true })), bekle((v.duration / v.playbackRate) * 1000 + 600)])
    await Promise.race([sonra.tamam, bekle(1500)])
    if (this.ust !== sonra.m) { sonra.m.className = 'kare'; v.before(sonra.m); this.ust?.remove(); this.ust = sonra.m }
    await v.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160 }).finished.catch(() => {}); v.classList.remove('acik'); v.pause()
    return true
  }
  git(hedef, atla) { this.hedef = hedef; this.atla ||= atla; this.ilerle() }
  async ilerle() {
    if (this.mesgul) return; this.mesgul = true
    while (this.i !== this.hedef) {
      const fark = this.hedef - this.i, yon = Math.sign(fark); this.acele = Math.abs(fark) > 1
      const adim = !az && !this.atla && Math.abs(fark) <= 2 && !document.hidden
      if (adim && await this.yuru(this.i, yon)) this.i += yon
      else { const h = this.hedef; this.isikKapat(); await this.goster(h, az ? 0 : 420); this.i = h }
      if (this.i === this.hedef) this.atla = false
    }
    this.mesgul = false; this.hazir?.(this.i); this.onyukle()
  }
  onyukle() {
    const i = this.i; if (i + 1 < DURAK.length) this.kare(i + 1); if (i > 0) this.kare(i - 1)
    if (az) return
    if (i > 0) this.klip(i - 1, -1); if (i + 1 < DURAK.length) this.klip(i, 1)
  }
  async dilDegis(dil) { this.dil = dil; const a = kareAdi(this.i); if (TR_AYRI.has(a) && this.ust) await this.goster(this.i, 200); if (!this.mesgul) this.onyukle() }

  // ---- girişteki ışıklar: karanlık sokak ve her dükkânın kendi ışığı ----
  isikKur() {
    if (this.kurulu) return this.kurulu
    const koy = (ad, [x, y, w, h]) => { const m = new Image(); m.alt = ''; m.src = yol(`sokak/isik/${ad}.webp`); m.style.cssText = `left:${x}%;top:${y}%;width:${w}%;height:${h}%`; m.dataset.ad = ad; this.isiklar.append(m); return m.decode().catch(() => {}) }
    this.kurulu = Promise.all([koy('kapali', [0, 0, 100, 100]), ...yer.isik.map(([ad, ...k]) => koy(ad, k))]); return this.kurulu
  }
  async yak(yandi) {   // açılış: dükkânlar baştan sona sırayla yanar
    this.isiklar.classList.add('acik'); const hepsi = [...yer.isik.map(([ad]) => ad)]
    await Promise.race([this.isikKur(), bekle(4000)]); const L = (ad) => this.isiklar.querySelector(`[data-ad="${ad}"]`)
    if (az || this.i || this.hedef) return this.isikBitti(yandi, hepsi)
    await bekle(500)
    for (const [n, ad] of hepsi.entries()) {
      if (this.hedef) break
      const kirpis = ad === 'infrared' || ad === 'dns-resolver'
      L(ad).animate(kirpis ? [{ opacity: 0 }, { opacity: .8, offset: .2 }, { opacity: .1, offset: .32 }, { opacity: .9, offset: .5 }, { opacity: .5, offset: .6 }, { opacity: 1 }] : [{ opacity: 0 }, { opacity: 1 }], { duration: kirpis ? 700 : 480, fill: 'forwards', easing: 'ease-out' }); yandi(ad)
      await bekle(190 - n * 7)
    }
    await bekle(700); this.isikBitti(yandi, hepsi)
  }
  async isikBitti(yandi, hepsi) { hepsi.forEach(yandi); for (const m of this.isiklar.children) { m.getAnimations().forEach((a) => a.cancel()); m.style.opacity = 1 } this.yandi = true; await this.kare(0).tamam; if (!this.vurgulu) this.isikKapat(); this.onyukle() }
  isikKapat() { if (this.yandi) this.isiklar.classList.remove('acik') }
  vurgula(ad) {   // bir ad seçilince o dükkânın ışığı kalır, ötekiler kısılır
    this.vurgulu = ad; if (!this.yandi || this.i || this.hedef || this.mesgul) return
    if (ad) this.isiklar.classList.add('acik'); clearTimeout(this.vz)
    requestAnimationFrame(() => { for (const m of this.isiklar.children) if (m.dataset.ad !== 'kapali') m.style.opacity = !ad || m.dataset.ad === ad ? 1 : m.dataset.ad === 'sokak' ? .6 : .14 })
    if (!ad) this.vz = setTimeout(() => this.isikKapat(), 420)
  }
}
