import { useEffect, useRef } from 'react'
import { useDil } from './dil.jsx'
import { yol } from './veri.js'

const az = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
// Proje kaydı: yalnızca `oynat` iken yüklenir ve oynar. Az hareket isteyen ziyaretçide düğmeyle başlar.
// `kucuk`: dar panel için küçültülmüş kopya; büyüğünü tarayıcı küçültünce yazılar pürüzlü çıkıyor.
export function Video({ kaynak, oynat, etiket, kucuk, ...o }) {
  const { dil } = useDil(), ref = useRef(), ad = kaynak[dil ? 'tr' : 'en'] ?? kaynak.en
  useEffect(() => { const v = ref.current; if (oynat && !az) v.play().catch(() => {}); else v.pause() }, [oynat, ad])
  return <video ref={ref} key={ad} src={yol(`video/${kucuk ? 'kucuk/' : ''}${ad}.mp4`)} poster={yol(`afis/${ad}.webp`)} aria-label={etiket} muted loop playsInline preload="none" controls={az} {...o} />
}
