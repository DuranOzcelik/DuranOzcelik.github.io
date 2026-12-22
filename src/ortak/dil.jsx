import { createContext, useContext, useLayoutEffect, useState } from 'react'

const Baglam = createContext(null)
const kayitli = () => { try { return localStorage.getItem('dil') === 'tr' ? 1 : 0 } catch { return 0 } }

// Metinler her yerde [İngilizce, Türkçe] çifti: c(cift) seçili dildekini verir.
export function DilSaglayici({ children }) {
  const [dil, setDil] = useState(kayitli)
  useLayoutEffect(() => {
    document.documentElement.lang = dil ? 'tr' : 'en'
    try { localStorage.setItem('dil', dil ? 'tr' : 'en') } catch { /* gizli sekmede kayıt kapalı olabilir */ }
  }, [dil])
  return <Baglam.Provider value={{ dil, setDil, c: (m) => (Array.isArray(m) ? m[dil] : m) }}>{children}</Baglam.Provider>
}
export const useDil = () => useContext(Baglam)

export function DilDugmesi({ className = '' }) {
  const { dil, setDil } = useDil()
  return (
    <div className={`dil ${className}`} role="group" aria-label={dil ? 'Dil' : 'Language'}>
      {['EN', 'TR'].map((ad, i) => (
        <button key={ad} type="button" lang={i ? 'tr' : 'en'} aria-pressed={dil === i} aria-label={i ? 'Türkçe' : 'English'} onClick={() => setDil(i)}>{ad}</button>
      ))}
    </div>
  )
}
