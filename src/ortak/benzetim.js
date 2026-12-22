/* Proje sayfalarındaki denemeler. Her biri projenin kendi kodundan taşındı; kaynak dosyalar notlarda yazıyor. */
import { yol } from './veri.js'
  var az = matchMedia('(prefers-reduced-motion: reduce)');
  function dil() { return document.documentElement.lang === 'tr' ? 'tr' : 'en'; }
  function yap(etiket, sinif, metin) {
    var e = document.createElement(etiket);
    if (sinif) e.className = sinif;
    if (metin != null) e.textContent = metin;
    return e;
  }
  function dugme(metin, sinif, is) { var b = yap('button', 'tus' + (sinif ? ' ' + sinif : ''), metin); b.type = 'button'; b.addEventListener('click', is); return b; }
  function secim(secenekler, secili, degisti) {
    var kap = yap('div', 'secim'); kap.setAttribute('role', 'group');
    secenekler.forEach(function (s) {
      var b = yap('button', '', s[1]); b.type = 'button'; b.setAttribute('aria-pressed', String(s[0] === secili));
      b.addEventListener('click', function () {
        kap.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        degisti(s[0]);
      });
      kap.appendChild(b);
    });
    return kap;
  }
  function yuzde(n, d) { return d === 'tr' ? '%' + n : n + '%'; }
  function sayi(n, d, k) { return n.toLocaleString(d === 'tr' ? 'tr-TR' : 'en-GB', { maximumFractionDigits: k || 0 }); }

  /* ================= Yük dengeleyici: Balancer.pick, LoadBalancer.handle, Backend.report ve RateLimiter'ın taşıması ================= */
  function dengeleyici(kutu, d, durum) {
    var M = {
      en: { not: 'Requests arrive about 40 times a second from 30 clients, and four simulated servers answer them. Pick a rule, slow C down or stop a server, and watch where the traffic goes.',
        kural: [['ROUND_ROBIN', 'Round robin'], ['LEAST_CONNECTIONS', 'Least connections'], ['LEAST_LATENCY', 'Least latency']],
        yavas: 'Slow down server C', hizli: 'Speed C up again', patlama: 'Send 150 requests at once from one client', durdur: 'Pause', surdur: 'Resume',
        bas: ['Server', 'Requests in flight', 'Estimate', 'Share', 'The balancer sees it as', ''],
        dur: 'Stop', basla: 'Start', durEt: function (a) { return 'Stop server ' + a; }, baslaEt: function (a) { return 'Start server ' + a; },
        hal: { ic: 'in rotation', dis: 'out of rotation', yarim: '1 of 2 checks passed' },
        ort: 'Average response', p95: 'Slowest 5% above', tekrar: 'Retried on another server', hata: 'Failed with 502 or 503', sinir: 'Refused with 429',
        kova: function (ip, t) { return 'Token bucket of ' + ip + ': ' + t + ' of 100'; },
        istek: function (n) { return n === 1 ? 'request' : 'requests'; },
        olay: {
          durdu: function (a, g, p) { return a + ' stopped.' + (g ? ' ' + g + ' GET ' + M.istek(g) + ' in flight there went to other servers.' : '') + (p ? ' ' + p + ' POST ' + M.istek(p) + ' got 502: ' + a + ' may already have done the work, so they are not sent again.' : ''); },
          baglanamadi: function (a, b) { return 'A request could not connect to ' + a + ', so ' + a + ' left the rotation at once' + (b ? ' and the request went to ' + b + '.' : ', and no other server was left: 502.'); },
          basladi: function (a) { return a + ' is running again. It rejoins the rotation after two health checks in a row pass.'; },
          yarim: function (a) { return a + ' passed one health check. One more and it is back.'; },
          dondu: function (a) { return a + ' passed two checks in a row and is back in the rotation.'; },
          bos: 'No healthy server is left: new requests get 503, no healthy backend.',
          patlama: function (ip, n, k, r) { return ip + ' sent 150 at once: ' + n + ' passed, ' + k + ' got 429 with Retry-After: ' + r + '.'; } },
        kaynak: 'The picking rules, the score (latency estimate times the queue the request would join, smoothing 0.3, half life five seconds), the retry rules, the health checks every 2 seconds with a threshold of 2 and the token bucket of 100 that refills at 50 a second follow Balancer.java, LoadBalancer.java, Backend.java and RateLimiter.java. The servers, the clients and the traffic are simulated: 8 in 10 requests are GET, the rest POST.' },
      tr: { not: 'Saniyede yaklaşık 40 istek 30 istemciden geliyor, dört benzetim sunucusu yanıtlıyor. Bir kural seçin, C sunucusunu yavaşlatın ya da bir sunucuyu durdurun, trafiğin nereye gittiğine bakın.',
        kural: [['ROUND_ROBIN', 'Sırayla'], ['LEAST_CONNECTIONS', 'En az bağlantı'], ['LEAST_LATENCY', 'En düşük gecikme']],
        yavas: 'C sunucusunu yavaşlat', hizli: 'C\'yi yeniden hızlandır', patlama: 'Tek istemciden aynı anda 150 istek gönder', durdur: 'Duraklat', surdur: 'Sürdür',
        bas: ['Sunucu', 'Süren istekler', 'Tahmin', 'Pay', 'Dengeleyicinin gözünde', ''],
        dur: 'Durdur', basla: 'Başlat', durEt: function (a) { return a + ' sunucusunu durdur'; }, baslaEt: function (a) { return a + ' sunucusunu başlat'; },
        hal: { ic: 'devrede', dis: 'devre dışı', yarim: '2 kontrolden 1\'i geçti' },
        ort: 'Ortalama yanıt', p95: 'En yavaş %5 bunun üstünde', tekrar: 'Başka sunucuda yeniden denenen', hata: '502 ya da 503 ile biten', sinir: '429 ile geri çevrilen',
        kova: function (ip, t) { return ip + ' jeton kovası: 100\'de ' + t; },
        olay: {
          durdu: function (a, g, p) { return a + ' sunucusu durdu.' + (g ? ' Orada süren ' + g + ' GET isteği başka sunuculara gitti.' : '') + (p ? ' ' + p + ' POST isteği 502 aldı: ' + a + ' işi yapmış olabilir, bu yüzden yeniden gönderilmez.' : ''); },
          baglanamadi: function (a, b) { return 'Bir istek ' + a + ' sunucusuna bağlanamadı; ' + a + ' hemen devreden çıktı' + (b ? ' ve istek ' + b + ' sunucusuna gitti.' : ', başka sunucu kalmadığı için istek 502 aldı.'); },
          basladi: function (a) { return a + ' sunucusu yeniden çalışıyor. Art arda iki sağlık kontrolünü geçince devreye döner.'; },
          yarim: function (a) { return a + ' sunucusu bir sağlık kontrolünü geçti. Bir tane daha geçerse döner.'; },
          dondu: function (a) { return a + ' sunucusu art arda iki kontrolü geçti ve devreye döndü.'; },
          bos: 'Sağlıklı sunucu kalmadı: yeni istekler 503 alıyor, no healthy backend.',
          patlama: function (ip, n, k, r) { return ip + ' aynı anda 150 istek gönderdi: ' + n + ' tanesi geçti, ' + k + ' tanesi Retry-After: ' + r + ' ile 429 aldı.'; } },
        kaynak: 'Seçme kuralları, puan (gecikme tahmini çarpı isteğin gireceği kuyruk; yumuşatma 0,3, yarı ömür beş saniye), yeniden deneme kuralları, 2 saniyede bir yapılan ve eşiği 2 olan sağlık kontrolleri ile saniyede 50 dolan 100\'lük jeton kovası Balancer.java, LoadBalancer.java, Backend.java ve RateLimiter.java\'yı izler. Sunucular, istemciler ve trafik benzetimdir: her 10 isteğin 8\'i GET, kalanı POST.' }
    }[d];
    var SMOOTHING = 0.3, HALF_LIFE = 5.0, HIZ = 40, ESIK = 2, ARALIK = 2, KAPASITE = 100, DOLUM = 50, EPS = 1e-6, PATLAYAN = '198.51.100.7';
    var IDEMPOTENT = { GET: 1, HEAD: 1, PUT: 1, DELETE: 1, OPTIONS: 1, TRACE: 1 };
    var adlar = ['A', 'B', 'C', 'D'], taban = [38, 46, 42, 54];
    var sunucu = adlar.map(function (ad, i) { return { ad: ad, temel: taban[i], inFlight: 0, latencyMs: 0, measuredAt: 0, healthy: true, streak: 0, calisiyor: true }; });
    var algoritma = 'LEAST_LATENCY', cursor = 0, simdi = 0, sonraki = 0, kontrolZamani = ARALIK, bekleyen = [], gecmis = [], dagitim = [];
    var cYavas = false, duraklatildi = false, bosBildirildi = false, say = { tekrar: 0, hata: 0, sinir: 0 }, kovalar = new Map(), olaylar = [];

    function latencyEstimate(b, now) {
      if (b.measuredAt === 0) return 0;
      var idle = Math.max(0, now - b.measuredAt);
      return b.latencyMs * Math.pow(0.5, idle / HALF_LIFE);
    }
    function score(b, now) { return latencyEstimate(b, now) * (b.inFlight + 1); }
    function recordLatency(b, ms, now) {
      b.latencyMs = b.measuredAt === 0 ? ms : b.latencyMs + SMOOTHING * (ms - b.latencyMs);
      b.measuredAt = now;
    }
    function fasterOfTwo(usable) {
      if (usable.length < 2) return usable.length ? usable[0] : null;
      var first = Math.floor(Math.random() * usable.length), second = Math.floor(Math.random() * (usable.length - 1));
      if (second >= first) second++;
      var a = usable[first], b = usable[second];
      return score(b, simdi) < score(a, simdi) ? b : a;
    }
    function pick(haric) {   // sağlıksız ve bu istek için denenmiş sunucular atlanır
      var count = sunucu.length, start = ((cursor++ % count) + count) % count, best = null, usable = [];
      for (var i = 0; i < count; i++) {
        var c = sunucu[(start + i) % count];
        if (!c.healthy || haric.has(c)) continue;
        if (algoritma === 'ROUND_ROBIN') return c;
        usable.push(c);
        if (best === null || c.inFlight < best.inFlight) best = c;
      }
      return algoritma === 'LEAST_LATENCY' ? fasterOfTwo(usable) : best;
    }
    function dolu(k) { return Math.min(KAPASITE, k.t + (simdi - k.u) * DOLUM); }
    function acquire(ip) {   // 0: geçebilir; değilse kaç ms sonra geçebileceği
      var k = kovalar.get(ip), t = k ? dolu(k) : KAPASITE;
      if (t >= 1 - EPS) { kovalar.set(ip, { t: Math.max(0, t - 1), u: simdi }); return 0; }
      kovalar.set(ip, { t: t, u: simdi }); return Math.max(1, Math.ceil((1 - t) / DOLUM * 1000 - EPS));
    }
    function olay(metin) { olaylar.unshift([simdi, metin]); if (olaylar.length > 5) olaylar.pop(); olayCiz(); }
    function bosMu() { if (!bosBildirildi && !sunucu.some(function (b) { return b.healthy; })) { bosBildirildi = true; olay(M.olay.bos); } }
    function lognormal() { var u = 1 - Math.random(), v = Math.random(); return Math.exp(0.22 * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v)); }
    function dagit(r) {   // LoadBalancer.handle'daki döngü: seç, gönder, güvenliyse başka sunucuda yeniden dene
      var dusen = null;
      for (;;) {
        var b = pick(r.denenen);
        if (!b) { say.hata++; if (dusen) olay(M.olay.baglanamadi(dusen.ad, null)); bosMu(); return; }   // 503 hiç denenmediyse, yoksa 502
        if (r.denenen.size) say.tekrar++;
        r.denenen.add(b);
        if (!b.calisiyor) {   // ConnectException: sunucu hiçbir şey görmedi, POST bile başka yere gidebilir
          if (b.healthy) { b.healthy = false; b.streak = 0; dusen = dusen || b; }
          continue;
        }
        if (dusen) olay(M.olay.baglanamadi(dusen.ad, b.ad));
        var temel = b.ad === 'C' && cYavas ? 420 : b.temel;
        r.b = b; r.sure = temel * (1 + 0.12 * b.inFlight) * lognormal() / 1000; r.bitis = simdi + r.sure;
        b.inFlight++; bekleyen.push(r);
        dagitim.push(b.ad); if (dagitim.length > 300) dagitim.shift();
        return;
      }
    }
    function yeniIstek() {
      if (acquire('203.0.113.' + (1 + Math.floor(Math.random() * 30)))) { say.sinir++; return; }
      dagit({ yontem: Math.random() < 0.8 ? 'GET' : 'POST', denenen: new Set() });
    }
    function kontrol() {   // checkHealth: dolmuş kovaları at, her sunucuya GET /health; durum ancak art arda 2 sonuçla değişir
      kovalar.forEach(function (k, ip) { if (dolu(k) >= KAPASITE) kovalar.delete(ip); });
      sunucu.forEach(function (b) {
        var ok = b.calisiyor, once = b.healthy;
        if (ok === b.healthy) b.streak = 0;
        else if (++b.streak >= ESIK) { b.healthy = ok; b.streak = 0; }
        if (ok && !once) olay(b.healthy ? M.olay.dondu(b.ad) : M.olay.yarim(b.ad));
        if (b.healthy) bosBildirildi = false;
      });
    }
    function ilerle(dt) {
      var son = simdi + dt;
      for (;;) {   // gelişler ve sağlık kontrolleri zaman sırasıyla
        var t = Math.min(sonraki, kontrolZamani); if (t > son) break;
        simdi = t;
        if (t === kontrolZamani) { kontrol(); kontrolZamani += ARALIK; }
        else { yeniIstek(); sonraki += -Math.log(1 - Math.random()) / HIZ; }
      }
      simdi = son;
      bekleyen = bekleyen.filter(function (r) {
        if (r.bitis > simdi) return true;
        r.b.inFlight--; recordLatency(r.b, r.sure * 1000, r.bitis);
        gecmis.push(r.sure * 1000); if (gecmis.length > 300) gecmis.shift();
        return false;
      });
    }
    function degistir(b) {
      b.calisiyor = !b.calisiyor;
      if (b.calisiyor) olay(M.olay.basladi(b.ad));
      else {   // bağlantı kurulmuş istekler: yalnızca tekrarlanabilir yöntemler başka sunucuya gider, markDown yok
        var g = 0, p = 0, kalan = [];
        bekleyen = bekleyen.filter(function (r) { if (r.b !== b) return true; b.inFlight--; kalan.push(r); return false; });
        kalan.forEach(function (r) { if (IDEMPOTENT[r.yontem]) { g++; dagit(r); } else { p++; say.hata++; } });
        olay(M.olay.durdu(b.ad, g, p));
      }
      goster();
    }
    function patlat() {
      var gecen = 0, red = 0, bekle = 0;
      for (var i = 0; i < 150; i++) {
        var w = acquire(PATLAYAN);
        if (w) { red++; say.sinir++; bekle = w; } else { gecen++; dagit({ yontem: 'GET', denenen: new Set() }); }
      }
      olay(M.olay.patlama(PATLAYAN, gecen, red, Math.floor((bekle + 999) / 1000)));
      goster();
    }

    var ust = yap('div', 'sim-ust');
    ust.appendChild(secim(M.kural, algoritma, function (k) { algoritma = k; }));
    var yavasTus = dugme(M.yavas, '', function () { cYavas = !cYavas; yavasTus.textContent = cYavas ? M.hizli : M.yavas; satirlar[2].kok.classList.toggle('yavas', cYavas); });
    ust.appendChild(yavasTus);
    ust.appendChild(dugme(M.patlama, '', patlat));
    var durTus = dugme(M.durdur, '', function () { duraklatildi = !duraklatildi; durTus.textContent = duraklatildi ? M.surdur : M.durdur; durTus.setAttribute('aria-pressed', String(duraklatildi)); });
    durTus.setAttribute('aria-pressed', 'false'); ust.appendChild(durTus);
    kutu.appendChild(ust);
    kutu.appendChild(yap('p', 'sim-not', M.not));
    var liste = yap('div', 'sunucular');
    var bas = yap('div', 'sunucu sunucu-bas'); M.bas.forEach(function (x, i) { bas.appendChild(yap('span', i === 3 ? 'say' : i > 3 ? 'genis' : '', x)); }); liste.appendChild(bas);
    var satirlar = sunucu.map(function (b) {
      var kok = yap('div', 'sunucu'), kuyruk = yap('span', 'kuyruk'), cubuk = yap('i'), tah = yap('span'), pay = yap('span', 'say'), hal = yap('span', 'hal');
      var tus = dugme(M.dur, '', function () { degistir(b); });
      kuyruk.appendChild(cubuk); [yap('span', 'ad', b.ad), kuyruk, tah, pay, hal, tus].forEach(function (e) { kok.appendChild(e); });
      liste.appendChild(kok);
      return { kok: kok, cubuk: cubuk, tah: tah, pay: pay, hal: hal, tus: tus };
    });
    kutu.appendChild(liste);
    var kova = yap('div', 'kova'), kovaY = yap('span'), kovaK = yap('span', 'kuyruk'), kovaI = yap('i');
    kovaK.appendChild(kovaI); kova.appendChild(kovaY); kova.appendChild(kovaK); kutu.appendChild(kova);
    var sayilar = yap('dl', 'sayilar'), dd = {};
    [['ort', M.ort], ['p95', M.p95], ['tekrar', M.tekrar], ['hata', M.hata], ['sinir', M.sinir]].forEach(function (x) { var k = yap('div'); k.appendChild(yap('dt', '', x[1])); dd[x[0]] = k.appendChild(yap('dd', '', '…')); sayilar.appendChild(k); });
    kutu.appendChild(sayilar);
    var gunluk = yap('ul', 'olaylar'); gunluk.setAttribute('aria-live', 'polite'); kutu.appendChild(gunluk);
    kutu.appendChild(yap('p', 'sim-not', M.kaynak));

    function olayCiz() {
      gunluk.textContent = '';
      olaylar.forEach(function (o) { var li = yap('li'); li.appendChild(yap('time', '', sayi(o[0], d, 1) + ' s')); li.appendChild(yap('span', '', o[1])); gunluk.appendChild(li); });
    }
    function goster() {
      sunucu.forEach(function (b, i) {
        var s = satirlar[i], adet = dagitim.filter(function (x) { return x === b.ad; }).length;
        s.kok.classList.toggle('dusuk', !b.calisiyor);
        s.cubuk.style.width = Math.min(100, b.inFlight / 12 * 100) + '%';
        s.tah.textContent = Math.round(latencyEstimate(b, simdi)) + ' ms';
        s.pay.textContent = yuzde(dagitim.length ? Math.round(adet / dagitim.length * 100) : 0, d);
        var h = b.healthy ? 'ic' : b.calisiyor && b.streak ? 'yarim' : 'dis';
        s.hal.className = 'hal ' + h; s.hal.textContent = M.hal[h];
        s.tus.textContent = b.calisiyor ? M.dur : M.basla; s.tus.setAttribute('aria-label', b.calisiyor ? M.durEt(b.ad) : M.baslaEt(b.ad));
      });
      var k = kovalar.get(PATLAYAN), t = k ? Math.floor(dolu(k)) : KAPASITE;
      kovaY.textContent = M.kova(PATLAYAN, t); kovaI.style.width = t + '%';
      if (gecmis.length) {
        var sirali = gecmis.slice().sort(function (a, b) { return a - b; });
        dd.ort.textContent = Math.round(gecmis.reduce(function (a, b) { return a + b; }, 0) / gecmis.length) + ' ms';
        dd.p95.textContent = Math.round(sirali[Math.floor(sirali.length * .95)]) + ' ms';
      }
      dd.tekrar.textContent = sayi(say.tekrar, d); dd.hata.textContent = sayi(say.hata, d); dd.sinir.textContent = sayi(say.sinir, d);
    }
    var kare = 0, onceki = 0, gosterim = 0;
    function dongu(t) {
      kare = requestAnimationFrame(dongu);
      if (!durum.gorunur || duraklatildi) { onceki = 0; return; }
      var dt = onceki ? Math.min((t - onceki) / 1000, .1) : 0; onceki = t;
      ilerle(dt);
      if (t - gosterim > 120) { gosterim = t; goster(); }
    }
    if (az.matches) for (var i = 0; i < 300; i++) ilerle(.02);
    goster();
    kare = requestAnimationFrame(dongu);
    kutu.dengeTest = { ilerle: ilerle, goster: goster, sunucu: sunucu, say: say, kovalar: kovalar, durdur: function () { duraklatildi = true; } };   // başsız denetim için
    return function () { cancelAnimationFrame(kare); };
  }

  /* ================= Fiat-Shamir: keygen.py, prover.py ve verifier.py'nin BigInt ile taşıması ================= */
  function rastgeleBayt(n) { return crypto.getRandomValues(new Uint8Array(n)); }
  function bitli(bit) {
    var a = rastgeleBayt(Math.ceil(bit / 8)), x = 0n;
    for (var i = 0; i < a.length; i++) x = (x << 8n) | BigInt(a[i]);
    return x & ((1n << BigInt(bit)) - 1n);
  }
  function altinda(n) { var bit = n.toString(2).length; for (;;) { var x = bitli(bit); if (x < n) return x; } }
  function us(b, e, m) { var r = 1n; b %= m; while (e > 0n) { if (e & 1n) r = r * b % m; e >>= 1n; b = b * b % m; } return r; }
  function obeb(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  var KUCUK = [3n, 5n, 7n, 11n, 13n, 17n, 19n, 23n, 29n, 31n, 37n, 41n, 43n, 47n, 53n, 59n, 61n, 67n, 71n, 73n, 79n, 83n, 89n, 97n, 101n, 103n, 107n, 109n, 113n, 127n];
  function asalMi(n) {
    for (var i = 0; i < KUCUK.length; i++) { if (n === KUCUK[i]) return true; if (n % KUCUK[i] === 0n) return false; }
    var d = n - 1n, s = 0; while (!(d & 1n)) { d >>= 1n; s++; }
    for (var k = 0; k < 24; k++) {
      var x = us(altinda(n - 3n) + 2n, d, n);
      if (x === 1n || x === n - 1n) continue;
      var tanik = true;
      for (var j = 1; j < s && tanik; j++) { x = x * x % n; if (x === n - 1n) tanik = false; }
      if (tanik) return false;
    }
    return true;
  }
  function asal(bit) { for (;;) { var x = bitli(bit) | (1n << BigInt(bit - 1)) | 1n; if (asalMi(x)) return x; } }
  function anahtar(bit) {
    var p = asal(bit / 2), q = asal(bit / 2);
    while (p === q) q = asal(bit / 2);
    var n = p * q, s;
    for (;;) { s = altinda(n - 2n) + 2n; if (obeb(s, n) === 1n && s * s > n && s < n) break; }
    return { n: n, v: us(s, 2n, n), s: s };
  }
  function tersi(a, m) {   // simulator.py'deki _mod_inverse
    var r0 = a % m, r1 = m, s0 = 1n, s1 = 0n;
    while (r1) { var q = r0 / r1, t = r0 - q * r1; r0 = r1; r1 = t; t = s0 - q * s1; s0 = s1; s1 = t; }
    if (r0 !== 1n) throw Error('no inverse');
    return (s0 % m + m) % m;
  }
  function kisalt(x) { var t = x.toString(); return t.length > 18 ? t.slice(0, 8) + '…' + t.slice(-6) : t; }

  function fiat(kutu, d) {
    var M = {
      en: { durust: 'Prover knows the secret', hile: 'Prover is guessing', bir: 'Run one round', yirmi: 'Run 20 rounds', yeni: 'New key',
        n: 'Public n', v: 'Public v = s² mod n', gizli: 'The secret s stays with the prover.', basamak: 'digits',
        adim: ['Prover commits', 'Verifier asks', 'Prover answers', 'Verifier checks'], esit: 'equal', degil: 'not equal',
        kabul: 'Accepted: all 20 rounds passed.', red: function (k) { return 'Rejected: round ' + k + ' failed.'; },
        tur: function (ok) { return ok ? 'This round passed.' : 'This round failed.'; },
        sans: 'Someone who does not know s passes a round half the time, by answering r and hoping for e\u00a0=\u00a00. Passing all 20 by luck happens about once in 1,048,576 tries.',
        kaynak: 'Keys, rounds and the cheating strategy follow keygen.py, prover.py and verifier.py: a 512-bit n, the default key size of the project. The numbers are computed in your browser.',
        saglam: 'Soundness: can a guess get through?', saglamTus: 'Run the soundness test', calis: 'Running…',
        saglamNot: 'A prover who does not know s answers y = r every time, the strategy of DishonestProver in prover.py. For each number of rounds t it tries 1,000 times against the real check, as test_soundness does, and a separate run counts single rounds over 10,000 tries. The project itself asks for at least 10 rounds and uses 20 by default.',
        tek: function (k) { return 'A single round fooled the verifier ' + sayi(k, 'en') + ' times in 10,000, or ' + sayi(k / 100, 'en', 2) + '%.'; },
        turAd: function (t) { return t + (t === 1 ? ' round' : ' rounds'); },
        kandirdi: function (k, b) { return sayi(k, 'en') + ' of 1,000, expected ' + sayi(b, 'en', 1); },
        sifir: 'Zero knowledge: real or simulated?', gercek: 'real', sahte: 'simulated', denetle: 'Check my guesses', yeniK: 'New transcripts',
        sifirNot: 'Three of these transcripts come from the prover who knows s. The other three were made by ZKSimulator from simulator.py, which never sees s: it picks y and e first and works out x = y² × v⁻ᵉ mod n. Tick the ones you think are real.',
        sonucZ: function (k, g) { return 'You got ' + k + ' of 6 right. ' + (g === 6 ? 'All six' : g + ' of 6') + ' pass the check y² = x × vᵉ mod n, and half were made without s, so a transcript tells nothing about s.'; } },
      tr: { durust: 'Kanıtlayan gizli değeri biliyor', hile: 'Kanıtlayan tahmin ediyor', bir: 'Bir tur çalıştır', yirmi: '20 tur çalıştır', yeni: 'Yeni anahtar',
        n: 'Açık n', v: 'Açık v = s² mod n', gizli: 'Gizli s kanıtlayanda kalır.', basamak: 'basamak',
        adim: ['Kanıtlayan taahhüt eder', 'Doğrulayan sorar', 'Kanıtlayan yanıtlar', 'Doğrulayan denetler'], esit: 'eşit', degil: 'eşit değil',
        kabul: 'Kabul edildi: 20 turun hepsi geçti.', red: function (k) { return 'Reddedildi: ' + k + '. tur geçemedi.'; },
        tur: function (ok) { return ok ? 'Bu tur geçti.' : 'Bu tur geçemedi.'; },
        sans: 's\'yi bilmeyen biri r\'yi gönderip e\u00a0=\u00a00 gelmesini umarak bir turu yarı yarıya geçer. 20 turun hepsini şansla geçmesi yaklaşık 1.048.576 denemede bir olur.',
        kaynak: 'Anahtarlar, turlar ve hile yöntemi keygen.py, prover.py ve verifier.py\'yi izler: projenin varsayılan anahtar boyu olan 512 bitlik bir n. Sayılar tarayıcınızda hesaplanır.',
        saglam: 'Sağlamlık: tahminle geçilebilir mi?', saglamTus: 'Sağlamlık testini çalıştır', calis: 'Çalışıyor…',
        saglamNot: 's\'yi bilmeyen bir kanıtlayan her seferinde y = r yanıtını verir; prover.py\'deki DishonestProver\'ın yöntemi bu. Her tur sayısı t için, test_soundness\'ın yaptığı gibi gerçek denetime karşı 1.000 kez dener; ayrı bir çalıştırma da tek turları 10.000 denemede sayar. Projenin kendisi en az 10 tur ister, varsayılanı 20.',
        tek: function (k) { return 'Tek tur, 10.000 denemede ' + sayi(k, 'tr') + ' kez doğrulayanı kandırdı, yani %' + sayi(k / 100, 'tr', 2) + '.'; },
        turAd: function (t) { return t + ' tur'; },
        kandirdi: function (k, b) { return '1.000\'de ' + sayi(k, 'tr') + ', beklenen ' + sayi(b, 'tr', 1); },
        sifir: 'Sıfır bilgi: gerçek mi, benzetim mi?', gercek: 'gerçek', sahte: 'benzetim', denetle: 'Tahminlerimi denetle', yeniK: 'Yeni kayıtlar',
        sifirNot: 'Bu kayıtların üçü s\'yi bilen kanıtlayandan geliyor. Diğer üçünü, s\'yi hiç görmeyen simulator.py\'deki ZKSimulator üretti: önce y ile e\'yi seçip x = y² × v⁻ᵉ mod n\'yi hesaplıyor. Gerçek olduğunu düşündüklerinizi işaretleyin.',
        sonucZ: function (k, g) { return '6 kayıttan ' + k + ' tanesini bildiniz. ' + (g === 6 ? 'Altısı da' : '6 kayıttan ' + g + ' tanesi') + ' y² = x × vᵉ mod n denetimini geçiyor ve yarısı s olmadan üretildi; yani bir kayıt s hakkında hiçbir şey söylemiyor.'; } }
    }[d];
    var K = anahtar(512), durust = true, calisiyor = false, zaman = [], vTers = tersi(K.v, K.n);
    function tur() {
      var r = altinda(K.n - 2n) + 2n, x = us(r, 2n, K.n), e = altinda(2n);
      var y = durust ? (e === 0n ? r % K.n : r * K.s % K.n) : r % K.n;
      if (y === 0n) return { x: x, e: e, y: y, sol: 0n, sag: -1n, ok: false };
      var sol = us(y, 2n, K.n), sag = e === 0n ? x % K.n : x * K.v % K.n;
      return { x: x, e: e, y: y, sol: sol, sag: sag, ok: sol === sag };
    }
    var ust = yap('div', 'sim-ust');
    ust.appendChild(secim([['d', M.durust], ['h', M.hile]], 'd', function (k) { durust = k === 'd'; }));
    var birTus = dugme(M.bir, '', function () { birTur(); }), yirmiTus = dugme(M.yirmi, 'ana-tus', function () { yirmi(); });
    ust.appendChild(birTus); ust.appendChild(yirmiTus);
    ust.appendChild(dugme(M.yeni, '', function () { K = anahtar(512); vTers = tersi(K.v, K.n); acik(); kayitKur(); saglamListe.textContent = ''; tekP.textContent = ''; }));
    kutu.appendChild(ust);
    var anahtarDl = yap('dl', 'adimlar'); kutu.appendChild(anahtarDl);
    function satir(dl, a, b) { var k = yap('div'); k.appendChild(yap('dt', '', a)); k.appendChild(yap('dd', '', b)); dl.appendChild(k); }
    function acik() {
      anahtarDl.textContent = '';
      satir(anahtarDl, M.n, kisalt(K.n) + '  (' + K.n.toString().length + ' ' + M.basamak + ')');
      satir(anahtarDl, M.v, kisalt(K.v));
      anahtarDl.appendChild(yap('p', 'sim-not', M.gizli));
    }
    acik();
    var izgara = yap('div', 'turlar'); for (var i = 0; i < 20; i++) izgara.appendChild(yap('i')); kutu.appendChild(izgara);
    var adimDl = yap('dl', 'adimlar'); kutu.appendChild(adimDl);
    var sonuc = yap('p', 'sonuc'); sonuc.setAttribute('aria-live', 'polite'); kutu.appendChild(sonuc);
    kutu.appendChild(yap('p', 'sim-not', M.sans));
    kutu.appendChild(yap('p', 'sim-not', M.kaynak));
    function yaz(t) {
      adimDl.textContent = '';
      satir(adimDl, M.adim[0], 'x = r² mod n = ' + kisalt(t.x));
      satir(adimDl, M.adim[1], 'e = ' + t.e);
      satir(adimDl, M.adim[2], (t.e === 0n ? 'y = r = ' : 'y = r × s mod n = ') + kisalt(t.y));
      satir(adimDl, M.adim[3], 'y² mod n = ' + kisalt(t.sol) + (t.ok ? '  ' + M.esit + '  ' : '  ' + M.degil + '  ') + (t.e === 0n ? 'x' : 'x × v mod n') + ' = ' + kisalt(t.sag));
    }
    function temizle() { izgara.querySelectorAll('i').forEach(function (c) { c.className = ''; }); }
    function birTur() {
      if (calisiyor) return;
      temizle(); var t = tur(); yaz(t);
      izgara.firstChild.className = t.ok ? 'gecti' : 'kaldi';
      sonuc.className = 'sonuc ' + (t.ok ? 'iyi' : 'kotu'); sonuc.textContent = M.tur(t.ok);
    }
    function yirmi() {
      if (calisiyor) return;
      calisiyor = true; birTus.disabled = yirmiTus.disabled = true; temizle(); sonuc.textContent = ''; sonuc.className = 'sonuc';
      var hucre = izgara.querySelectorAll('i'), ilkHata = 0, k = 0;
      function adim() {
        var t = tur(); yaz(t); hucre[k].className = t.ok ? 'gecti' : 'kaldi';
        if (!t.ok && !ilkHata) ilkHata = k + 1;
        k++;
        if (k < 20) { if (az.matches) adim(); else zaman.push(setTimeout(adim, 90)); return; }
        calisiyor = false; birTus.disabled = yirmiTus.disabled = false;
        sonuc.className = 'sonuc ' + (ilkHata ? 'kotu' : 'iyi'); sonuc.textContent = ilkHata ? M.red(ilkHata) : M.kabul;
      }
      adim();
    }

    // Sağlamlık: analysis.py'deki test_soundness ve _single_round_cheat, DishonestProver (her zaman y = r) ile
    function hileTuru() {
      var r = altinda(K.n - 2n) + 2n, x = us(r, 2n, K.n), e = altinda(2n), y = r % K.n;
      return y !== 0n && us(y, 2n, K.n) === (e === 0n ? x % K.n : x * K.v % K.n);
    }
    kutu.appendChild(yap('h3', 'gecis-bas', M.saglam));
    kutu.appendChild(yap('p', 'sim-not', M.saglamNot));
    var saglamTus = dugme(M.saglamTus, '', saglamlik); kutu.appendChild(saglamTus);
    var tekP = yap('p', 'sonuc'), saglamListe = yap('ul', 'gecisler saglam'); saglamListe.setAttribute('aria-live', 'polite');
    kutu.appendChild(tekP); kutu.appendChild(saglamListe);
    function saglamlik() {
      saglamTus.disabled = true; saglamTus.textContent = M.calis; saglamListe.textContent = ''; tekP.textContent = '';
      var k = 0; for (var i = 0; i < 10000; i++) if (hileTuru()) k++;
      tekP.textContent = M.tek(k);
      var t = 1;
      function sonraki() {
        var gecen = 0;
        for (var a = 0; a < 1000; a++) { var hepsi = true; for (var j = 0; j < t && hepsi; j++) hepsi = hileTuru(); if (hepsi) gecen++; }   // ilk yanlışta ret, all_passed ile aynı sonuç
        var li = yap('li'), bek = 1000 * Math.pow(.5, t);
        li.appendChild(yap('span', 'ad', M.turAd(t))); li.appendChild(yap('span', 'deger', M.kandirdi(gecen, bek)));
        var cubuk = yap('i'); cubuk.style.setProperty('--o', Math.min(1, gecen / 500)); li.appendChild(cubuk);
        saglamListe.appendChild(li);
        if (++t <= 10) zaman.push(setTimeout(sonraki, az.matches ? 0 : 60));
        else { saglamTus.disabled = false; saglamTus.textContent = M.saglamTus; }
      }
      zaman.push(setTimeout(sonraki, 0));
    }

    // Sıfır bilgi: gerçek kanıtlayanın ve simulator.py'deki ZKSimulator'ın kayıtları
    function gercekKayit() { var r = altinda(K.n - 2n) + 2n, e = altinda(2n); return { x: us(r, 2n, K.n), e: e, y: e === 0n ? r % K.n : r * K.s % K.n, gercek: true }; }
    function sahteKayit() { var e = altinda(2n), y = altinda(K.n - 2n) + 2n, y2 = us(y, 2n, K.n); return { x: e === 0n ? y2 : y2 * vTers % K.n, e: e, y: y, gercek: false }; }
    function gecer(k) { return us(k.y, 2n, K.n) === (k.e === 0n ? k.x % K.n : k.x * K.v % K.n); }
    kutu.appendChild(yap('h3', 'gecis-bas', M.sifir));
    kutu.appendChild(yap('p', 'sim-not', M.sifirNot));
    var kayitKap = yap('div', 'kayitlar'), zSonuc = yap('p', 'sonuc'); zSonuc.setAttribute('aria-live', 'polite');
    var zUst = yap('div', 'sim-ust'), denetleTus = dugme(M.denetle, 'ana-tus', denetle);
    zUst.appendChild(denetleTus); zUst.appendChild(dugme(M.yeniK, '', kayitKur));
    kutu.appendChild(kayitKap); kutu.appendChild(zUst); kutu.appendChild(zSonuc);
    var kayitlar = [];
    function kayitKur() {
      kayitlar = [gercekKayit(), gercekKayit(), gercekKayit(), sahteKayit(), sahteKayit(), sahteKayit()];
      for (var i = kayitlar.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = kayitlar[i]; kayitlar[i] = kayitlar[j]; kayitlar[j] = t; }
      kayitKap.textContent = ''; zSonuc.textContent = ''; zSonuc.className = 'sonuc'; denetleTus.disabled = false;
      kayitlar.forEach(function (k) {
        var l = yap('label'), kutucuk = yap('input'); kutucuk.type = 'checkbox';
        var deger = yap('span', 'kayit-deger'); ['x = ' + kisalt(k.x), 'e = ' + k.e, 'y = ' + kisalt(k.y)].forEach(function (x) { deger.appendChild(yap('span', '', x)); });
        l.appendChild(kutucuk); l.appendChild(deger); l.appendChild(yap('span', 'tur'));
        k.l = l; k.kutu = kutucuk; kayitKap.appendChild(l);
      });
    }
    function denetle() {
      var bildi = 0, gecen = 0;
      kayitlar.forEach(function (k) {
        var dogru = k.kutu.checked === k.gercek; if (dogru) bildi++; if (gecer(k)) gecen++;
        var tur = k.l.querySelector('.tur'); tur.className = 'tur ' + (dogru ? 'dogru' : 'yanlis'); tur.textContent = k.gercek ? M.gercek : M.sahte;
        k.kutu.disabled = true;
      });
      denetleTus.disabled = true;
      zSonuc.textContent = M.sonucZ(bildi, gecen);
    }
    kayitKur();
    return function () { zaman.forEach(clearTimeout); };
  }

  /* ================= Kızılötesi: video_processor.py'deki puan, eşik ve ısı haritası ================= */
  function kizilotesi(kutu, d, durum) {
    var M = {
      en: { olay: [['gezin', 'Someone loiters'], ['gec', 'Someone trespasses'], ['canta', 'Someone leaves a bag']], sifirla: 'Reset',
        kare: 'Thermal frame', geri: 'What the model expects', hata: 'Error heatmap',
        normal: function (p) { return 'Score ' + p + '%. Normal: the 3D CNN stays idle.'; },
        anormal: function (p) { return 'Score ' + p + '%. Above the threshold: this clip goes to the 3D CNN for a label.'; },
        not: 'The frames are drawn in the browser and a simple motion model stands in for the trained autoencoder, whose weights are not public. The score, the 0.012 threshold and the heatmap follow video_processor.py: mean squared error over the clip, scaled so that the threshold reads 50%, then blurred, coloured and blended where it is strong.',
        esik: 'threshold' },
      tr: { olay: [['gezin', 'Biri oyalansın'], ['gec', 'Biri yasak alana girsin'], ['canta', 'Biri çanta bıraksın']], sifirla: 'Baştan al',
        kare: 'Termal kare', geri: 'Modelin beklediği', hata: 'Hata ısı haritası',
        normal: function (p) { return 'Puan %' + p + '. Normal: 3B CNN çalışmıyor.'; },
        anormal: function (p) { return 'Puan %' + p + '. Eşiğin üstünde: bu klip etiket için 3B CNN\'e gider.'; },
        not: 'Kareler tarayıcıda çiziliyor; eğitilmiş otokodlayıcının yerine basit bir hareket modeli duruyor, ağırlıklar açık değil. Puan, 0,012 eşiği ve ısı haritası video_processor.py\'yi izler: klip boyunca ortalama kare hata, eşik %50 okunacak şekilde ölçeklenir, sonra güçlü olduğu yerde bulanıklaştırılıp renklendirilerek karıştırılır.',
        esik: 'eşik' }
    }[d];
    var W = 128, H = 96, N = W * H, ESIK = 0.012, KLIP = 8;
    var arka = new Float32Array(N);
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
      var t = 0.2 + 0.07 * (y / H);
      if (y < 30) t = 0.15 + 0.02 * Math.sin(x * 0.3);                       // duvar
      if (y >= 6 && y < 28 && x > 92 && x < 112) t = 0.3;                    // kapı: yasak alan
      if (y > 12 && y < 20 && x > 18 && x < 46) t = 0.52;                    // kalorifer
      arka[y * W + x] = t;
    }
    function yeniKisi(i) { return { x: i ? 120 : 10, y: i ? 60 : 75, vx: i ? -15 : 13, vy: 0, yon: 1, olay: null, s: 0 }; }
    var kisiler, canta, gecmis, klip, sn, puan, simdiki = 0;
    function sifirla() { kisiler = [yeniKisi(0), yeniKisi(1)]; canta = null; gecmis = []; klip = []; sn = 0; puan = 0; }
    sifirla();
    function damga(dizi, cx, cy, rx, ry, sicak) {
      var x0 = Math.max(0, Math.floor(cx - rx - 2)), x1 = Math.min(W - 1, Math.ceil(cx + rx + 2));
      var y0 = Math.max(0, Math.floor(cy - ry - 2)), y1 = Math.min(H - 1, Math.ceil(cy + ry + 2));
      for (var y = y0; y <= y1; y++) for (var x = x0; x <= x1; x++) {
        var q = ((x - cx) / rx) * ((x - cx) / rx) + ((y - cy) / ry) * ((y - cy) / ry);
        var a = Math.max(0, Math.min(1, (1.25 - q) * 2));
        if (a > 0) { var i = y * W + x; dizi[i] += (sicak - dizi[i]) * a; }
      }
    }
    function kisiCiz(dizi, k, bacak) {
      damga(dizi, k.x, k.y - 16, 4, 4.5, 0.9);
      damga(dizi, k.x, k.y, 5.5, 11.2, 0.82);
      damga(dizi, k.x - 2.5, k.y + 14 + bacak, 2, 5, 0.74);
      damga(dizi, k.x + 2.5, k.y + 14 - bacak, 2, 5, 0.74);
    }
    function sar(x) { return x > W + 12 ? -12 : x < -12 ? W + 12 : x; }
    function ilerle(dt) {
      sn += dt;
      kisiler.forEach(function (k, i) {
        k.bx = sar((k.bx == null ? k.x : k.bx) + k.vx * dt);   // modelin beklediği: kişi şeridinde aynı hızla yürümeyi sürdürür
        if (k.olay === 'gezin') {
          k.s += dt; k.x += Math.sin(k.s * 1.4) * 9 * dt; k.y += Math.cos(k.s * .9) * 3 * dt;
          if (k.s > 7) { k.olay = null; k.y = k.y0; }
        } else if (k.olay === 'gec') {
          k.s += dt; k.y -= 11 * dt; k.x += (102 - k.x) * Math.min(1, dt * .8);
          if (k.y < 30) { k.olay = 'icerde'; k.s = 0; }
        } else if (k.olay === 'icerde') {
          k.s += dt; if (k.s > 3) { Object.assign(k, yeniKisi(i)); }
        } else if (k.olay === 'egil') {
          k.s += dt;
          if (k.s > 1.2 && !canta) canta = { x: k.x, y: k.y + 12, s: 0 };
          if (k.s > 2.6) k.olay = null;
        } else {
          k.x = sar(k.x + k.vx * dt);
          if (k.olay === 'birak' && Math.abs(k.x - 64) < 2) { k.olay = 'egil'; k.s = 0; k.y0 = k.y; }
        }
        if (!k.olay || k.olay === 'birak') k.bx = k.x;
      });
      if (canta) { canta.s += dt; if (canta.s > 12) canta = null; }
    }
    var kare = new Float32Array(N), bekle = new Float32Array(N), hata = new Float32Array(N);
    function uret() {
      kare.set(arka); bekle.set(arka);
      kisiler.forEach(function (k) {
        var bacak = Math.sin(sn * 7 + k.x * .1) * 2;
        var duran = k.olay === 'gezin' || k.olay === 'icerde' || k.olay === 'egil';
        kisiCiz(kare, k.olay === 'egil' ? { x: k.x, y: k.y + 3 } : k, duran ? 0 : bacak);
        kisiCiz(bekle, { x: k.bx, y: k.olay && k.olay !== 'birak' ? k.y0 : k.y }, bacak);
      });
      if (canta) damga(kare, canta.x, canta.y, 4, 2.6, 0.46);
      for (var i = 0; i < N; i++) {
        var u = 1 - Math.random(), v = Math.random();
        kare[i] += 0.012 * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
        var e = kare[i] - bekle[i]; hata[i] = e * e;
      }
      klip.push(hata.slice()); if (klip.length > KLIP) klip.shift();
      var top = 0, harita = new Float32Array(N);
      klip.forEach(function (h) { for (var i = 0; i < N; i++) harita[i] += h[i] / klip.length; });
      for (var j = 0; j < N; j++) top += harita[j];
      var mse = top / N; puan = Math.min(mse / (ESIK * 2), 1);
      gecmis.push(puan); if (gecmis.length > 240) gecmis.shift();
      return harita;
    }
    function bulanik(a) {
      var c = new Float32Array(N), b = new Float32Array(N), K = [1, 4, 6, 4, 1], R = 2;
      for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) { var s = 0, w = 0; for (var k = -R; k <= R; k++) { var xx = x + k; if (xx < 0 || xx >= W) continue; s += a[y * W + xx] * K[k + R]; w += K[k + R]; } c[y * W + x] = s / w; }
      for (y = 0; y < H; y++) for (x = 0; x < W; x++) { s = 0; w = 0; for (k = -R; k <= R; k++) { var yy = y + k; if (yy < 0 || yy >= H) continue; s += c[yy * W + x] * K[k + R]; w += K[k + R]; } b[y * W + x] = s / w; }
      return b;
    }
    function jet(v) { return [Math.max(0, Math.min(1, 1.5 - Math.abs(4 * v - 3))), Math.max(0, Math.min(1, 1.5 - Math.abs(4 * v - 2))), Math.max(0, Math.min(1, 1.5 - Math.abs(4 * v - 1)))]; }

    var ust = yap('div', 'sim-ust');
    M.olay.forEach(function (o) {
      ust.appendChild(dugme(o[1], '', function () {
        var k = kisiler.find(function (x) { return !x.olay; }); if (!k) return;
        if (o[0] === 'canta') { k.olay = 'birak'; return; }
        k.olay = o[0]; k.s = 0; k.y0 = k.y;
      }));
    });
    ust.appendChild(dugme(M.sifirla, '', sifirla));
    kutu.appendChild(ust);
    var ir = yap('div', 'ir'), tuvaller = [M.kare, M.geri, M.hata].map(function (ad) {
      var f = yap('figure'), c = yap('canvas'); c.width = W; c.height = H; c.setAttribute('aria-hidden', 'true');
      f.appendChild(c); f.appendChild(yap('figcaption', '', ad)); ir.appendChild(f); return c;
    });
    kutu.appendChild(ir);
    var cizgi = yap('canvas', 'ir-cizgi'); cizgi.setAttribute('aria-hidden', 'true'); kutu.appendChild(cizgi);
    var oran = Math.min(window.devicePixelRatio || 1, 2);   // çizgi tuvali gösterildiği boyutta çizilir, yazı bulanıklaşmaz
    cizgi.width = Math.max(320, Math.round(cizgi.getBoundingClientRect().width * oran)); cizgi.height = Math.round(cizgi.width / 8);
    var durumP = yap('p', 'sonuc'); durumP.setAttribute('aria-live', 'polite'); kutu.appendChild(durumP);
    kutu.appendChild(yap('p', 'sim-not', M.not));
    var ctx = tuvaller.map(function (c) { return c.getContext('2d'); }), resim = tuvaller.map(function () { return new ImageData(W, H); });
    function gri(img, a) { for (var i = 0; i < N; i++) { var g = Math.max(0, Math.min(255, a[i] * 255)); img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = g; img.data[i * 4 + 3] = 255; } }
    var sonDurum = null;
    function goster(harita) {
      gri(resim[0], kare); gri(resim[1], bekle);
      var b = bulanik(harita), enCok = 0;
      for (var i = 0; i < N; i++) if (b[i] > enCok) enCok = b[i];
      enCok = Math.max(enCok, ESIK * 1.5);   // gürültü tek başına haritayı boyamasın
      var r = resim[2].data;
      for (i = 0; i < N; i++) {
        var g = Math.max(0, Math.min(1, kare[i])) * 255, n = Math.min(1, b[i] / enCok), al = Math.max(0, Math.min(1, (n - .2) / .8)) * .65, j = jet(n);
        r[i * 4] = g * (1 - al) + j[0] * 255 * al; r[i * 4 + 1] = g * (1 - al) + j[1] * 255 * al; r[i * 4 + 2] = g * (1 - al) + j[2] * 255 * al; r[i * 4 + 3] = 255;
      }
      ctx.forEach(function (c, k) { c.putImageData(resim[k], 0, 0); });
      var c2 = cizgi.getContext('2d'), w = cizgi.width, h = cizgi.height;
      c2.clearRect(0, 0, w, h);
      c2.strokeStyle = 'rgba(11,21,38,.45)'; c2.setLineDash([5 * oran, 5 * oran]); c2.lineWidth = 1.5 * oran;
      c2.beginPath(); c2.moveTo(0, h * .5); c2.lineTo(w, h * .5); c2.stroke(); c2.setLineDash([]);
      c2.fillStyle = 'rgba(11,21,38,.8)'; c2.font = (13 * oran) + 'px system-ui, sans-serif'; c2.fillText(M.esik, 0, h * .5 - 7 * oran);
      c2.strokeStyle = '#b3261e'; c2.lineWidth = 2.5 * oran; c2.beginPath();
      gecmis.forEach(function (p, k) { var x = w - (gecmis.length - 1 - k) * (w / 239), y = h - 4 - p * (h - 8); if (k) c2.lineTo(x, y); else c2.moveTo(x, y); });
      c2.stroke();
      var yuzde = Math.round(puan * 100), anormal = puan >= .5;
      durumP.className = 'sonuc ' + (anormal ? 'kotu' : 'iyi');
      durumP.textContent = anormal ? M.anormal(yuzde) : M.normal(yuzde);
      if (anormal !== sonDurum) { sonDurum = anormal; durumP.setAttribute('aria-live', 'polite'); }
    }
    var kareNo = 0, onceki = 0, birikim = 0, ADIM = 1 / 15;
    function dongu(t) {
      kareNo = requestAnimationFrame(dongu);
      if (!durum.gorunur) { onceki = 0; return; }
      birikim += onceki ? Math.min((t - onceki) / 1000, .2) : 0; onceki = t;
      var son = null;
      while (birikim >= ADIM) { birikim -= ADIM; ilerle(ADIM); son = uret(); }
      if (son) goster(son);
    }
    if (az.matches) { for (var s = 0; s < 20; s++) { ilerle(ADIM); var hm = uret(); } goster(hm); }
    else kareNo = requestAnimationFrame(dongu);

    // 3B CNN'in kayıtlı test sonucu: cnn_multilabel_final_model/confusion_matrix.png; satır gerçek etiket, sütun tahmin
    var SINIF = { en: ['Normal', 'Trespassing', 'Loitering', 'Left object'], tr: ['Normal', 'İzinsiz giriş', 'Oyalanma', 'Bırakılan eşya'] }[d];
    var MAT = [[77, 1, 0, 0], [0, 306, 10, 13], [6, 5, 108, 42], [2, 0, 3, 76]];
    var MM = {
      en: { bas: 'How the 3D CNN labelled 649 test clips', eksen: 'Rows: the true label. Columns: the model\'s answer.', dogru: 'How often each kind was named right',
        not: 'The saved test result of cnn_multilabel_final_model, the 3D CNN the service loads. The project reports F1 0.8456 for it. Pick a cell.',
        hucre: function (n, k, a, b, p) { return 'Of the ' + n + ' clips labelled ' + a + ', the model ' + (a === b ? 'got ' + k + ' right' : 'called ' + k + ' ' + b) + ', ' + p + '%.'; },
        etiket: function (a, b, k) { return 'True label ' + a + ', model said ' + b + ': ' + k; }, yuzde: function (p) { return p + '%'; } },
      tr: { bas: '3B CNN 649 test klibini nasıl etiketledi', eksen: 'Satırlar: gerçek etiket. Sütunlar: modelin cevabı.', dogru: 'Her tür ne sıklıkla doğru bilindi',
        not: 'Servisin yüklediği 3B CNN, yani cnn_multilabel_final_model için kaydedilen test sonucu. Proje bu model için F1 değerini 0,8456 olarak veriyor. Bir hücre seçin.',
        hucre: function (n, k, a, b, p) { return 'Gerçek etiketi ' + a + ' olan ' + n + ' klipten ' + k + ' tanesi' + (a === b ? 'ni model doğru bildi' : 'ne model ' + b + ' dedi') + ', %' + p + '.'; },
        etiket: function (a, b, k) { return 'Gerçek etiket ' + a + ', model ' + b + ' dedi: ' + k; }, yuzde: function (p) { return '%' + p; } }
    }[d];
    var kucuk = function (x) { return x.toLocaleLowerCase(d); }, bir = function (x) { return x.toLocaleString(d === 'tr' ? 'tr-TR' : 'en-GB', { minimumFractionDigits: 1, maximumFractionDigits: 1 }); };
    kutu.appendChild(yap('h3', 'gecis-bas', MM.bas)); kutu.appendChild(yap('p', 'sim-not', MM.not));
    var matris = yap('div', 'matris'), sol = yap('div'), sag = yap('div'), tablo = yap('table'), bas = yap('tr'), govde = yap('tbody');
    bas.appendChild(yap('td'));
    SINIF.forEach(function (s) { var th = yap('th', '', s); th.scope = 'col'; bas.appendChild(th); });
    var thead = yap('thead'); thead.appendChild(bas); tablo.appendChild(thead); tablo.appendChild(govde);
    var yazi = yap('p', 'matris-yazi'); yazi.setAttribute('aria-live', 'polite');
    var hucreler = [];
    MAT.forEach(function (satir, i) {
      var tr = yap('tr'), th = yap('th', '', SINIF[i]), n = satir.reduce(function (a, b) { return a + b; }, 0);
      th.scope = 'row'; tr.appendChild(th);
      satir.forEach(function (k, j) {
        var td = yap('td'), b = yap('button', k / n > .45 ? 'koyu' : '', String(k));   // .tus değil: genel düğme stili matrisi ezmesin
        b.type = 'button'; b.addEventListener('click', function () { sec(i, j); });
        b.style.setProperty('--o', (.06 + .94 * k / n).toFixed(3));
        b.setAttribute('aria-label', MM.etiket(kucuk(SINIF[i]), kucuk(SINIF[j]), k));
        td.appendChild(b); tr.appendChild(td); hucreler.push(b);
      });
      govde.appendChild(tr);
    });
    function sec(i, j) {
      hucreler.forEach(function (b, x) { b.setAttribute('aria-pressed', String(x === i * 4 + j)); });
      var n = MAT[i].reduce(function (a, b) { return a + b; }, 0);
      yazi.textContent = MM.hucre(n, MAT[i][j], kucuk(SINIF[i]), kucuk(SINIF[j]), bir(100 * MAT[i][j] / n));
    }
    sol.appendChild(yap('p', 'eksen', MM.eksen)); sol.appendChild(tablo);
    sag.appendChild(yazi); sag.appendChild(yap('h4', 'gecis-bas', MM.dogru));
    var isabet = yap('ul', 'gecisler isabet');
    MAT.forEach(function (satir, i) {
      var n = satir.reduce(function (a, b) { return a + b; }, 0), li = yap('li'), cubuk = yap('i');
      li.appendChild(yap('span', 'ad', SINIF[i])); li.appendChild(yap('span', 'deger', MM.yuzde(bir(100 * satir[i] / n))));
      cubuk.style.setProperty('--o', (satir[i] / n).toFixed(3)); li.appendChild(cubuk); isabet.appendChild(li);
    });
    sag.appendChild(isabet); matris.appendChild(sol); matris.appendChild(sag); kutu.appendChild(matris);
    sec(2, 3);
    return function () { cancelAnimationFrame(kareNo); };
  }

  /* ================= DocFiller: matching.py ve workbook.normalise'ın taşıması ================= */
  var KATLA = { '\u0131': 'i', '\u0130': 'i', '\u00df': 'ss', '\u00f8': 'o', '\u0111': 'd', '\u0142': 'l' };
  var NOKTALAMA = /[\s:：*.\-_/\\()[\]]+/g;
  var DURAK = { the: 1, of: 1, a: 1, an: 1, no: 1, nr: 1, num: 1, number: 1, name: 1, date: 1, value: 1 };
  function normalise(t) {
    var k = Array.from(t).map(function (c) { return KATLA[c] || c; }).join('');
    return k.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(NOKTALAMA, ' ').trim();
  }
  function humanise(p) { return normalise(p.replace(/_/g, ' ')); }
  function tokens(t) {
    var w = {}, m = {}, varM = false;
    t.split(/\s+/).forEach(function (x) { if (x) { w[x] = 1; if (!DURAK[x]) { m[x] = 1; varM = true; } } });
    return varM ? m : w;
  }
  /* difflib.SequenceMatcher(None, a, b).ratio(); 200 karakterden kısa metinlerde "autojunk" devreye girmez */
  function oran(a, b) {
    var b2j = {};
    for (var j = 0; j < b.length; j++) (b2j[b[j]] = b2j[b[j]] || []).push(j);
    function enUzun(alo, ahi, blo, bhi) {
      var bi = alo, bj = blo, bs = 0, j2len = {};
      for (var i = alo; i < ahi; i++) {
        var yeni = {}, js = b2j[a[i]] || [];
        for (var k = 0; k < js.length; k++) {
          var jj = js[k]; if (jj < blo) continue; if (jj >= bhi) break;
          var n = (j2len[jj - 1] || 0) + 1; yeni[jj] = n;
          if (n > bs) { bi = i - n + 1; bj = jj - n + 1; bs = n; }
        }
        j2len = yeni;
      }
      return [bi, bj, bs];
    }
    var kuyruk = [[0, a.length, 0, b.length]], top = 0;
    while (kuyruk.length) {
      var q = kuyruk.pop(), x = enUzun(q[0], q[1], q[2], q[3]);
      if (x[2]) {
        top += x[2];
        if (q[0] < x[0] && q[2] < x[1]) kuyruk.push([q[0], x[0], q[2], x[1]]);
        if (x[0] + x[2] < q[1] && x[1] + x[2] < q[3]) kuyruk.push([x[0] + x[2], q[1], x[1] + x[2], q[3]]);
      }
    }
    var t = a.length + b.length;
    return t ? 2 * top / t : 1;
  }
  function score(placeholder, label) {
    var left = humanise(placeholder), right = normalise(label);
    if (!left || !right) return 0;
    if (left === right) return 1;
    var lt = tokens(left), rt = tokens(right), containment = 0, overlap = 0;
    if (right.indexOf(left) >= 0 || left.indexOf(right) >= 0) {
      var kisa = Math.min(left.length, right.length), uzun = Math.max(left.length, right.length);
      containment = 0.70 + 0.25 * (kisa / uzun);
    }
    var ortak = 0, birlesim = Object.assign({}, lt, rt);
    for (var w in lt) if (rt[w]) ortak++;
    if (ortak) overlap = 0.55 + 0.40 * (ortak / Object.keys(birlesim).length);
    var fuzzy = oran(left, right) * 0.85;
    return +Math.min(1, Math.max(containment, overlap, fuzzy)).toFixed(4);   // Python round() gibi: ikili değerin kendisinden yuvarlar
  }

  function eslestir(kutu, d) {
    var ESIK = 0.62;
    var V = {
      en: { baslik: 'Captions in the spreadsheet', sablon: 'The template, filled', belge: 'Order Confirmation',
        bos: 'left empty, map it by hand', oto: 'match', eniyi: 'best', not: 'This is the matcher from matching.py running in your browser. A caption is used only at 0.62 or above; anything weaker is left for a person to map. Edit a caption, for example change "Item" to "Product", and watch the scores.',
        alan: [['order_number', 'Order number', 'Order No.:', 'ORD-2026-0184'], ['issue_date', 'Issue date', 'Date of issue', '04.03.2026'],
          ['customer_name', 'Customer', 'CUSTOMER', 'Northwind Trading Ltd.'], ['customer_address', 'Address', 'Customer address', 'Harbour Road, Bristol'],
          ['contact_person', 'Contact person', 'Contact', 'Alex Morgan'], ['product', 'Product', 'Item', 'Industrial Drying Unit'],
          ['quantity', 'Quantity', 'Qty', '12'], ['unit_price', 'Unit price', 'Price per unit', '1,450.50'],
          ['total_amount', 'Total amount', 'Total (EUR)', '17,406.00'], ['delivery_term', 'Delivery term', 'Delivery terms', 'Ex Works']] },
      tr: { baslik: 'Tablodaki başlıklar', sablon: 'Şablon, doldurulmuş hâli', belge: 'Sipariş Onayı',
        bos: 'boş kaldı, elle eşleştirilecek', oto: 'eşleşme', eniyi: 'en iyi', not: 'Bu, matching.py\'deki eşleştiricinin tarayıcıda çalışan hâli. Bir başlık ancak 0,62 ve üstünde kullanılır; daha zayıf olanlar bir kişinin eşleştirmesine bırakılır. Bir başlığı değiştirin, örneğin "Mal / Hizmet" yerine "Ürün" yazın ve puanlara bakın.',
        alan: [['siparis_no', 'Sipariş no', 'SİPARİŞ NO:', 'SP-2026-0184'], ['duzenleme_tarihi', 'Düzenleme tarihi', 'Düzenlenme Tarihi', '04.03.2026'],
          ['musteri_adi', 'Müşteri', 'Müşteri Adı', 'Poyraz Ticaret Ltd. Şti.'], ['musteri_adresi', 'Adres', 'Adres', 'Liman Caddesi, İzmir'],
          ['yetkili_kisi', 'Yetkili kişi', 'Yetkili', 'Deniz Arslan'], ['urun', 'Ürün', 'Mal / Hizmet', 'Endüstriyel kurutma ünitesi'],
          ['miktar', 'Miktar', 'Adet', '12'], ['birim_fiyat', 'Birim fiyat', 'Birim Fiyatı', '1.450,50'],
          ['toplam_tutar', 'Toplam tutar', 'Toplam (TL)', '17.406,00'], ['teslim_sekli', 'Teslim şekli', 'Teslim Şekli', 'Fabrika teslim']] }
    }[d];
    var kap = yap('div', 'eslestir'), sol = yap('div'), sag = yap('div');
    sol.appendChild(yap('h3', '', V.baslik)); sag.appendChild(yap('h3', '', V.sablon));
    var basliklar = yap('div', 'basliklar'), girdiler = [];
    V.alan.forEach(function (a) {
      var l = yap('label'), g = yap('input'); g.value = a[2]; g.setAttribute('aria-label', a[3]); g.spellcheck = false;
      g.addEventListener('input', hesapla);
      l.appendChild(g); l.appendChild(yap('span', '', a[3])); basliklar.appendChild(l); girdiler.push(g);
    });
    sol.appendChild(basliklar);
    var belge = yap('div', 'belge'); belge.appendChild(yap('h4', '', V.belge));
    var tablo = yap('table'), satirlar = V.alan.map(function (a) {
      var tr = yap('tr'), ad = yap('td', '', a[1]), deger = yap('td'); tr.appendChild(ad); tr.appendChild(deger); tablo.appendChild(tr); return deger;
    });
    belge.appendChild(tablo); sag.appendChild(belge);
    kap.appendChild(sol); kap.appendChild(sag); kutu.appendChild(kap);
    kutu.appendChild(yap('p', 'sim-not', V.not));
    function hesapla() {
      V.alan.forEach(function (a, i) {
        var en = -1, enPuan = 0;
        girdiler.forEach(function (g, j) { var p = score(a[0], g.value); if (p > enPuan) { enPuan = p; en = j; } });
        var td = satirlar[i]; td.textContent = '';
        var kabul = en >= 0 && enPuan >= ESIK, puan = yap('span', 'puan', (kabul ? V.oto : V.eniyi) + ' ' + yuzde(Math.round(enPuan * 100), d));
        if (kabul) { td.appendChild(puan); td.appendChild(document.createTextNode(V.alan[en][3])); }
        else { td.appendChild(puan); td.appendChild(yap('span', 'yer', '{{ ' + a[0] + ' }}')); td.appendChild(yap('div', 'bos', V.bos)); }
      });
    }
    hesapla();
  }

  /* ================= Land Change: analysis.py'deki compare(), uygulamanın kayıtlı sonuçları üzerinde ================= */
  var lcVeri = null;
  function karsilastir(kutu, d) {
    var M = {
      en: { yerler: [['istanbul-airport', 'Istanbul airport'], ['cairo', 'Cairo'], ['beijing', 'Beijing']],
        kat: [['foto', 'Photos'], ['ortu', 'Land cover'], ['degisim', 'Changes']],
        esik: function (e) { return 'Count a change only where the model is at least ' + e + '% sure on both dates'; },
        kaydir: 'Drag to compare the two summers', deg: 'Changed', yapi: 'Became built-up', hucre: 'Cells compared',
        gecis: 'Largest changes', bekle: 'Loading the saved results…', hata: 'The saved results could not be loaded.',
        sayilan: 'counted as a change', sayilmayan: 'not counted: below the confidence limit', ayni: 'no change', bulut: 'cloudy or missing',
        ipucu: 'Point at a cell to see what the model saw there.', ust: function (n, t) { return n + ' of ' + t; },
        grup: ['Agriculture', 'Natural vegetation', 'Built-up', 'Water'], bulutlu: 'Cloudy or missing',
        sinif: ['Annual crop', 'Forest', 'Herbaceous vegetation', 'Highway', 'Industrial', 'Pasture', 'Permanent crop', 'Residential', 'River', 'Sea and lake'],
        not: 'These are saved results of the deployed app: the Sentinel-2 images of both summers and the label the ResNet-18 gave each 640 m cell, with its confidence. The change rule is compare() from analysis.py running in your browser, so moving the limit gives the numbers the server would give. The confidences come rounded to whole percent. Contains modified Copernicus Sentinel data 2016 and 2025.' },
      tr: { yerler: [['istanbul-airport', 'İstanbul Havalimanı'], ['cairo', 'Kahire'], ['beijing', 'Pekin']],
        kat: [['foto', 'Görüntü'], ['ortu', 'Arazi örtüsü'], ['degisim', 'Değişim']],
        esik: function (e) { return 'Değişimi yalnızca modelin iki tarihte de en az %' + e + ' emin olduğu yerde say'; },
        kaydir: 'İki yazı karşılaştırmak için sürükleyin', deg: 'Değişen', yapi: 'Yapılaşmaya dönen', hucre: 'Karşılaştırılan hücre',
        gecis: 'En büyük değişimler', bekle: 'Kayıtlı sonuçlar yükleniyor…', hata: 'Kayıtlı sonuçlar yüklenemedi.',
        sayilan: 'değişim sayıldı', sayilmayan: 'sayılmadı: güven sınırın altında', ayni: 'değişim yok', bulut: 'bulutlu veya eksik',
        ipucu: 'Modelin orada ne gördüğüne bakmak için bir hücrenin üstüne gelin.', ust: function (n, t) { return n + ' / ' + t; },
        grup: ['Tarım', 'Doğal bitki örtüsü', 'Yapılaşma', 'Su'], bulutlu: 'Bulutlu veya eksik',
        sinif: ['Yıllık ekin', 'Orman', 'Otsu bitki örtüsü', 'Otoyol', 'Sanayi', 'Otlak', 'Kalıcı ekin', 'Yerleşim', 'Nehir', 'Deniz ve göl'],
        not: 'Bunlar yayındaki uygulamanın kayıtlı sonuçları: iki yazın Sentinel-2 görüntüleri ve ResNet-18\'in her 640 m hücreye verdiği etiket ile güveni. Değişim kuralı analysis.py\'deki compare(), tarayıcınızda çalışıyor; sınırı oynattığınızda sunucunun vereceği sayıları görürsünüz. Güvenler tam yüzdeye yuvarlanmış gelir. Değiştirilmiş Copernicus Sentinel verisi içerir (2016 ve 2025).' }
    }[d];
    var RENK = ['#e69f00', '#009e73', '#d55e00', '#0072b2'], DEGISEN = '#cc79a7';
    var yer = 'istanbul-airport', kip = 'foto', esik = 80, k = 50, Y = null, sonuc = null;

    var ust = yap('div', 'sim-ust');
    ust.appendChild(secim(M.yerler, yer, function (x) { yer = x; kur(); }));
    ust.appendChild(secim(M.kat, kip, function (x) { kip = x; ciz(); }));
    kutu.appendChild(ust);
    var ic = yap('div', 'kiyas-ic'), sol = yap('div'), sag = yap('div');
    var kiyas = yap('div', 'kiyas'), once = yap('img', 'once'), sonra = yap('img', 'sonra');
    once.alt = ''; sonra.alt = ''; once.decoding = sonra.decoding = 'async';
    var kat1 = yap('canvas', 'ortu'), kat2 = yap('canvas', 'ortu sonra');
    [kat1, kat2].forEach(function (c) { c.setAttribute('aria-hidden', 'true'); });
    var yil1 = yap('span', 'yil sol'), yil2 = yap('span', 'yil sag'), cizgi = yap('span', 'cizgi-k'), tut = yap('span', 'tutamac');
    tut.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6-6 6 6 6"/><path d="m15 6 6 6-6 6"/></svg>';
    var surgu = yap('input'); surgu.type = 'range'; surgu.min = 0; surgu.max = 100; surgu.value = k; surgu.setAttribute('aria-label', M.kaydir);
    [once, kat1, sonra, kat2, cizgi, tut, yil1, yil2, surgu].forEach(function (e) { kiyas.appendChild(e); });
    sol.appendChild(kiyas);
    var lejant = yap('p', 'kiyas-lejant'); sol.appendChild(lejant);
    var bilgi = yap('p', 'hucre-bilgi', M.ipucu); bilgi.setAttribute('aria-live', 'polite'); sol.appendChild(bilgi);
    var esikEt = yap('label', 'esik'), esikGir = yap('input'), esikYazi = yap('span');
    esikGir.type = 'range'; esikGir.min = 50; esikGir.max = 99; esikGir.value = esik;
    esikEt.appendChild(esikYazi); esikEt.appendChild(esikGir); sag.appendChild(esikEt);
    var sayilar = yap('dl', 'sayilar'), dd = {};
    [['deg', M.deg], ['yapi', M.yapi], ['hucre', M.hucre]].forEach(function (x) { var s = yap('div'); s.appendChild(yap('dt', '', x[1])); dd[x[0]] = s.appendChild(yap('dd', '', '…')); sayilar.appendChild(s); });
    sag.appendChild(sayilar);
    sag.appendChild(yap('h3', 'gecis-bas', M.gecis));
    var gecisler = yap('ol', 'gecisler'); sag.appendChild(gecisler);
    ic.appendChild(sol); ic.appendChild(sag); kutu.appendChild(ic);
    kutu.appendChild(yap('p', 'sim-not', M.not));

    function km(n) { return n.toLocaleString(d === 'tr' ? 'tr-TR' : 'en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' km²'; }
    // analysis.compare: iki tarihte de kullanılabilir, gruplar farklı, iki güven de eşiğin üstünde
    function compare() {
      var g1 = Y.g[0], g2 = Y.g[1], c1 = Y.c[0], c2 = Y.c[1], n = g1.length, ch = new Uint8Array(n), iki = 0, say = 0, yapi = 0, gec = {};
      for (var i = 0; i < n; i++) {
        if (g1[i] < 0 || g2[i] < 0) continue;
        iki++;
        if (g1[i] !== g2[i] && c1[i] >= esik && c2[i] >= esik) {
          ch[i] = 1; say++; if (g2[i] === 2) yapi++;
          var a = g1[i] + ',' + g2[i]; gec[a] = (gec[a] || 0) + 1;
        }
      }
      var liste = Object.keys(gec).map(function (a) { var p = a.split(','); return [+p[0], +p[1], gec[a]]; }).sort(function (x, y) { return y[2] - x[2]; });
      return { ch: ch, iki: iki, deg: say * Y.alan, yapi: yapi * Y.alan, gec: liste };
    }
    function boya(c, taraf) {
      var R = Y.satir, C = Y.sutun; c.width = C; c.height = R;
      var x = c.getContext('2d'); x.clearRect(0, 0, C, R);
      if (kip === 'foto') return;
      for (var i = 0; i < R * C; i++) {
        var g = Y.g[taraf][i];
        if (kip === 'ortu') x.fillStyle = g < 0 ? 'rgba(140,140,140,.75)' : RENK[g];
        else x.fillStyle = sonuc.ch[i] ? DEGISEN : 'rgba(0,0,0,.55)';
        x.fillRect(i % C, Math.floor(i / C), 1, 1);
      }
    }
    function ciz() {
      if (!Y) return;
      kiyas.dataset.kip = kip;
      boya(kat1, 0); boya(kat2, 1);
      lejant.textContent = '';
      var ogeler = kip === 'ortu' ? M.grup.map(function (g, i) { return [RENK[i], g]; }).concat([['#8c8c8c', M.bulutlu]]) : kip === 'degisim' ? [[DEGISEN, M.deg]] : [];
      ogeler.forEach(function (o) { var s = yap('span'), i = yap('i'); i.style.background = o[0]; s.appendChild(i); s.appendChild(document.createTextNode(o[1])); lejant.appendChild(s); });
    }
    function hesapla() {
      esikYazi.textContent = M.esik(esik);
      sonuc = compare();
      dd.deg.textContent = km(sonuc.deg); dd.yapi.textContent = km(sonuc.yapi); dd.hucre.textContent = M.ust(sayi(sonuc.iki, d), sayi(Y.g[0].length, d));
      gecisler.textContent = '';
      var en = sonuc.gec.length ? sonuc.gec[0][2] : 1;
      sonuc.gec.slice(0, 5).forEach(function (g) {
        var li = yap('li'), ad = yap('span', 'ad'), cubuk = yap('i'), deger = yap('span', 'deger', km(g[2] * Y.alan));
        ad.appendChild(yap('b', '', M.grup[g[0]])); ad.appendChild(document.createTextNode(' ' + (d === 'tr' ? 'yerine ' : 'to ')));
        ad.appendChild(yap('b', '', M.grup[g[1]]));
        cubuk.style.setProperty('--o', g[2] / en); cubuk.style.background = RENK[g[1]];
        li.appendChild(ad); li.appendChild(cubuk); li.appendChild(deger); gecisler.appendChild(li);
      });
      ciz();
    }
    function kaydir() { k = +surgu.value; kiyas.style.setProperty('--k', k + '%'); surgu.setAttribute('aria-valuetext', Y ? Y.yil[0] + ' ' + k + '%, ' + Y.yil[1] + ' ' + (100 - k) + '%' : k + '%'); }
    function kur() {
      Y = lcVeri[yer];
      once.src = yol('gorsel/lc/') + yer + '-' + Y.yil[0] + '.webp'; sonra.src = yol('gorsel/lc/') + yer + '-' + Y.yil[1] + '.webp';
      yil1.textContent = Y.yil[0]; yil2.textContent = Y.yil[1];
      bilgi.textContent = M.ipucu; kaydir(); hesapla();
    }
    function hucreAdi(taraf, i) {
      var g = Y.g[taraf][i];
      return g < 0 ? M.bulut : M.sinif[Y.k[taraf][i]] + ' (' + M.grup[g] + ', ' + yuzde(Math.round(Y.c[taraf][i]), d) + ')';
    }
    kiyas.addEventListener('pointermove', function (e) {
      if (!Y) return;
      var r = kiyas.getBoundingClientRect(), c = Math.floor((e.clientX - r.left) / r.width * Y.sutun), s = Math.floor((e.clientY - r.top) / r.height * Y.satir);
      if (c < 0 || s < 0 || c >= Y.sutun || s >= Y.satir) return;
      var i = s * Y.sutun + c, g1 = Y.g[0][i], g2 = Y.g[1][i];
      var durum = g1 < 0 || g2 < 0 ? M.bulut : g1 === g2 ? M.ayni : sonuc.ch[i] ? M.sayilan : M.sayilmayan;
      bilgi.textContent = Y.yil[0] + ': ' + hucreAdi(0, i) + '. ' + Y.yil[1] + ': ' + hucreAdi(1, i) + '. ' + durum.charAt(0).toUpperCase() + durum.slice(1) + '.';
    });
    surgu.addEventListener('input', kaydir);
    esikGir.addEventListener('input', function () { esik = +esikGir.value; hesapla(); });
    bilgi.textContent = M.bekle;
    if (lcVeri) kur();
    else fetch(yol('veri/lc.json')).then(function (r) { if (!r.ok) throw r.status; return r.json(); })
      .then(function (v) { lcVeri = v; if (kutu.isConnected) kur(); })
      .catch(function () { bilgi.textContent = M.hata; });
  }

  /* ================= git-from-scratch: minigit.py'deki hash_object, write_tree, commit ve explain_object ================= */
  var kodla = new TextEncoder();
  function birlestirB(parcalar) { var n = 0; parcalar.forEach(function (p) { n += p.length; }); var o = new Uint8Array(n), i = 0; parcalar.forEach(function (p) { o.set(p, i); i += p.length; }); return o; }
  function onaltili(b) { return Array.prototype.map.call(b, function (x) { return (x < 16 ? '0' : '') + x.toString(16); }).join(''); }
  function git(kutu, d) {
    var M = {
      en: { ad: 'File name', icerik: 'File content', calis: 'Executable file', yazar: 'Author', mesaj: 'Commit message',
        isle: 'Commit', gecmis: 'History', bos: 'No commits yet. Commit once, change the file and commit again: the second commit names the first as its parent.',
        hic: 'minigit: nothing to commit', nesne: [['blob', 'Blob, the file content'], ['tree', 'Tree, the folder'], ['commit', 'Commit, the snapshot']],
        yer: 'Stored at', bayt: 'bytes before zlib', tur: { meta: 'header', pad: 'separator', mode: 'mode', name: 'name', sha: 'SHA-1', text: 'content' },
        not: 'This is hash_object, write_tree and commit from minigit.py running in your browser, with SHA-1 from the Web Crypto API. Change one character and all three names change. Tick the executable box and only the tree and the commit change, because the file mode is stored in the tree. Git gives the same names to the same bytes.' },
      tr: { ad: 'Dosya adı', icerik: 'Dosya içeriği', calis: 'Çalıştırılabilir dosya', yazar: 'Yazar', mesaj: 'Commit mesajı',
        isle: 'Commit et', gecmis: 'Geçmiş', bos: 'Henüz commit yok. Bir kez commit edin, dosyayı değiştirip yeniden edin: ikinci commit birinciyi ebeveyni olarak anar.',
        hic: 'minigit: nothing to commit', nesne: [['blob', 'Blob, dosyanın içeriği'], ['tree', 'Tree, klasör'], ['commit', 'Commit, anlık görüntü']],
        yer: 'Kaydedildiği yer', bayt: 'bayt, zlib\'den önce', tur: { meta: 'başlık', pad: 'ayraç', mode: 'kip', name: 'ad', sha: 'SHA-1', text: 'içerik' },
        not: 'Bu, minigit.py\'deki hash_object, write_tree ve commit\'in tarayıcıda çalışan hâli; SHA-1\'i Web Crypto API hesaplıyor. Tek bir karakteri değiştirince üç adın üçü de değişir. Çalıştırılabilir kutusunu işaretleyince yalnızca tree ile commit değişir, çünkü dosya kipi tree\'de saklanır. Git aynı baytlara aynı adları verir.' }
    }[d];
    var RENK = { meta: 'f0', mode: 'f1', name: 'f2', sha: 'f3', text: 'f4', pad: 'f5' };
    var simdi = Math.floor(Date.now() / 1000), dk = -new Date().getTimezoneOffset();
    var damga = simdi + ' ' + (dk >= 0 ? '+' : '-') + String(Math.floor(Math.abs(dk) / 60)).padStart(2, '0') + String(Math.abs(dk) % 60).padStart(2, '0');
    var gecmis = [], surum = 0, son = null;

    var giris = yap('div', 'alanlar-gir'), sol = yap('div'), sag = yap('div');
    function alan(ust, etiket, el) { var l = yap('label', 'girdi'); l.appendChild(yap('span', '', etiket)); l.appendChild(el); ust.appendChild(l); return el; }
    var adG = yap('input'); adG.type = 'text'; adG.value = 'hello.txt'; adG.spellcheck = false;
    var icG = yap('textarea'); icG.rows = 4; icG.value = d === 'tr' ? 'merhaba git\n' : 'hello, git\n'; icG.spellcheck = false; icG.maxLength = 2000;
    alan(sol, M.ad, adG); alan(sol, M.icerik, icG);
    var calisL = yap('label', 'kutucuk'), calisG = yap('input'); calisG.type = 'checkbox'; calisL.appendChild(calisG); calisL.appendChild(document.createTextNode(M.calis)); sol.appendChild(calisL);
    var yazarG = yap('input'); yazarG.type = 'text'; yazarG.value = 'A U Thor <author@example.com>'; yazarG.spellcheck = false;
    var mesajG = yap('input'); mesajG.type = 'text'; mesajG.value = d === 'tr' ? 'İlk commit' : 'First commit';
    alan(sag, M.yazar, yazarG); alan(sag, M.mesaj, mesajG);
    var isleT = dugme(M.isle, 'ana-tus', isle); sag.appendChild(isleT);
    var durum = yap('p', 'sonuc'); durum.setAttribute('aria-live', 'polite'); sag.appendChild(durum);
    sag.appendChild(yap('h3', 'gecis-bas', M.gecmis)); var log = yap('ol', 'git-log'); sag.appendChild(log);
    giris.appendChild(sol); giris.appendChild(sag); kutu.appendChild(giris);
    var nesneler = M.nesne.map(function (n) {
      var b = yap('section', 'git-nesne'); b.appendChild(yap('h3', '', n[1]));
      var sha = yap('p', 'ozet-satir'), bayt = yap('div', 'baytlar'), alanlar = yap('dl', 'bayt-alanlar');
      b.appendChild(sha); b.appendChild(bayt); b.appendChild(alanlar); kutu.appendChild(b);
      return { sha: sha, bayt: bayt, alanlar: alanlar };
    });
    var lejant = yap('p', 'bayt-lejant');
    Object.keys(RENK).forEach(function (t) { var s = yap('span'), i = yap('i', 'baytlar-renk ' + RENK[t]); s.appendChild(i); s.appendChild(document.createTextNode(M.tur[t])); lejant.appendChild(s); });
    kutu.appendChild(lejant);
    kutu.appendChild(yap('p', 'sim-not', M.not));

    // hash_object: ad, '<tür> <boy>\0<içerik>' baytlarının SHA-1'idir
    function sakla(tur, veri) {
      var bas = kodla.encode(tur + ' ' + veri.length), tam = birlestirB([bas, new Uint8Array([0]), veri]);
      return crypto.subtle.digest('SHA-1', tam).then(function (h) { return { tur: tur, veri: veri, tam: tam, sha: onaltili(new Uint8Array(h)), basBoy: bas.length }; });
    }
    // explain_object: her baytın hangi alana ait olduğu
    function parcala(n) {
      var p = [[n.tur.length + 1, 'type', 'meta', n.tur], [n.basBoy - n.tur.length - 1, 'content size', 'meta', n.veri.length + ''], [1, 'NUL', 'pad', '0']];
      if (n.tur === 'tree') {
        var b = n.veri, i = 0;
        while (i < b.length) {
          var bosluk = b.indexOf(32, i), nul = b.indexOf(0, i);
          var kip = new TextDecoder().decode(b.slice(i, bosluk)), ad = new TextDecoder().decode(b.slice(bosluk + 1, nul));
          p.push([bosluk - i + 1, 'mode', 'mode', kip], [nul - bosluk, 'name', 'name', ad], [20, 'SHA-1 (raw, not hex)', 'sha', onaltili(b.slice(nul + 1, nul + 21))]);
          i = nul + 21;
        }
      } else if (n.tur === 'commit') {
        var metin = new TextDecoder().decode(n.veri), ayir = metin.indexOf('\n\n'), bas = metin.slice(0, ayir).split('\n');
        bas.forEach(function (satir) { var a = satir.split(' ')[0]; p.push([kodla.encode(satir).length + 1, a, a === 'tree' || a === 'parent' ? 'sha' : 'name', satir.slice(a.length + 1)]); });
        p.push([1, 'blank line', 'pad', '\\n'], [kodla.encode(metin.slice(ayir + 2)).length, 'message', 'text', metin.slice(ayir + 2).trim()]);
      } else p.push([n.veri.length, 'content', 'text', n.veri.length + ' bytes']);
      return p;
    }
    function goster(k, n) {
      var o = nesneler[k];
      o.sha.textContent = '';
      o.sha.appendChild(yap('b', '', 'SHA-1')); o.sha.appendChild(document.createTextNode(n.sha + '  '));
      o.sha.appendChild(yap('b', '', M.yer)); o.sha.appendChild(document.createTextNode('.git/objects/' + n.sha.slice(0, 2) + '/' + n.sha.slice(2) + '  (' + sayi(n.tam.length, d) + ' ' + M.bayt + ')'));
      o.bayt.textContent = ''; o.alanlar.textContent = '';
      var ofs = 0, SINIR = 192;
      parcala(n).forEach(function (s) {
        if (!s[0]) return;
        if (ofs < SINIR) {
          var sp = yap('span', RENK[s[2]], onaltili(n.tam.slice(ofs, Math.min(ofs + s[0], SINIR))).replace(/(..)/g, '$1 ').trim() + ' ');
          sp.title = s[1] + (s[3] ? ': ' + s[3] : ''); o.bayt.appendChild(sp);
        }
        var sat = yap('div'); sat.appendChild(yap('dt', RENK[s[2]], s[1])); sat.appendChild(yap('dd', '', s[3]));
        o.alanlar.appendChild(sat); ofs += s[0];
      });
      if (n.tam.length > SINIR) o.bayt.appendChild(yap('span', 'f5', '\u2026 +' + (n.tam.length - SINIR)));
    }
    function hesapla() {
      var s = ++surum, kip = calisG.checked ? '100755' : '100644', ad = adG.value.trim() || 'hello.txt';
      sakla('blob', kodla.encode(icG.value)).then(function (blob) {
        // write_tree: '<kip> <ad>\0' ve 20 baytlık ham SHA-1, adlara göre sıralı (burada tek dosya)
        var ham = new Uint8Array(blob.sha.match(/../g).map(function (h) { return parseInt(h, 16); }));
        return sakla('tree', birlestirB([kodla.encode(kip + ' ' + ad), new Uint8Array([0]), ham])).then(function (tree) {
          var ebeveyn = gecmis.length ? gecmis[gecmis.length - 1] : null, kim = yazarG.value.trim() || 'A U Thor <author@example.com>';
          var satirlar = ['tree ' + tree.sha].concat(ebeveyn ? ['parent ' + ebeveyn.sha] : [], ['author ' + kim + ' ' + damga, 'committer ' + kim + ' ' + damga, '', (mesajG.value.trim() || '-') + '\n']);
          return sakla('commit', kodla.encode(satirlar.join('\n'))).then(function (commit) {
            if (s !== surum) return;
            son = { blob: blob, tree: tree, commit: commit, mesaj: mesajG.value.trim() || '-' };
            goster(0, blob); goster(1, tree); goster(2, commit);
          });
        });
      });
    }
    function isle() {
      if (!son) return;
      var ebeveyn = gecmis.length ? gecmis[gecmis.length - 1] : null;
      if (ebeveyn && ebeveyn.tree === son.tree.sha) { durum.className = 'sonuc kotu'; durum.textContent = M.hic; return; }
      gecmis.push({ sha: son.commit.sha, tree: son.tree.sha, mesaj: son.mesaj });
      durum.className = 'sonuc iyi'; durum.textContent = 'HEAD \u2192 ' + son.commit.sha.slice(0, 7);
      log.textContent = '';
      gecmis.slice().reverse().forEach(function (c, i) {
        var li = yap('li'); li.appendChild(yap('code', '', c.sha.slice(0, 7))); li.appendChild(document.createTextNode(' ' + c.mesaj + (i === 0 ? '  (HEAD)' : '')));
        log.appendChild(li);
      });
      hesapla();
    }
    log.appendChild(yap('li', 'bos', M.bos));
    [adG, icG, yazarG, mesajG].forEach(function (g) { g.addEventListener('input', hesapla); });
    calisG.addEventListener('change', hesapla);
    if (window.crypto && crypto.subtle) hesapla();
    else durum.textContent = 'Web Crypto API is not available here.';
  }

  /* ================= mini-redis: Commands.java, Store.java ve Resp.java'nın tarayıcıdaki hâli ================= */
  function resp(kutu, d, durum) {
    var M = {
      en: { gonder: 'Send', yer: 'Type a command, for example SET name Ada', anahtar: 'Keys in the store', bos: 'The store is empty.',
        kalan: function (s) { return 'expires in ' + s + ' s'; }, suresiz: 'no expiry', komut: 'Commands processed',
        not: 'This is the command table from Commands.java and the store from Store.java running in your browser: the same replies and error messages, lazy expiry when a key is read, and a sweep every second like the server\'s housekeeping thread. Commands go out as RESP, the protocol redis-cli speaks; the grey lines are the bytes on the wire.' },
      tr: { gonder: 'Gönder', yer: 'Bir komut yazın, örneğin SET ad Ada', anahtar: 'Depodaki anahtarlar', bos: 'Depo boş.',
        kalan: function (s) { return s + ' sn sonra silinecek'; }, suresiz: 'süresiz', komut: 'İşlenen komut',
        not: 'Bu, Commands.java\'daki komut tablosu ile Store.java\'daki deponun tarayıcıda çalışan hâli: aynı yanıtlar ve hata mesajları, bir anahtar okunduğunda tembel silme ve sunucunun bakım iş parçacığı gibi her saniye bir tarama. Komutlar redis-cli\'nin konuştuğu RESP protokolüyle gider; gri satırlar teldeki baytlar.' }
    }[d];
    var ONERI = ['PING', 'SET greeting hello', 'GET greeting', 'INCR visits', 'INCRBY visits 10', 'SET session abc EX 8', 'TTL session', 'SET greeting hi NX', 'KEYS *', 'HOTKEYS', 'GET nothing', 'INCR greeting', 'DBSIZE'];
    var NOT_INTEGER = 'ERR value is not an integer or out of range', SYNTAX = 'ERR syntax error';
    var ONE_KEY = ['GET', 'SET', 'INCR', 'DECR', 'INCRBY', 'DECRBY', 'EXPIRE', 'PEXPIRE', 'TTL', 'PTTL', 'PERSIST'];
    var LMAX = 9223372036854775807n, LMIN = -9223372036854775808n;
    var map = new Map(), sicak = new Map(), komutlar = 0, basla = Date.now();
    function simdi() { return BigInt(Date.now()); }
    function bitti(e, t) { return e.exp !== 0n && t >= e.exp; }
    function canli(k) { var e = map.get(k); if (e && bitti(e, simdi())) { map.delete(k); return null; } return e || null; }   // tembel silme
    function sure(t, ms) { return ms > LMAX - t ? LMAX : t + ms; }
    function tam(s) { if (!/^-?\d{1,19}$/.test(s)) return null; var b = BigInt(s); return b < LMIN || b > LMAX ? null : b; }
    function kaydet(k) {   // HotKeys: Space-Saving, 64 sayaç
      if (k.length > 256) return;
      var c = sicak.get(k);
      if (c) c[0]++;
      else if (sicak.size < 64) sicak.set(k, [1, 0]);
      else { var en = null; sicak.forEach(function (v, a) { if (!en || v[0] < en[1][0]) en = [a, v]; }); sicak.delete(en[0]); sicak.set(k, [en[1][0] + 1, en[1][0]]); }
    }
    var S = function (v) { return { t: '+', v: v }; }, H = function (v) { return { t: '-', v: v }; }, I = function (v) { return { t: ':', v: String(v) }; },
      B = function (v) { return { t: '$', v: v }; }, A = function (v) { return { t: '*', v: v }; };
    function arity(ad) { return H("ERR wrong number of arguments for '" + ad.toLowerCase() + "' command"); }
    function arttir(k, fark) {
      var t = simdi(), e = map.get(k), var_ = e && !bitti(e, t), su = 0n;
      if (var_) { su = tam(e.v); if (su === null) return H(NOT_INTEGER); }
      var r = su + fark; if (r > LMAX || r < LMIN) return H('ERR increment or decrement would overflow');
      map.set(k, { v: r.toString(), exp: var_ ? e.exp : 0n });   // INCR süreyi korur
      return I(r);
    }
    function set(a) {
      if (a.length < 3) return arity('SET');
      var ttl = 0n, nx = false, xx = false;
      for (var i = 3; i < a.length; i++) {
        var o = a[i].toUpperCase();
        if (o === 'NX') nx = true;
        else if (o === 'XX') xx = true;
        else if (o === 'EX' || o === 'PX') {
          if (++i >= a.length || ttl !== 0n) return H(SYNTAX);
          var v = tam(a[i]); if (v === null) return H(NOT_INTEGER);
          if (v <= 0n || (o === 'EX' && v > LMAX / 1000n)) return H("ERR invalid expire time in 'set' command");
          ttl = o === 'EX' ? v * 1000n : v;
        } else return H(SYNTAX);
      }
      if (nx && xx) return H(SYNTAX);
      var t = simdi(), e = map.get(a[1]), var_ = e && !bitti(e, t);
      if ((nx && var_) || (xx && !var_)) { if (!var_) map.delete(a[1]); return B(null); }
      map.set(a[1], { v: a[2], exp: ttl > 0n ? sure(t, ttl) : 0n }); return S('OK');
    }
    function calistir(a) {
      var ad = a[0].toUpperCase(), n = a.length - 1, k, e, t;
      komutlar++;
      if (n >= 1 && ONE_KEY.indexOf(ad) >= 0) kaydet(a[1]);
      switch (ad) {
        case 'PING': return n === 0 ? S('PONG') : n === 1 ? B(a[1]) : arity(ad);
        case 'ECHO': return n !== 1 ? arity(ad) : B(a[1]);
        case 'GET': if (n !== 1) return arity(ad); e = canli(a[1]); return B(e ? e.v : null);
        case 'SET': return set(a);
        case 'DEL': case 'EXISTS':
          if (n < 1) return arity(ad);
          var say = 0;
          for (var i = 1; i <= n; i++) { kaydet(a[i]); if (ad === 'DEL') { e = map.get(a[i]); map.delete(a[i]); if (e && !bitti(e, simdi())) say++; } else if (canli(a[i])) say++; }
          return I(say);
        case 'INCR': case 'DECR': return n !== 1 ? arity(ad) : arttir(a[1], ad === 'INCR' ? 1n : -1n);
        case 'INCRBY': case 'DECRBY':
          if (n !== 2) return arity(ad);
          var f = tam(a[2]); if (f === null || (ad === 'DECRBY' && f === LMIN)) return H(NOT_INTEGER);
          return arttir(a[1], ad === 'INCRBY' ? f : -f);
        case 'EXPIRE': case 'PEXPIRE':
          if (n !== 2) return arity(ad);
          var s = tam(a[2]); if (s === null) return H(NOT_INTEGER);
          if (ad === 'EXPIRE' && (s < 0n ? -s : s) > LMAX / 1000n) return H("ERR invalid expire time in 'expire' command");
          var ms = ad === 'EXPIRE' ? s * 1000n : s; t = simdi(); e = map.get(a[1]);
          if (!e) return I(0);
          if (bitti(e, t)) { map.delete(a[1]); return I(0); }
          if (ms <= 0n) map.delete(a[1]); else e.exp = sure(t, ms);
          return I(1);
        case 'TTL': case 'PTTL':
          if (n !== 1) return arity(ad);
          e = canli(a[1]); var kal = !e ? -2n : e.exp === 0n ? -1n : e.exp - simdi();
          return I(kal < 0n || ad === 'PTTL' ? kal : (kal + 500n) / 1000n);
        case 'PERSIST': if (n !== 1) return arity(ad); e = canli(a[1]); if (!e) return I(0); var vardi = e.exp !== 0n; e.exp = 0n; return I(vardi ? 1 : 0);
        case 'KEYS':
          if (n !== 1) return arity(ad);
          var desen = new RegExp('^' + a[1].replace(/\*+/g, '*').split('').map(function (c) { return c === '*' ? '[\\s\\S]*' : c === '?' ? '[\\s\\S]' : c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('') + '$');
          t = simdi(); var bul = [];
          map.forEach(function (v, x) { if (!bitti(v, t) && desen.test(x)) bul.push(B(x)); });
          return A(bul);
        case 'DBSIZE': return I(map.size);   // süresi dolmuş ama taranmamış anahtarlar da sayılır, sunucudaki gibi
        case 'HOTKEYS':
          var lim = n === 0 ? 10n : n === 1 ? tam(a[1]) : null;
          if (n > 1) return arity(ad);
          if (lim === null || lim < 0n) return H(NOT_INTEGER);
          var ust = []; sicak.forEach(function (v, x) { ust.push([x, v[0]]); });
          ust.sort(function (p, q) { return q[1] - p[1] || (p[0] < q[0] ? -1 : p[0] > q[0] ? 1 : 0); });
          var cik = []; ust.slice(0, Number(lim < 1000n ? lim : 1000n)).forEach(function (p) { cik.push(B(p[0]), I(p[1])); });
          return A(cik);
        case 'FLUSHALL': case 'FLUSHDB': map.clear(); return S('OK');
        case 'INFO': return B('# Server\r\nredis_version:7.0.0\r\nserver_name:mini-redis\r\nuptime_in_seconds:' + Math.floor((Date.now() - basla) / 1000) + '\r\n# Clients\r\nconnected_clients:1\r\n# Stats\r\ntotal_commands_processed:' + komutlar + '\r\n# Keyspace\r\ndb0:keys=' + map.size + '\r\n');
        case 'COMMAND': case 'CONFIG': return A([]);
        case 'SELECT': case 'CLIENT': return S('OK');
        default:
          var p = Array.from(kodla.encode(a[0]), function (c) { return String.fromCharCode(c); }).join('');   // Java baytları ISO-8859-1 okur
          p = p.length > 64 ? p.slice(0, 64) : p;
          return H("ERR unknown command '" + p.replace(/[^\x20-\x7e]/g, '?') + "'");
      }
    }
    function boy(s) { return kodla.encode(s).length; }
    function tel(r) {
      if (r.t === '$') return r.v === null ? '$-1\r\n' : '$' + boy(r.v) + '\r\n' + r.v + '\r\n';
      if (r.t === '*') return '*' + r.v.length + '\r\n' + r.v.map(tel).join('');
      return r.t + r.v + '\r\n';
    }
    function yaz(r, girinti) {   // Resp.render: redis-cli'nin yazdığı biçim
      if (r.t === '+') return r.v;
      if (r.t === '-') return '(error) ' + r.v;
      if (r.t === ':') return '(integer) ' + r.v;
      if (r.t === '$') return r.v === null ? '(nil)' : '"' + r.v + '"';
      if (!r.v.length) return '(empty array)';
      return r.v.map(function (x, i) { return (i ? '\n' + girinti : '') + (i + 1) + ') ' + yaz(x, girinti + '   '); }).join('');
    }
    function ayir(satir) {   // redis-cli gibi: boşluklarla ayrılır, tırnak içi tek argüman
      var a = [], m, re = /"((?:[^"\\]|\\.)*)"|(\S+)/g;
      while ((m = re.exec(satir))) a.push(m[1] != null ? m[1].replace(/\\(.)/g, '$1') : m[2]);
      return a;
    }
    var konsol = yap('div', 'konsol'); konsol.setAttribute('role', 'log'); konsol.setAttribute('aria-live', 'polite');
    var bicim = yap('form', 'konsol-gir'), gir = yap('input'); gir.type = 'text'; gir.placeholder = M.yer; gir.setAttribute('aria-label', M.yer); gir.spellcheck = false; gir.autocomplete = 'off';
    var gTus = yap('button', 'tus ana-tus', M.gonder); gTus.type = 'submit';
    bicim.appendChild(gir); bicim.appendChild(gTus);
    var oneri = yap('div', 'oneriler');
    ONERI.forEach(function (o) { var b = yap('button', '', o); b.type = 'button'; b.addEventListener('click', function () { komut(o); }); oneri.appendChild(b); });
    var ic = yap('div', 'resp-ic'), sol = yap('div'), sag = yap('div');
    sol.appendChild(konsol); sol.appendChild(bicim); sol.appendChild(oneri);
    sag.appendChild(yap('h3', 'gecis-bas', M.anahtar)); var liste = yap('ul', 'anahtarlar'); sag.appendChild(liste);
    var sayilar = yap('dl', 'sayilar'), sk = yap('div'); sk.appendChild(yap('dt', '', M.komut)); var skd = sk.appendChild(yap('dd', '', '0')); sayilar.appendChild(sk); sag.appendChild(sayilar);
    ic.appendChild(sol); ic.appendChild(sag); kutu.appendChild(ic);
    kutu.appendChild(yap('p', 'sim-not', M.not));
    function gorunur(s) { return s.replace(/\r\n/g, '\\r\\n'); }
    function komut(satir) {
      var a = ayir(satir); if (!a.length) return;
      var istek = '*' + a.length + '\r\n' + a.map(function (x) { return '$' + boy(x) + '\r\n' + x + '\r\n'; }).join('');
      var r = calistir(a);
      konsol.appendChild(yap('p', 'kom', '127.0.0.1:6379> ' + satir));
      konsol.appendChild(yap('p', 'tel', '> ' + gorunur(istek)));
      konsol.appendChild(yap('p', 'tel', '< ' + gorunur(tel(r))));
      konsol.appendChild(yap('p', r.t === '-' ? 'hata' : '', yaz(r, '')));
      while (konsol.childNodes.length > 160) konsol.removeChild(konsol.firstChild);
      konsol.scrollTop = konsol.scrollHeight; tazele();
    }
    function tazele() {
      var t = simdi(); liste.textContent = ''; skd.textContent = sayi(komutlar, d);
      var n = 0;
      map.forEach(function (e, k) {
        if (n++ >= 10) return;
        var li = yap('li'), v = e.v.length > 28 ? e.v.slice(0, 28) + '\u2026' : e.v;
        li.appendChild(yap('code', '', k)); li.appendChild(yap('span', 'deger', v));
        li.appendChild(yap('span', 'ttl', e.exp === 0n ? M.suresiz : M.kalan(Math.max(0, Math.ceil(Number(e.exp - t) / 1000)))));
        liste.appendChild(li);
      });
      if (!map.size) liste.appendChild(yap('li', 'bos', M.bos));
    }
    bicim.addEventListener('submit', function (e) { e.preventDefault(); komut(gir.value); gir.value = ''; });
    var sayac = setInterval(function () {   // Server.housekeeping: her saniye süresi dolanları süpürür
      var t = simdi(); map.forEach(function (e, k) { if (bitti(e, t)) map.delete(k); });
      if (durum.gorunur) tazele();
    }, 1000);
    ['SET greeting hello', 'GET greeting', 'TTL greeting'].forEach(komut);   // konsol boş açılmasın
    return function () { clearInterval(sayac); };
  }

  /* ================= dns-resolver: dnsresolver.py'deki encode_name, build_query ve parse_message ================= */
  var dnsVeri = null;
  function dns(kutu, d) {
    var M = {
      en: { ad: 'Name', tur: 'Record type', soru: 'The question, byte by byte', yurume: 'Recorded walk from the root',
        kok: 'root', ic: 'nested lookup', yok: function (ms) { return 'No reply in ' + ms + ' ms, so the resolver asked the next server.'; },
        bolum: ['Answer', 'Authority', 'Additional'], boy: 'Reply size', kimlik: 'ID', yetkili: 'Authoritative', sikis: 'Compression',
        bayt: function (n, tcp) { return n + ' bytes over ' + (tcp ? 'TCP' : 'UDP'); }, evet: 'yes', hayir: 'no',
        ayniId: function (h) { return h + ', the same as the question'; },
        isaret: function (n, b) { return n ? n + ' pointers save ' + b + ' bytes' : 'none'; },
        tcp: 'The UDP reply came back with the truncated flag set, so the resolver asked again over TCP.',
        ayni: function (s, t) { return 'Apart from the random ID, these are the bytes the resolver sent to ' + s + ' on ' + t + '.'; },
        sonuc: 'Result', yon: function (z) { return 'referral to ' + z; }, takma: function (z) { return 'alias of ' + z; },
        cikti: { answer: 'answer', 'no reply': 'no reply', 'no data': 'no data', NXDOMAIN: 'NXDOMAIN, no such name' },
        alan: { id: 'random, the reply must carry the same', flags: 'standard query, recursion not desired', qd: 'one question', bos: 'empty in a question',
          uz: 'label length', etiket: 'label', son: 'end of the name', sinif: 'class IN, the internet' },
        lejant: ['header', 'label length', 'label', 'type, class, TTL, length', 'record data', 'compression pointer'],
        hata: { etiket: 'Each label must be 1 to 63 bytes.', uzun: 'The name is longer than 255 bytes.', gecersiz: 'This is not a valid name.' },
        bekle: 'Loading the recorded walks…', yuklenmedi: 'The recorded walks could not be loaded.',
        not: function (t) { return 'The question is built by build_query and encode_name from dnsresolver.py, rewritten in JavaScript. A browser cannot send UDP packets to port 53, so the walks were recorded with the resolver itself on ' + t + ', against the real root, top-level and authoritative servers. Each reply is decoded in your browser by a copy of parse_message, compression pointers included. Point at a record to see its bytes.'; } },
      tr: { ad: 'Ad', tur: 'Kayıt türü', soru: 'Soru, bayt bayt', yurume: 'Kökten başlayan kayıtlı yürüyüş',
        kok: 'kök', ic: 'iç içe arama', yok: function (ms) { return ms + ' ms içinde yanıt gelmedi, çözümleyici sıradaki sunucuya sordu.'; },
        bolum: ['Yanıt', 'Yetki', 'Ek'], boy: 'Yanıt boyu', kimlik: 'Kimlik', yetkili: 'Yetkili', sikis: 'Sıkıştırma',
        bayt: function (n, tcp) { return (tcp ? 'TCP' : 'UDP') + ' ile ' + n + ' bayt'; }, evet: 'evet', hayir: 'hayır',
        ayniId: function (h) { return h + ', soruyla aynı'; },
        isaret: function (n, b) { return n ? n + ' işaretçi ' + b + ' bayt kazandırıyor' : 'yok'; },
        tcp: 'UDP yanıtı kesildi bayrağıyla geldi, bu yüzden çözümleyici TCP ile yeniden sordu.',
        ayni: function (s, t) { return 'Rastgele kimlik dışında bunlar, çözümleyicinin ' + t + ' tarihinde ' + s + ' sunucusuna gönderdiği baytlar.'; },
        sonuc: 'Sonuç', yon: function (z) { return 'yönlendirme: ' + z; }, takma: function (z) { return 'takma ad: ' + z; },
        cikti: { answer: 'yanıt', 'no reply': 'yanıt yok', 'no data': 'veri yok', NXDOMAIN: 'NXDOMAIN, böyle bir ad yok' },
        alan: { id: 'rastgele; yanıt da aynısını taşımalı', flags: 'standart sorgu, özyineleme istenmiyor', qd: 'tek soru', bos: 'soruda boş',
          uz: 'etiket uzunluğu', etiket: 'etiket', son: 'adın sonu', sinif: 'IN sınıfı, yani internet' },
        lejant: ['başlık', 'etiket uzunluğu', 'etiket', 'tür, sınıf, TTL, uzunluk', 'kayıt verisi', 'sıkıştırma işaretçisi'],
        hata: { etiket: 'Her etiket 1 ile 63 bayt arasında olmalı.', uzun: 'Ad 255 bayttan uzun.', gecersiz: 'Bu geçerli bir ad değil.' },
        bekle: 'Kayıtlı yürüyüşler yükleniyor…', yuklenmedi: 'Kayıtlı yürüyüşler yüklenemedi.',
        not: function (t) { return 'Soru, dnsresolver.py\'deki build_query ve encode_name\'in JavaScript\'e çevrilmiş hâliyle kuruluyor. Tarayıcı 53 numaralı porta UDP paketi gönderemediği için yürüyüşler ' + t + ' tarihinde çözümleyicinin kendisiyle, gerçek kök, üst düzey ve yetkili sunuculara karşı kaydedildi. Her yanıtı tarayıcınızda parse_message\'ın bir kopyası çözüyor, sıkıştırma işaretçileri dahil. Baytlarını görmek için bir kaydın üstüne gelin.'; } }
    }[d];
    var TUR = { A: 1, NS: 2, CNAME: 5, SOA: 6, MX: 15, TXT: 16, AAAA: 28 }, TURAD = {};
    Object.keys(TUR).forEach(function (k) { TURAD[TUR[k]] = k; });
    var RENK = ['f0', 'f1', 'f2', 'f3', 'f4', 'f5'];
    function h4(n) { return '0x' + ('000' + n.toString(16)).slice(-4); }
    function bosluklu(b) { return onaltili(b).replace(/(..)/g, '$1 '); }
    function ascii(b) { return String.fromCharCode.apply(null, Array.from(b, function (c) { return c > 127 ? 0xfffd : c; })); }
    function harita(kap, b, parca) {   // parca: [başlangıç, boy, renk, başlık, kayıt anahtarı]
      kap.textContent = ''; parca.sort(function (x, y) { return x[0] - y[0]; });
      parca.forEach(function (p) {
        var s = yap('span', p[2], bosluklu(b.subarray(p[0], p[0] + p[1]))); s.title = p[3];
        if (p[4] != null) s.dataset.k = p[4];
        kap.appendChild(s);
      });
    }
    // encode_name, resolve()'daki normalize ile: küçük harf, sondaki nokta atılır
    function etiketler(ad) {
      ad = ad.trim().replace(/\.$/, '').toLowerCase();
      var et = (ad ? ad.split('.') : []).map(function (e) {
        if (/[^\x00-\x7f]/.test(e)) { try { e = new URL('http://' + e + '.example').hostname.split('.')[0]; } catch (x) { throw M.hata.gecersiz; } }
        var b = kodla.encode(e); if (b.length < 1 || b.length > 63) throw M.hata.etiket; return b;
      });
      if (et.reduce(function (n, b) { return n + b.length + 1; }, 1) > 255) throw M.hata.uzun;
      return et;
    }
    function soruKur(ad, tur, id) {   // build_query: başlık !6H, ad, !2H (tür, sınıf)
      var b = [], parca = [];
      function ekle(x, renk, baslik) { parca.push([b.length, x.length, renk, baslik]); b.push.apply(b, x); }
      ekle([id >> 8, id & 255], 'f0', 'ID: ' + h4(id) + ', ' + M.alan.id);
      ekle([0, 0], 'f0', 'flags: 0x0000, ' + M.alan.flags);
      ekle([0, 1], 'f0', 'QDCOUNT: 1, ' + M.alan.qd);
      ['ANCOUNT', 'NSCOUNT', 'ARCOUNT'].forEach(function (a) { ekle([0, 0], 'f0', a + ': 0, ' + M.alan.bos); });
      etiketler(ad).forEach(function (e) { ekle([e.length], 'f1', M.alan.uz + ': ' + e.length); ekle(Array.from(e), 'f2', M.alan.etiket + ': ' + ascii(e)); });
      ekle([0], 'f1', M.alan.son + ': 0');
      ekle([0, TUR[tur]], 'f3', 'QTYPE: ' + tur + ' (' + TUR[tur] + ')');
      ekle([0, 1], 'f3', 'QCLASS: 1, ' + M.alan.sinif);
      return { b: new Uint8Array(b), parca: parca };
    }
    function coz(b) {   // parse_message ve decode_name, her baytın hangi alana ait olduğuyla
      var parca = [], isaret = 0, kazanc = 0;
      function u16(o) { return b[o] << 8 | b[o + 1]; }
      function u32(o) { return b[o] * 16777216 + (b[o + 1] << 16) + (b[o + 2] << 8) + b[o + 3]; }
      function ad(o, k, isle) {
        var et = [], son = null, atla = 0;
        for (;;) {
          if (o >= b.length) throw Error('truncated name');
          var n = b[o];
          if ((n & 0xc0) === 0xc0) {
            if (o + 1 >= b.length) throw Error('truncated pointer');
            var h = ((n & 0x3f) << 8) | b[o + 1];
            if (son === null) {
              son = o + 2;
              if (isle) { var hedef = ad(h, k, false)[0]; isaret++; kazanc += (hedef === '.' ? 1 : hedef.length + 2) - 2; parca.push([o, 2, 'f5', 'pointer to byte ' + h + ': ' + hedef, k]); }
            }
            o = h; if (++atla > 64) throw Error('compression loop'); continue;
          }
          if (n & 0xc0) throw Error('unsupported label type');
          if (son === null && isle) parca.push([o, 1, 'f1', M.alan.uz + ' ' + n, k]);
          o++;
          if (!n) break;
          if (o + n > b.length) throw Error('truncated label');
          var e = ascii(b.subarray(o, o + n)); if (son === null && isle) parca.push([o, n, 'f2', e, k]);
          et.push(e); o += n;
        }
        return [et.join('.').toLowerCase() || '.', son === null ? o : son];
      }
      function ipv6(x) {   // ipaddress gibi: en uzun sıfır dizisi ::
        var g = []; for (var i = 0; i < 16; i += 2) g.push((x[i] << 8 | x[i + 1]).toString(16));
        var bas = -1, uz = 0;
        for (i = 0; i < 8; i++) if (g[i] === '0') { var j = i; while (j < 8 && g[j] === '0') j++; if (j - i > uz) { bas = i; uz = j - i; } i = j; }
        return uz < 2 ? g.join(':') : g.slice(0, bas).join(':') + '::' + g.slice(bas + uz).join(':');
      }
      function rdata(o, n, tip, k) {
        if (tip === 1 && n === 4) { parca.push([o, 4, 'f4', 'IPv4', k]); return Array.from(b.subarray(o, o + 4)).join('.'); }
        if (tip === 28 && n === 16) { parca.push([o, 16, 'f4', 'IPv6', k]); return ipv6(b.subarray(o, o + 16)); }
        if (tip === 2 || tip === 5) return ad(o, k, true)[0];
        if (tip === 15 && n >= 3) { parca.push([o, 2, 'f4', 'preference ' + u16(o), k]); return u16(o) + ' ' + ad(o + 2, k, true)[0]; }
        if (tip === 16) {
          parca.push([o, n, 'f4', 'TXT', k]);
          var t = [], i = 0; while (i < n) { var s = b[o + i]; t.push(new TextDecoder().decode(b.subarray(o + i + 1, o + i + 1 + s))); i += 1 + s; }
          return t.join('');
        }
        if (tip === 6) {
          var m = ad(o, k, true), r = ad(m[1], k, true); if (r[1] + 4 > b.length) throw Error('truncated SOA');
          parca.push([r[1], o + n - r[1], 'f4', 'serial ' + u32(r[1]), k]); return m[0] + ' ' + r[0] + ' ' + u32(r[1]);
        }
        parca.push([o, n, 'f4', 'data', k]); return onaltili(b.subarray(o, o + n));
      }
      if (b.length < 12) throw Error('message shorter than header');
      var say = [u16(4), u16(6), u16(8), u16(10)], fl = u16(2);
      [['ID', 0], ['flags', 2], ['QDCOUNT', 4], ['ANCOUNT', 6], ['NSCOUNT', 8], ['ARCOUNT', 10]].forEach(function (a) { parca.push([a[1], 2, 'f0', a[0] + ' ' + u16(a[1]), 'h']); });
      var o = 12;
      for (var q = 0; q < say[0]; q++) { o = ad(o, 'q', true)[1]; parca.push([o, 4, 'f3', 'QTYPE ' + (TURAD[u16(o)] || u16(o)) + ', QCLASS ' + u16(o + 2), 'q']); o += 4; }
      var bolum = [[], [], []];
      for (var s = 0; s < 3; s++) for (var i = 0; i < say[s + 1]; i++) {
        var k = s + '-' + i, r = ad(o, k, true); o = r[1];
        if (o + 10 > b.length) throw Error('truncated record');
        var tip = u16(o), ttl = u32(o + 4), n = u16(o + 8);
        parca.push([o, 10, 'f3', 'TYPE ' + (TURAD[tip] || tip) + ', CLASS ' + u16(o + 2) + ', TTL ' + ttl + ', RDLENGTH ' + n, k]);
        o += 10; if (o + n > b.length) throw Error('truncated rdata');
        bolum[s].push({ ad: r[0], tur: TURAD[tip] || 'TYPE' + tip, ttl: ttl, veri: rdata(o, n, tip, k), k: k });
        o += n;
      }
      return { id: u16(0), rcode: fl & 15, tc: !!(fl & 0x200), aa: !!(fl & 0x400), bolum: bolum, parca: parca, isaret: isaret, kazanc: kazanc };
    }

    var adG = yap('input'); adG.type = 'text'; adG.value = 'example.com'; adG.spellcheck = false; adG.autocomplete = 'off';
    var turG = yap('select'); Object.keys(TUR).forEach(function (t) { var o = yap('option', '', t); o.value = t; turG.appendChild(o); });
    var ust = yap('div', 'dns-soru');
    [[M.ad, adG], [M.tur, turG]].forEach(function (p) { var l = yap('label', 'girdi'); l.appendChild(yap('span', '', p[0])); l.appendChild(p[1]); ust.appendChild(l); });
    kutu.appendChild(ust);
    kutu.appendChild(yap('h3', 'gecis-bas', M.soru));
    var soruB = yap('div', 'baytlar'), soruA = yap('dl', 'bayt-alanlar'), soruD = yap('p', 'sonuc'); soruD.setAttribute('aria-live', 'polite');
    kutu.appendChild(soruB); kutu.appendChild(soruA); kutu.appendChild(soruD);
    var lejant = yap('p', 'bayt-lejant');
    M.lejant.forEach(function (t, i) { var s = yap('span'); s.appendChild(yap('i', 'baytlar-renk ' + RENK[i])); s.appendChild(document.createTextNode(t)); lejant.appendChild(s); });
    kutu.appendChild(lejant);
    var yurH = yap('h3', 'gecis-bas', M.yurume), secKap = yap('div'), liste = yap('ol', 'duraklar'), sonucP = yap('p', 'ozet-satir');
    var detay = yap('div', 'dns-detay'), notP = yap('p', 'sim-not', M.bekle);
    [yurH, secKap, liste, sonucP, detay, notP].forEach(function (e) { kutu.appendChild(e); });
    var W = null, secili = 0, tarih = '';

    function soruCiz() {
      var id = crypto.getRandomValues(new Uint16Array(1))[0], q;
      try { q = soruKur(adG.value, turG.value, id); } catch (e) { soruB.textContent = ''; soruA.textContent = ''; soruD.className = 'sonuc kotu'; soruD.textContent = typeof e === 'string' ? e : M.hata.gecersiz; return; }
      harita(soruB, q.b, q.parca.slice());
      soruA.textContent = '';
      q.parca.forEach(function (p) {
        var sat = yap('div'), i = p[3].indexOf(': ');
        sat.appendChild(yap('dt', p[2], p[3].slice(0, i))); sat.appendChild(yap('dd', '', p[3].slice(i + 2)));
        soruA.appendChild(sat);
      });
      var kayit = W && W.adim[0], ayni = kayit && onaltili(q.b.subarray(2)) === kayit.soru.slice(4);
      soruD.className = 'sonuc' + (ayni ? ' iyi' : ''); soruD.textContent = ayni ? M.ayni(kayit.server, tarih) : '';
    }
    function cikti(o) { var m = /^referral to (.+)$/.exec(o) || null; if (m) return M.yon(m[1]); m = /^alias of (.+)$/.exec(o); if (m) return M.takma(m[1]); return M.cikti[o] || o; }
    function duraklar() {
      liste.textContent = '';
      W.adim.forEach(function (a, i) {
        var li = yap('li', a.depth ? 'ic' : ''), bt = yap('button'); bt.type = 'button'; bt.setAttribute('aria-pressed', String(i === secili));
        bt.appendChild(yap('span', 'no', (i + 1) + '.'));
        bt.appendChild(yap('span', 'dns-sunucu', a.server + ' ' + a.ip));
        bt.appendChild(yap('span', 'sonuc-k', (a.zone === '.' ? M.kok : a.zone) + ', ' + cikti(a.outcome) + (a.depth ? ' (' + M.ic + ': ' + a.question + ')' : '')));
        bt.appendChild(yap('span', 'ms', sayi(a.ms, d, 1) + ' ms'));
        bt.addEventListener('click', function () { secili = i; duraklar(); goster(); });
        li.appendChild(bt); liste.appendChild(li);
      });
      sonucP.textContent = '';
      sonucP.appendChild(yap('b', '', M.sonuc)); sonucP.appendChild(document.createTextNode(W.durum + (W.cevap.length ? ': ' + W.cevap.map(function (c) { return c[0] + ' ' + c[1] + ' ' + c[3]; }).join(', ') : '')));
    }
    function goster() {
      var a = W.adim[secili]; detay.textContent = '';
      if (!a.yanit) { detay.appendChild(yap('p', 'sonuc kotu', M.yok(sayi(a.ms, d, 0)))); return; }
      var b = new Uint8Array(a.yanit.match(/../g).map(function (x) { return parseInt(x, 16); })), m = coz(b);
      var dl = yap('dl', 'sayilar');
      [[M.boy, M.bayt(sayi(b.length, d), a.tcp)], [M.kimlik, M.ayniId(h4(m.id))], [M.yetkili, m.aa ? M.evet : M.hayir], [M.sikis, M.isaret(m.isaret, m.kazanc)]].forEach(function (p) {
        var x = yap('div'); x.appendChild(yap('dt', '', p[0])); x.appendChild(yap('dd', '', p[1])); dl.appendChild(x);
      });
      detay.appendChild(dl);
      if (a.tcp) detay.appendChild(yap('p', 'sim-not', M.tcp));
      var bayt = yap('div', 'baytlar kaydir'); harita(bayt, b, m.parca); detay.appendChild(bayt);
      function vurgula(k) {
        bayt.classList.toggle('secili', k != null);
        bayt.querySelectorAll('span').forEach(function (s) { s.classList.toggle('on', s.dataset.k === k); });
        detay.querySelectorAll('.dns-kayit div').forEach(function (r) { r.classList.toggle('on', r.dataset.k === k); });
      }
      m.bolum.forEach(function (kayitlar, s) {
        if (!kayitlar.length) return;
        var det = yap('details'); det.open = s < 2 || kayitlar.length < 5;
        det.appendChild(yap('summary', '', M.bolum[s] + ' (' + kayitlar.length + ')'));
        var tablo = yap('div', 'dns-kayit');
        kayitlar.forEach(function (r) {
          var sat = yap('div'); sat.dataset.k = r.k;
          [r.ad, r.tur, r.ttl + ' s', r.veri].forEach(function (x, i) { sat.appendChild(yap(i === 1 || i === 2 ? 'span' : 'code', '', String(x))); });
          sat.addEventListener('pointerenter', function () { vurgula(r.k); });
          sat.addEventListener('pointerleave', function () { vurgula(null); });
          tablo.appendChild(sat);
        });
        det.appendChild(tablo); detay.appendChild(det);
      });
    }
    function yurumeSec(i) {
      W = dnsVeri.yurume[i]; secili = W.adim.length - 1;
      adG.value = W.ad; turG.value = W.tur; soruCiz(); duraklar(); goster();
    }
    function kur() {
      tarih = new Date(dnsVeri.tarih + 'T12:00:00').toLocaleDateString(d === 'tr' ? 'tr-TR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
      var sc = secim(dnsVeri.yurume.map(function (w, i) { return [i, w.ad + ' ' + w.tur]; }), 0, yurumeSec); sc.classList.add('iki'); secKap.appendChild(sc);
      notP.textContent = M.not(tarih);
      yurumeSec(0);
    }
    adG.addEventListener('input', soruCiz); turG.addEventListener('change', soruCiz);
    soruCiz();
    if (dnsVeri) kur();
    else fetch(yol('veri/dns.json')).then(function (r) { if (!r.ok) throw r.status; return r.json(); })
      .then(function (v) { dnsVeri = v; if (kutu.isConnected) kur(); })
      .catch(function () { notP.textContent = M.yuklenmedi; });
  }

  export var KUR = { dengeleyici: dengeleyici, fiat: fiat, kizilotesi: kizilotesi, eslestir: eslestir, karsilastir: karsilastir, git: git, resp: resp, dns: dns };
