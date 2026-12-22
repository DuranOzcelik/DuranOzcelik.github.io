import { useEffect, useRef } from 'react'
import './benzetim.css'
import './ayrinti.css'
import { useDil } from './dil.jsx'
import { proje, kaynakBag, yol } from './veri.js'
import { METIN } from '../sokak/metin.js'
import { Video } from './Video.jsx'
import { AracIkonu, DisBagIkonu, KodIkonu } from './ikonlar.jsx'

const SIM = { 'land-change': 'karsilastir', docfiller: 'eslestir', 'mini-redis': 'resp', 'load-balancer': 'dengeleyici', 'git-from-scratch': 'git', 'dns-resolver': 'dns', infrared: 'kizilotesi', 'fiat-shamir': 'fiat' }
const Y = {
  kayit: ['Recording of the project running', 'Projenin çalışırken alınmış kaydı'], arayuz: ['The interface, built with Flutter', 'Flutter ile yapılan arayüz'], dene: ['Try the project', 'Projeyi deneyin'], fark: ['What sets it apart', 'Farkı'], nasil: ['How it was built', 'Nasıl geliştirildi'], ozet: ['At a glance', 'Özet bilgiler'],
  notlar: ['Technical details', 'Teknik ayrıntılar'], araclar: ['Technologies used', 'Kullanılan teknolojiler'], kapat: ['Close', 'Kapat'], kaynak: ['View the source code', 'Kaynak kodu görüntüle'], canli: ['Visit the site', 'Siteyi ziyaret et'], satir: ['lines', 'satır'],
}

// Projenin kendi kodundan taşınan deneme; ilk açıldığında yüklenir.
function Deneme({ ad }) {
  const { dil } = useDil(), ref = useRef()
  useEffect(() => {
    let dur, birak = false; const kutu = ref.current, durum = { gorunur: false }
    const g = new IntersectionObserver(([e]) => { durum.gorunur = e.isIntersecting }); g.observe(kutu)
    import('./benzetim.js').then(({ KUR }) => { if (!birak) { kutu.textContent = ''; dur = KUR[ad](kutu, dil ? 'tr' : 'en', durum) } })
    return () => { birak = true; g.disconnect(); dur?.(); kutu.textContent = '' }
  }, [ad, dil])
  return <div className="sim" ref={ref} />
}

export function Araclar({ p }) {
  const { c } = useDil()
  return <dl className="araclar">{p.diller.map(([bas, liste]) => <div key={c(bas)}><dt>{c(bas)}</dt><dd>{liste.map((a) => <span key={a}><AracIkonu ad={a} />{a}</span>)}</dd></div>)}</dl>
}

export function Baglar({ p }) {
  const { c } = useDil()
  return <>{p.canli && <a className="bag" href={p.canli} target="_blank" rel="noreferrer">{c(Y.canli)}<DisBagIkonu /></a>}<a className="bag" href={p.repo} target="_blank" rel="noreferrer"><KodIkonu />{c(Y.kaynak)}</a></>
}

/** Bir projenin tamamı: kayıt, deneme, koddan notlar, araçlar. Tarayıcının kendi dialog öğesi: odak içeride kalır, Esc kapatır. */
export function Ayrinti({ id, kapat, sinif = '', style }) {
  const { c } = useDil(), ref = useRef(), p = proje[id]
  useEffect(() => { const d = ref.current; if (id && !d.open) { d.showModal(); d.scrollTop = 0 } else if (!id && d.open) d.close() }, [id])
  useEffect(() => { document.documentElement.classList.toggle('ayrinti-acik', !!id) }, [id])
  return (
    <dialog ref={ref} className={`ayrinti ${sinif}`} style={style} aria-labelledby="ayrinti-ad" onClose={kapat} onClick={(e) => { if (e.target === ref.current) kapat() }}>
      {p && <div className="ayrinti-ic">
        <header><h2 id="ayrinti-ad">{c(p.ad)}</h2><button type="button" className="kapat" onClick={kapat} autoFocus>{c(Y.kapat)}</button></header>
        <div className="ayrinti-bas"><p className="cumle">{c(METIN[id].nedir)}</p><p className="baglar"><Baglar p={p} /></p></div>
        {p.video && <figure className="kayit"><Video kaynak={p.video} oynat etiket={c(Y.kayit)} /></figure>}
        {id === 'infrared' && <figure className="kayit"><img src={yol('afis/ir-arayuz.webp')} alt={c(Y.arayuz)} loading="lazy" /></figure>}
        <section className="anlatim"><div><h3 className="bolum">{c(Y.fark)}</h3><p>{c(METIN[id].fark)}</p></div><div><h3 className="bolum">{c(Y.nasil)}</h3><p>{c(METIN[id].nasil)}</p></div></section>
        {SIM[id] && <section><h3 className="bolum">{c(Y.dene)}</h3><Deneme ad={SIM[id]} /></section>}
        <section><h3 className="bolum">{c(Y.notlar)}</h3>
          <ul className="notlar">{p.pin.map((q) => <li key={q.dosya + q.ilk}><h4>{c(q.baslik)}</h4><p>{c(q.metin)}</p><a href={kaynakBag(p, q)} target="_blank" rel="noreferrer">{q.dosya.split('/').pop()}, {c(Y.satir)} {q.ilk}-{q.son}</a></li>)}</ul></section>
        <section><h3 className="bolum">{c(Y.araclar)}</h3><Araclar p={p} /></section>
        <section><h3 className="bolum">{c(Y.ozet)}</h3><dl className="olgular">{p.olgu.map(([a, b]) => <div key={c(a)}><dt>{c(a)}</dt><dd>{c(b)}</dd></div>)}</dl></section>
      </div>}
    </dialog>
  )
}
