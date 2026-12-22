import { createRoot } from 'react-dom/client'
import '@fontsource-variable/besley/index.css'
import '@fontsource-variable/commissioner/wght.css'
import './sokak.css'
import { DilSaglayici } from '../ortak/dil.jsx'
import Uygulama from './Uygulama.jsx'

const kok = document.getElementById('kok')
createRoot(kok).render(<DilSaglayici><Uygulama /></DilSaglayici>)
kok.dataset.hazir = ''
