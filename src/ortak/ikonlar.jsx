import { yol } from './veri.js'

const DOSYA = {
  TypeScript: 'typescript-icon', React: 'react', 'React 19': 'react', WXT: 'wxt', Vite: 'vite-icon', 'Three.js': 'threejs', Python: 'python', FastAPI: 'fastapi-icon',
  'scikit-learn': 'scikitlearn', Vitest: 'vitest', pytest: 'pytest', 'GitHub Actions': 'github-actions', 'GitHub Pages': 'github-icon', PyTorch: 'pytorch-icon', NumPy: 'numpy',
  Docker: 'docker-icon', 'Cloud Run': 'google-cloud-run', 'Cloud Functions': 'google-cloud-functions', JavaScript: 'javascript', 'MapLibre GL JS': 'maplibre', 'C#': 'c-sharp',
  '.NET 10': 'dotnet', 'ASP.NET Core 10': 'dotnet', 'PostgreSQL 18': 'postgresql', 'Windows Service': 'microsoft-windows-icon', 'React Router': 'react-router', PySide6: 'qt',
  'Word COM': 'microsoft-icon', 'Java 21': 'java', 'JUnit 5': 'junit5', 'git fsck': 'git-icon', OpenCV: 'opencv', 'Google Drive API': 'google-drive', Dart: 'dart',
  Flutter: 'flutter-icon', SymPy: 'sympy', pandas: 'pandas-icon', Plotly: 'plotly', Streamlit: 'streamlit',
}
const KOYU = new Set(['threejs', 'github-icon'])   // siyah logolar koyu zeminde ters çevrilir

export function AracIkonu({ ad, boy = 18 }) {
  const f = DOSYA[ad]
  return f ? <img src={yol(`ikon/${f}.svg`)} alt="" height={boy} width={boy} className={KOYU.has(f) ? 'ikon-koyu' : undefined} loading="lazy" decoding="async" /> : null
}

export const IKON_YOLU = {
  github: 'M12 1.5a10.5 10.5 0 0 0-3.32 20.46c.53.1.72-.23.72-.5v-1.77c-2.92.63-3.54-1.41-3.54-1.41-.48-1.21-1.17-1.54-1.17-1.54-.95-.65.08-.64.08-.64 1.06.08 1.61 1.09 1.61 1.09.94 1.6 2.46 1.14 3.06.87.1-.68.37-1.14.67-1.4-2.33-.27-4.78-1.17-4.78-5.19 0-1.15.41-2.08 1.08-2.82-.1-.27-.47-1.33.1-2.78 0 0 .88-.28 2.89 1.08a10 10 0 0 1 5.26 0c2-1.36 2.88-1.08 2.88-1.08.58 1.45.22 2.51.11 2.78.67.74 1.08 1.67 1.08 2.82 0 4.03-2.46 4.92-4.8 5.18.38.32.71.96.71 1.94v2.88c0 .28.19.61.73.5A10.5 10.5 0 0 0 12 1.5Z',
  linkedin: 'M20.4 2H3.6A1.6 1.6 0 0 0 2 3.6v16.8A1.6 1.6 0 0 0 3.6 22h16.8a1.6 1.6 0 0 0 1.6-1.6V3.6A1.6 1.6 0 0 0 20.4 2ZM8 19H5V9.6h3V19ZM6.5 8.3a1.75 1.75 0 1 1 0-3.5 1.75 1.75 0 0 1 0 3.5ZM19 19h-3v-4.6c0-1.1 0-2.5-1.5-2.5s-1.8 1.2-1.8 2.4V19h-3V9.6h2.9v1.3a3.1 3.1 0 0 1 2.8-1.5c3 0 3.6 2 3.6 4.5V19Z',
  posta: 'M3 5.5h18v13H3zM3.4 6l8.6 7 8.6-7',
}
const Cizim = ({ children, ...o }) => <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" {...o}>{children}</svg>
export const GitHubIkonu = (o) => <Cizim {...o}><path fill="currentColor" d={IKON_YOLU.github} /></Cizim>
export const LinkedInIkonu = (o) => <Cizim {...o}><path fill="currentColor" d={IKON_YOLU.linkedin} /></Cizim>
export const PostaIkonu = (o) => <Cizim {...o}><path fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" d={IKON_YOLU.posta} /></Cizim>
export const DisBagIkonu = (o) => <Cizim width="16" height="16" {...o}><path fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" d="M8 6h10v10M18 6 6 18" /></Cizim>
export const KodIkonu = (o) => <Cizim width="18" height="18" {...o}><path fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" d="m8 7-5 5 5 5M16 7l5 5-5 5" /></Cizim>
