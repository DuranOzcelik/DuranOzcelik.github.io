import { useCallback, useEffect, useRef, useState } from 'react'
import { DilDugmesi, useDil } from '../ortak/dil.jsx'
import { Ayrinti, Baglar } from '../ortak/Ayrinti.jsx'
import { Video } from '../ortak/Video.jsx'
import { github, linkedin, posta, proje, yol } from '../ortak/veri.js'
import { TANITIM, ILGI, ISLER } from '../ortak/hakkimda.js'
import { GitHubIkonu, LinkedInIkonu, PostaIkonu, DisBagIkonu } from '../ortak/ikonlar.jsx'
import { DURAK, PROJE_DURAK, Y } from './duraklar.js'
import { METIN } from './metin.js'
import { Sahne } from './sahne.js'
import yer from './yer.json'

const SIRA = Object.fromEntries(DURAK.map((d, i) => [d.id, i]))

export default function Uygulama() {
  const { dil, c } = useDil(), [durak, setDurak] = useState(0), [vurgu, setVurgu] = useState(null), [yanan, setYanan] = useState([]), [ayrinti, setAyrinti] = useState(null), [menu, setMenu] = useState(false)
  const resim = useRef(), sahne = useRef(), metin = useRef(), ziplama = useRef(false)

  useEffect(() => {
    const s = sahne.current = new Sahne(resim.current, {}); s.dil = document.documentElement.lang === 'tr' ? 1 : 0
    const ilk = SIRA[location.hash.slice(1)] ?? 0
    if (ilk) { document.getElementById(DURAK[ilk].id).scrollIntoView({ behavior: 'instant' }); s.i = s.hedef = ilk; setDurak(ilk); setYanan(PROJE_DURAK.map((d) => d.id)); s.goster(ilk).then(() => s.onyukle()); s.isikKur().then(() => { s.yandi = true; s.isikKapat() }) }
    else { s.goster(0); s.yak((ad) => setYanan((y) => (y.includes(ad) ? y : [...y, ad]))) }
    const g = new IntersectionObserver((k) => { for (const e of k) if (e.isIntersecting) { const i = SIRA[e.target.id]; setDurak(i); s.git(i, ziplama.current); ziplama.current = false } },
      { rootMargin: matchMedia('(min-width: 1100px), (min-width: 640px) and (orientation: landscape)').matches ? '-50% 0px -49.9% 0px' : '-72% 0px -27.9% 0px' })
    metin.current.querySelectorAll('section[id]').forEach((b) => g.observe(b))
    return () => { g.disconnect(); resim.current?.querySelector('.kareler')?.replaceChildren(); resim.current?.querySelector('.isiklar')?.replaceChildren() }
  }, [])
  useEffect(() => { sahne.current?.dilDegis(dil) }, [dil])
  useEffect(() => { sahne.current?.vurgula(durak ? null : vurgu) }, [vurgu, durak])
  useEffect(() => { document.querySelector('meta[name=theme-color]').content = DURAK[durak].vurgu }, [durak])

  const git = useCallback((e, id) => {   // listeden seçilince araya yürüyüş girmez, resim yumuşakça değişir
    if (e.metaKey || e.ctrlKey || e.shiftKey) return
    e.preventDefault(); setMenu(false); setVurgu(null); ziplama.current = Math.abs(SIRA[id] - (sahne.current?.i ?? 0)) > 1
    const b = document.getElementById(id); b.scrollIntoView({ behavior: 'instant' }); b.focus({ preventScroll: true }); history.replaceState(null, '', '#' + id)
  }, [])
  const kapat = useCallback(() => setAyrinti(null), []), simdi = DURAK[durak], gosterilen = !durak && vurgu ? proje[vurgu] : null

  const bag = (id, ad) => {
    const pr = !!proje[id], isikli = pr && (durak ? simdi.id === id : vurgu ? vurgu === id : yanan.includes(id))
    return <li key={id}><a href={'#' + id} aria-current={simdi.id === id ? 'true' : undefined} className={pr ? `pencere${isikli ? ' yanik' : ''}` : undefined} onClick={(e) => git(e, id)} onPointerEnter={(e) => pr && e.pointerType === 'mouse' && setVurgu(id)} onPointerLeave={() => setVurgu(null)} onFocus={() => pr && setVurgu(id)} onBlur={() => setVurgu(null)}>{ad}</a></li>
  }
  const liste = <>
    <ul className="dukkanlar">{PROJE_DURAK.map((d) => bag(d.id, c(proje[d.id].ad)))}</ul>
    <ul className="digerleri">{bag('hakkimda', c(Y.hakkimda))}{bag('iletisim', c(Y.iletisim))}</ul>
  </>

  return (
    <div className={`sokak${durak ? '' : ' giriste'}`} style={{ '--boya': simdi.boya, '--vurgu': simdi.vurgu, '--vurgu-yazi': simdi.vurguYazi }}>
      <a className="atla" href="#hookguard" onClick={(e) => git(e, 'hookguard')}>{c(Y.projeler)}</a>
      <header className="ust"><a href="#giris" className="ad" onClick={(e) => git(e, 'giris')}>Duran Özçelik</a><button type="button" className="menu-tus" aria-expanded={menu} aria-controls="menu" onClick={() => setMenu(!menu)}>{c(menu ? Y.kapat : Y.projeler)}</button><DilDugmesi /></header>
      <nav id="menu" className={`liste${menu ? ' acik' : ''}`} aria-label={c(Y.sayfa)} onKeyDown={(e) => e.key === 'Escape' && setMenu(false)}>{liste}</nav>

      <div className="resim" ref={resim}>
        <div className="kadraj" role="img" aria-label={c(Y.resim)}><div className="kareler" /><div className="isiklar" /><noscript><img className="duran" src={yol('sokak/genis-1800.webp')} alt="" /></noscript></div>
        <svg className="bolgeler" viewBox="0 0 1000 1000" aria-hidden="true">
          {durak === 0 && Object.entries(yer.genis).map(([id, n]) => <a key={id} href={'#' + id} tabIndex={-1} onClick={(e) => git(e, id)} onPointerEnter={() => setVurgu(id)} onPointerLeave={() => setVurgu(null)}><polygon points={n.map((p) => p.join(',')).join(' ')} /></a>)}
          {simdi.id === 'iletisim' && <a href={`mailto:${posta}`} tabIndex={-1}><polygon points={yer.posta.map((p) => p.join(',')).join(' ')} /></a>}
          {METIN[simdi.id] && <a href={'#' + simdi.id} tabIndex={-1} onClick={(e) => { e.preventDefault(); setAyrinti(simdi.id) }}><polygon points="60,300 940,300 940,760 60,760" /></a>}
        </svg>
      </div>

      <main ref={metin}>
        <section id="giris" tabIndex={-1}><div className="pano">
          <h1>{c(Y.merhaba)}</h1>
          <p className="buyuk">{c(Y.is)}</p>
          <div className="alt"><p className="genis-ekran">{c(Y.nasil)}</p><p className="dar-ekran">{c(Y.nasilDar)}</p></div>
          <p className="tuslar"><a className="tus-ana" href="#hookguard" onClick={(e) => git(e, 'hookguard')}>{c(Y.gez)}</a></p>
          <p className={`onizleme${gosterilen ? ' acik' : ''}`} aria-hidden="true">{gosterilen && <><b>{c(gosterilen.ad)}</b>{c(METIN[vurgu].nedir).split('. ')[0]}.</>}</p>
        </div></section>
        {PROJE_DURAK.map((d) => { const p = proje[d.id]; return (
          <section key={d.id} id={d.id} tabIndex={-1} aria-labelledby={d.id + '-ad'}><div className="pano">
            <h2 id={d.id + '-ad'}>{c(p.ad)}</h2>
            <p className="nedir">{c(METIN[d.id].nedir)}</p>
            <p className="vitrin alt">{c(METIN[d.id].vitrin)}</p>
            {p.video && <button type="button" className="ekran" onClick={() => setAyrinti(d.id)} aria-label={`${c(p.ad)}: ${c(Y.ayrinti)}`}><Video kucuk kaynak={p.video} oynat={simdi.id === d.id && !ayrinti} etiket={c(Y.kayit)} controls={false} /></button>}
            {d.id === 'infrared' && <button type="button" className="ekran" onClick={() => setAyrinti(d.id)} aria-label={`${c(p.ad)}: ${c(Y.ayrinti)}`}><img src={yol('afis/ir-arayuz.webp')} alt={c(Y.arayuz)} loading="lazy" /></button>}
            <noscript><p>{c(METIN[d.id].fark)}</p><p>{c(METIN[d.id].nasil)}</p></noscript>
            <p className="tuslar"><button type="button" className="tus-ana" onClick={() => setAyrinti(d.id)}>{c(Y.ayrinti)}</button><Baglar p={p} /></p>
          </div></section>) })}
        <section id="hakkimda" tabIndex={-1} aria-labelledby="hakkimda-ad"><div className="pano">
          <h2 id="hakkimda-ad">{c(Y.hakkimda)}</h2>
          {TANITIM.map((t, i) => <p key={i}>{c(t)}</p>)}
          <div className="alt"><h3>{c(Y.ilgi)}</h3>
          <dl className="ilgiler">{ILGI.map(([a, b]) => <div key={c(a)}><dt>{c(a)}</dt><dd>{c(b)}</dd></div>)}</dl></div>
          <h3>{c(Y.isler)}</h3>
          <ul className="isler">{ISLER.map((s) => <li key={c(s.ad)}><h4>{s.bag ? <a href={s.bag} target="_blank" rel="noreferrer">{c(s.ad)}<DisBagIkonu /></a> : c(s.ad)}</h4><p className="rol">{c(s.rol)}, {c(s.tarih)}</p><p>{c(s.ne)}</p></li>)}</ul>
        </div></section>
        <section id="iletisim" tabIndex={-1} aria-labelledby="iletisim-ad"><div className="pano">
          <h2 id="iletisim-ad">{c(Y.iletisim)}</h2>
          <p className="buyuk">{c(Y.yaz)}</p>
          <p className="tuslar"><a className="tus-ana posta" href={`mailto:${posta}`}><PostaIkonu />{c(Y.eposta)}</a></p>
          <ul className="iletisim alt"><li><a href={github} target="_blank" rel="noreferrer"><GitHubIkonu />GitHub</a></li><li><a href={linkedin} target="_blank" rel="noreferrer"><LinkedInIkonu />LinkedIn</a></li></ul>
        </div></section>
      </main>
      <Ayrinti id={ayrinti} kapat={kapat} sinif="sokak-ayrinti" style={((d) => ({ '--boya': d.boya, '--vurgu': d.vurgu, '--vurgu-yazi': d.vurguYazi }))(DURAK[SIRA[ayrinti] ?? durak])} />
    </div>
  )
}
