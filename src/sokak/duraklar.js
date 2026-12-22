import { METIN } from './metin.js'

// Sokaktaki duraklar, yürüyüş sırasıyla. Renkler 60-30-10: boya zemin, beyaz ikinci renk (menü), vurgu düğme ve seçili satır
export const DURAK = [
  { id: 'giris', kare: 'genis', boya: '#2fb0ff', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'hookguard', boya: '#25cbbd', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'land-change', boya: '#7fd64a', vurgu: '#0b4a2b', vurguYazi: '#ffffff' },
  { id: 'kerf', boya: '#ff9d3d', vurgu: '#10286e', vurguYazi: '#ffffff' },
  { id: 'pano', boya: '#ffd42a', vurgu: '#1b3fd8', vurguYazi: '#ffffff' },
  { id: 'docfiller', boya: '#ff9dbf', vurgu: '#8a0f3c', vurguYazi: '#ffffff' },
  { id: 'mini-redis', boya: '#ff7d66', vurgu: '#10286e', vurguYazi: '#ffffff' },
  { id: 'load-balancer', boya: '#7fa8ff', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'git-from-scratch', boya: '#cfe640', vurgu: '#14181d', vurguYazi: '#ffffff' },
  { id: 'dns-resolver', boya: '#35d3ee', vurgu: '#10286e', vurguYazi: '#ffffff' },
  { id: 'infrared', boya: '#c39bff', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'fiat-shamir', boya: '#22c67e', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'hakkimda', kare: 'ben', boya: '#2fb0ff', vurgu: '#ffe135', vurguYazi: '#0b1526' },
  { id: 'iletisim', kare: 'son', boya: '#2fb0ff', vurgu: '#ffe135', vurguYazi: '#0b1526' },
]
export const kareAdi = (i) => DURAK[i].kare ?? DURAK[i].id
export const PROJE_DURAK = DURAK.filter((d) => METIN[d.id])

export const Y = {
  merhaba: ["Hello, I'm Duran Özçelik.", 'Merhaba, ben Duran Özçelik.'],
  is: ['I am a computer engineer. I develop web and desktop applications, and work on projects in machine learning and systems programming.', 'Bilgisayar mühendisiyim. Web ve masaüstü uygulamaları geliştiriyor, makine öğrenmesi ve sistem programlama alanlarında projeler yapıyorum.'],
  nasil: ['Each shop on this street introduces one of my projects. You can scroll to walk past the shops or choose a project from the list.', 'Bu sokakta her dükkân bir projemi tanıtıyor. Sayfayı kaydırarak dükkânları gezebilir ya da listeden bir proje seçebilirsiniz.'],
  nasilDar: ['Each shop on this street introduces one of my projects. You can scroll to walk past the shops or open the list of projects.', 'Bu sokakta her dükkân bir projemi tanıtıyor. Sayfayı kaydırarak dükkânları gezebilir ya da proje listesini açabilirsiniz.'],
  gez: ['Walk down the street', 'Sokağı gez'],
  projeler: ['Projects', 'Projeler'], kapat: ['Close', 'Kapat'], sayfa: ['Sections', 'Bölümler'], hakkimda: ['About me', 'Hakkımda'], iletisim: ['Contact', 'İletişim'],
  ayrinti: ['Explore the project', 'Projeyi incele'], kayit: ['Recording of the project running', 'Projenin çalışırken alınmış kaydı'], arayuz: ['The interface, built with Flutter', 'Flutter ile yapılan arayüz'],
  ilgi: ['Areas of interest', 'İlgi alanlarım'], isler: ['Work experience', 'İş deneyimi'],
  yaz: ['If you would like to ask about my projects or work together, you can reach me by email. Clicking the post box beside the door opens a new email.', 'Projelerim hakkında soru sormak ya da birlikte çalışmak isterseniz bana e-\u2060posta ile ulaşabilirsiniz. Kapının yanındaki posta kutusuna tıkladığınızda yeni bir e-\u2060posta açılır.'], eposta: ['Send an email', 'E-posta gönder'],
  resim: ['A small street at dusk. Every shop window belongs to one project.', 'Akşamüstü küçük bir sokak. Her vitrin bir projeye ait.'],
}
