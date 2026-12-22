// Derlemede sayfayı HTML'e yazar; JavaScript kapalıyken ve arama motorlarında metinler okunur.
import { renderToStaticMarkup } from 'react-dom/server'
import { DilSaglayici } from '../ortak/dil.jsx'
import Uygulama from './Uygulama.jsx'

export const html = () => renderToStaticMarkup(<DilSaglayici><Uygulama /></DilSaglayici>)
