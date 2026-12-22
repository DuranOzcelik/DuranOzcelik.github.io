import veri from './veri.json'

export const { projeler, github, linkedin, posta } = veri
export const proje = Object.fromEntries(projeler.map((p) => [p.id, p]))
export const kaynakBag = (p, pin) => `${p.repo}/blob/${p.sha}/${pin.dosya}#L${pin.ilk}-L${pin.son}`
export const yol = (y) => `${import.meta.env.BASE_URL}${y}`
