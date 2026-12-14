// Proje raporunu (.docx) üretir. Biçim: A4, Times New Roman 12, tek satır aralığı, sayfa numaraları.
// Kullanım:  node docs/rapor/rapor_olustur.js [sayfalar.json]
// sayfalar.json: başlıkların sayfa numaraları (içindekiler için). docs/rapor/olustur.sh bunu PDF'ten otomatik üretir.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  Footer, PageNumber, LineRuleType, ExternalHyperlink, WidthType, BorderStyle, ShadingType, PageBreak, TabStopType, LevelFormat, VerticalAlign, Bookmark, InternalHyperlink,
} = require('docx');

const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.join(__dirname, 'rapor.docx');
const pages = process.argv[2] && fs.existsSync(process.argv[2]) ? JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) : {};
const FONT = 'Times New Roman';
const W = 9026; // A4 içerik genişliği (2,54 cm kenar boşlukları), DXA

// ---------- yardımcılar ----------
function runs(text, base = {}, links = true) {
  // **kalın**, *italik*, ^üst^ ve _alt_ işaretlerini TextRun'lara çevirir
  const out = [];
  // ayrıca [n] atıflarını kaynakçaya, URL / doi / arXiv kimliklerini web sayfasına bağlar
  const re = /(\[\[[^\]|]+\|[^\]]+\]\]|\*\*[^*]+\*\*|\*[^*]+\*|\^[^^]+\^|_\{[^}]+\}|\[\d+\]|https?:\/\/[^\s)]+?(?=[.,]?(?:[\s)]|$))|arXiv:\d+\.\d+|doi: ?10\.\S+?(?=[.,]?(?:\s|$)))/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, ...base }));
    const t = m[0];
    const link = { font: FONT, ...base, color: '000000' };   // bağlantılar siyah, altı çizgisiz; metne gömülü
    if (links === 'url' ? /^\[\d+\]$/.test(t) : !links && /^(\[\d+\]|http|arXiv:|doi:)/.test(t)) out.push(new TextRun({ text: t, font: FONT, ...base }));
    else if (t.startsWith('[[')) { const [g, u] = t.slice(2, -2).split('|'); out.push(new ExternalHyperlink({ link: u, children: [new TextRun({ text: g, ...link })] })); }
    else if (/^\[\d+\]$/.test(t)) out.push(new InternalHyperlink({ anchor: `kaynak_${t.slice(1, -1)}`, children: [new TextRun({ text: t, font: FONT, ...base })] }));
    else if (t.startsWith('http')) out.push(new ExternalHyperlink({ link: t, children: [new TextRun({ text: t, ...link })] }));
    else if (t.startsWith('arXiv:')) out.push(new ExternalHyperlink({ link: `https://arxiv.org/abs/${t.slice(6)}`, children: [new TextRun({ text: t, ...link })] }));
    else if (t.startsWith('doi:')) out.push(new ExternalHyperlink({ link: `https://doi.org/${t.slice(4).trim()}`, children: [new TextRun({ text: t, ...link })] }));
    else if (t.startsWith('**')) out.push(new TextRun({ text: t.slice(2, -2), bold: true, font: FONT, ...base }));
    else if (t.startsWith('*')) out.push(new TextRun({ text: t.slice(1, -1), italics: true, font: FONT, ...base }));
    else if (t.startsWith('^')) out.push(new TextRun({ text: t.slice(1, -1), superScript: true, font: FONT, ...base }));
    else out.push(new TextRun({ text: t.slice(2, -1), subScript: true, font: FONT, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, ...base }));
  return out;
}
const P = (text, o = {}) => new Paragraph({ children: runs(text, { size: 24, ...o.run }), alignment: o.align ?? AlignmentType.JUSTIFIED,
  spacing: { after: o.after ?? 100, line: 240, lineRule: LineRuleType.AUTO }, indent: o.indent, keepNext: o.keepNext });
const anchor = (text) => `bolum_${TOC.findIndex(([, t]) => t === text) + 1}`;   // içindekilerden tıklanınca gidilecek yer imi
const H = (level, text) => new Paragraph({
  heading: [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][level - 1],
  children: [new Bookmark({ id: anchor(text), children: [new TextRun({ text, font: FONT, bold: true, size: 24 })] })], keepNext: true,
  spacing: { before: level === 1 ? 200 : 140, after: 80, line: 240, lineRule: LineRuleType.AUTO } });
const B = (items) => items.map((t) => new Paragraph({ children: runs(t), numbering: { reference: 'madde', level: 0 },
  alignment: AlignmentType.JUSTIFIED, spacing: { after: 40, line: 240, lineRule: LineRuleType.AUTO } }));
let eqn = 0;
const Eq = (text) => { eqn += 1; return new Paragraph({ spacing: { before: 40, after: 80, line: 240, lineRule: LineRuleType.AUTO },
  tabStops: [{ type: TabStopType.CENTER, position: W / 2 }, { type: TabStopType.RIGHT, position: W }],
  children: [new TextRun({ text: '\t', font: FONT }), ...runs(text), new TextRun({ text: `\t(${eqn})`, font: FONT })] }); };

let fig = 0, tab = 0;
function Img(file, widthCm, caption) {
  const p = path.join(ROOT, file);
  const buf = fs.readFileSync(p);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20); // PNG IHDR
  const px = Math.round(widthCm / 2.54 * 96);
  fig += 1;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 60, after: 40 },
      children: [new ImageRun({ type: 'png', data: buf, transformation: { width: px, height: Math.round(px * h / w) },
        altText: { title: `Şekil ${fig}`, description: caption, name: `sekil${fig}` } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
      children: runs(`**Şekil ${fig}.** ${caption}`) }),
  ];
}
function Tbl(caption, widths, rows, o = {}) {
  tab += 1;
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
  const borders = { top: border, bottom: border, left: border, right: border };
  const mk = (cells, header) => new TableRow({ tableHeader: header, cantSplit: true, children: cells.map((c, i) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    shading: header ? { type: ShadingType.CLEAR, fill: 'E7E6E6', color: 'auto' } : undefined,
    margins: { top: 30, bottom: 30, left: 70, right: 70 },
    children: [new Paragraph({ alignment: i === 0 || o.left?.includes(i) ? AlignmentType.LEFT : AlignmentType.CENTER, spacing: { after: 0, line: 240, lineRule: LineRuleType.AUTO },
      children: runs(String(c), { bold: header || undefined }) })] })) });
  return [
    new Paragraph({ keepNext: true, spacing: { before: 80, after: 40 }, alignment: AlignmentType.LEFT,
      children: runs(`**Tablo ${tab}.** ${caption}`) }),
    new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: [mk(rows[0], true), ...rows.slice(1).map((r) => mk(r, false))] }),
    new Paragraph({ spacing: { after: 80 }, children: [] }),
  ];
}

// ---------- kapak ----------
const cover = [
  ...['', '', ''].map(() => new Paragraph({ children: [] })),
  ...['KTÜ', 'MÜHENDİSLİK FAKÜLTESİ', 'BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ', '', '',
    'LOG-MEL TABANLI SES ANALİZİ VE CNN-BİLSTM-CTC İLE METNE DÖNÜŞTÜRME', '', '',
    'SİNYALLER VE SİSTEMLER DERSİ DÖNEM PROJESİ', 'ÖN RAPORU', '', '',
    '434371 — MUSTAFA ÇAĞATAY ÖZDEM'].map((t) =>
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 280, line: 240, lineRule: LineRuleType.AUTO },
      children: [new TextRun({ text: t, font: FONT, bold: true, size: 24 })] })),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new ExternalHyperlink({
    link: 'mailto:mustafaozdem40@gmail.com', children: [new TextRun({ text: 'mustafaozdem40@gmail.com', font: FONT, bold: true, size: 24, color: '000000' })] })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new ExternalHyperlink({
    link: 'https://github.com/cagatay005/logmel-ctc-turkce', children: [new TextRun({ text: 'github.com/cagatay005/logmel-ctc-turkce', font: FONT, bold: true, size: 24, color: '000000' })] })] }),
  new Paragraph({ children: [new PageBreak()] }),
];

const KAYNAK_URL = [
  'https://doi.org/10.1109/TASSP.1980.1163420',
  'https://doi.org/10.1121/1.1915893',
  'https://doi.org/10.1109/5.18626',
  'https://doi.org/10.1162/neco.1997.9.8.1735',
  'https://doi.org/10.1145/1143844.1143891',
  'https://proceedings.mlr.press/v48/amodei16.html',
  'https://doi.org/10.21437/Interspeech.2019-2680',
  'https://arxiv.org/abs/2006.11477',
  'https://arxiv.org/abs/2212.04356',
  'https://aclanthology.org/2020.lrec-1.520',
  'https://doi.org/10.3390/s22197319',
  'https://arxiv.org/abs/2303.12300',
  'https://doi.org/10.26650/acin.1338604',
  'https://github.com/IlhanBal57/turkish-speech-emotion-recognition',
  'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7528324',
  'https://doi.org/10.21923/jesd.1350375',
  'https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed',
  'https://arxiv.org/abs/2103.16193',
  'https://doi.org/10.25080/Majora-7b98e3ed-003',
];

// ---------- içindekiler (sayfa numaraları sayfalar.json'dan) ----------
const TOC = [
  [1, '1. Kullanılması Planlanan Algoritmalar ve Yazılım Mimarileri'], [2, '1.1. Önerilen Yöntemin Geliştirilmesi/Yeniden Kullanımı'],
  [3, '1.1.1. Literatür Taraması ve Aday Yöntemler'], [3, '1.1.2. Veri Setleri'], [3, '1.1.3. Deneyler ve Performans Ölçüm Yöntemleri'],
  [2, '1.2. Yazılım Çözümü'], [3, '1.2.1. Kullanım (Use-Case) Çizeneği'], [3, '1.2.2. Yazılım Bileşen (Component) Çizeneği'],
  [1, '2. Özgünlük'], [2, '2.1. Geliştirilen Yöntemler ve Özgünlüğe Katkısı'], [3, '2.1.1. (a) Kendi Kaydedilen Sesler'],
  [3, '2.1.2. (b) Ses, Ortam, Konuşmacı ve Gürültü Koşullarının Karşılaştırılması'], [3, '2.1.3. (c) Log-Mel Spektrumunun Doğru Elde Edilmesi ve Parametre Etkileri'],
  [3, '2.1.4. (d) Sonuçların Analizi ve Yorumlanması'], [3, '2.1.5. (e) Ses-Metin Dönüşümü ve Tanıma Sonuçlarının Değerlendirilmesi'],
  [1, '3. Proje Takvimi'], [2, '3.1. Kilometre Taşları ve Tarihleri'], [1, '4. Referanslar'],
];
const toc = [
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: 'İçindekiler', font: FONT, bold: true, size: 24 })] }),
  ...TOC.map(([lvl, t]) => new Paragraph({
    indent: { left: (lvl - 1) * 440 }, spacing: { after: 80, line: 240, lineRule: LineRuleType.AUTO },
    tabStops: [{ type: TabStopType.RIGHT, position: W, leader: 'dot' }],
    children: [new InternalHyperlink({ anchor: anchor(t), children: [
      new TextRun({ text: t, font: FONT, size: 24, bold: lvl === 1 }), new TextRun({ text: `\t${pages[t] ?? '…'}`, font: FONT, size: 24 })] })] })),
  new Paragraph({ children: [new PageBreak()] }),
];

// ---------- gövde ----------
const body = [
  H(1, TOC[0][1]),
  P('Bu projede Türkçe konuşma sinyali, NumPy ile adım adım hesaplanan log-Mel spektrumuna dönüştürülmüş ve bu öznitelikler evrişimli sinir ağı (CNN), çift yönlü uzun-kısa süreli bellek (BiLSTM) [4] ve bağlantıcı zamansal sınıflandırma (CTC) kaybıyla eğitilen bir modelle metne çevrilmiştir. Kaynak kodu, deney sonuçları ve geliştirme günlüğü GitHub üzerindeki [[logmel-ctc-turkce|https://github.com/cagatay005/logmel-ctc-turkce]] deposunda yer almaktadır.'),
  H(2, TOC[1][1]),
  H(3, TOC[2][1]),
  P('**Klasik yaklaşım.** Konuşma tanıma uzun süre Mel ölçeğine [2] dayanan MFCC öznitelikleri [1] ile gizli Markov modellerinin (GMM-HMM) [3] birleşimiyle yapılmıştır; bu sistemler sesbirim sözlüğü ve hizalanmış eğitim verisi gerektirir, Türkçe gibi bitişken dillerde kelime dağarcığı da çok büyür [11].'),
  P('**Uçtan uca yaklaşımlar.** CTC [5], ses çerçeveleriyle harfler arasındaki hizalamayı bilmeden eğitim yapılmasını sağlar: model her çerçevede bir harf ya da "boş" sembol üretir, tekrarlar birleştirilip boşlar atılarak metin elde edilir. Deep Speech 2 [6], spektrogram üzerinde evrişim, yinelemeli katmanlar ve CTC ile bu yaklaşımın büyük ölçekte çalıştığını göstermiştir. Hibrit CTC/dikkat yapıları Türkçe için de denenmiş, gürültü eklemeli veri artırmayla başarımın arttığı raporlanmıştır [11], [12]. SpecAugment [7] log-Mel üzerinde zaman ve frekans maskeleri uygular.'),
  P('**Önceden eğitilmiş büyük modeller.** wav2vec 2.0 [8], etiketsiz binlerce saatlik sesle öz-denetimli ön eğitim yapar; Common Voice Türkçe ile ince ayarlandığında test kelime hata oranının 0,23\'e indiği raporlanmıştır [13]. Whisper [9], 680 bin saatlik zayıf etiketli veriyle eğitilmiş çok dilli bir modeldir. Bu modeller yüksek başarım verir ancak sinyal işleme adımlarını gizler ve öğrenci donanımında eğitilemez.'),
  P('**CNN-BiLSTM.** Yönergede önerilen Türkçe konuşmada duygu tanıma çalışması [14] ve bu alandaki güncel çalışmalar [15], [16], MFCC ve Mel spektrogramı gibi öznitelikler üzerinde CNN ile yerel spektral örüntüleri, BiLSTM ile zaman bağlamını yakalayan melez yapıların başarılı olduğunu göstermektedir. Ancak bu çalışmalar bir kaydı tek bir sınıfa atar; konuşmadan metne dönüştürme ise değişken uzunluklu bir harf dizisi üretmeyi gerektirir. Bu nedenle CNN-BiLSTM gövdesi CTC çıkışıyla birleştirilmiştir. Tablo 1 aday yöntemleri karşılaştırmaktadır.'),
  ...Tbl('Aday yöntemlerin karşılaştırılması.', [2300, 1700, 2100, 1500, 1426], [
    ['Yöntem', 'Girdi', 'Hizalama ihtiyacı', 'Veri / donanım', 'Seçim'],
    ['MFCC + GMM-HMM [1], [3]', 'MFCC', 'Sesbirim hizalaması', 'Orta', 'Hayır'],
    ['CNN-BiLSTM-CTC [5], [6]', 'Log-Mel', 'Yok (CTC)', 'Orta, tek GPU', '**Evet**'],
    ['Hibrit CTC/dikkat [11], [12]', 'Fbank', 'Yok', 'Yüksek', 'Hayır'],
    ['wav2vec 2.0 / Whisper [8], [9]', 'Ham ses', 'Yok', 'Çok yüksek (ön eğitim)', 'Hayır'],
  ], { left: [1] }),
  P('Seçilen yöntem; (i) log-Mel spektrumunu doğrudan girdi aldığı için sinyal işleme adımlarının açıkça incelenmesine izin verir, (ii) hizalama gerektirmez, (iii) tek bir dizüstü GPU\'sunda (RTX 4050) birkaç saatte eğitilebilir.'),
  P('Nihai modelde (Şekil 1) iki evrişim katmanı log-Mel görüntüsünden yerel spektral örüntüleri çıkarır; frekans ekseni havuzlamayla dörtte birine, zaman ekseni ikinci evrişimin adımıyla yarıya indirilir. Böylece BiLSTM\'in işlediği dizi kısalır ve her çıkış adımı 20 ms\'ye karşılık gelir. Üç katmanlı BiLSTM her adımda hem geçmiş hem gelecek bağlamı kullanır; doğrusal katman 31 sınıf (29 harf, boşluk, CTC boş sembolü) için olasılık üretir.', { keepNext: true }),
  ...Img('results/rapor/mimari.png', 16, 'Nihai model (D6) mimarisi ve her katmandaki tensör boyutları.'),

  H(3, TOC[3][1]),
  P('**Common Voice 17 Türkçe** [10] eğitim verisi olarak seçilmiştir: açık lisanslıdır (CC0), çok sayıda gönüllü konuşmacı ve farklı mikrofonlar içerir, resmî eğitim/doğrulama/test bölmeleri vardır. Kullanılan kopya [17] konuşmacı kimliği içermediğinden, aynı kişinin farklı bölmelerde farklı cümleler okumuş olması dışlanamamıştır; bu nedenle Common Voice test sonuçları yeni konuşmacılardaki başarımı olduğundan iyi gösterebilir. Bölmeler arasında aynı ses dosyası ya da aynı metin bulunmadığı denetlenmiş, konuşmacıdan bağımsız başarım ise eğitimde hiç yer almayan kişisel kümelerle (K1–K4) ayrıca ölçülmüştür. Rakam ve q/w/x içeren cümleler alfabe dışı kaldığı için elenmiş, â/î/û sadeleştirilmiş, Türkçe I/İ ayrımı korunmuştur. Haber sesi içeren MediaSpeech [18] gibi alternatifler değerlendirilmiş, lisans açıklığı ve konuşmacı çeşitliliği nedeniyle Common Voice tercih edilmiştir. Kişisel kayıtlar yalnızca değerlendirmede kullanılmış, eğitime katılmamıştır (Tablo 2).'),
  ...Tbl('Kullanılan veri setleri.', [2900, 1300, 1300, 3526], [
    ['Veri', 'Kayıt', 'Süre', 'Kullanım'],
    ['CV17-TR 5k alt kümesi', '4 988 / 397 / 398', '≈3,6 sa', 'Eğitim / doğrulama / test (D1–D5)'],
    ['CV17-TR tam eğitim bölümü', '26 458', '≈19,1 sa', 'D6 eğitimi (doğrulama ve test 5k ile aynı)'],
    ['K1: sessiz oda (kendi sesim)', '21', '68 s', 'Kişisel test'],
    ['K2: belgesel açık (kendi sesim)', '21', '73 s', 'Gerçek gürültülü ortam testi'],
    ['K3: ikinci konuşmacı (gerçek kişi)', '20', '73 s', 'Konuşmacı değişimi testi'],
    ['K4: yapay ses (ElevenLabs)', '21', '55 s', 'Sentetik sesle karşılaştırma'],
    ['Pilot kayıtlar', '3', '9 s', 'İlk denemeler (25 Ekim)'],
  ], { left: [3] }),

  H(3, TOC[4][1]),
  P('D1–D5 deneylerinin her biri tek bir etkeni değiştirir; D6\'da veri miktarı ve model kapasitesi birlikte artırılmıştır (Tablo 3). Tüm modeller Adam (öğrenme oranı 10^-3^), gradyan kırpma (5) ve SpecAugment ile eğitilmiş; model seçimi doğrulama CER\'ine göre yapılmıştır. CTC modelleri ilk dönemlerde yalnızca boş sembol ürettiğinden (CER = %100 platosu) erken durdurma en az 15 dönemden sonra devreye girer.'),
  ...Tbl('Deney tasarımı.', [600, 950, 3700, 1150, 1300, 1326], [
    ['No', 'Depo kodu', 'Değiştirilen etken', 'Mel / adım', 'Parametre', 'Eğitim verisi'],
    ['D1', 'D1', 'Temel model: CNN (2 katman) + BiLSTM (2×128) + CTC', '80 / 10 ms', '1,20 M', '5k'],
    ['D2', 'D3', 'Mel bandı sayısı', '40 / 10 ms', '0,87 M', '5k'],
    ['D3', 'D4', 'Çerçeve adımı', '80 / 20 ms', '1,20 M', '5k'],
    ['D4', 'D5', 'CNN katmanı kaldırıldı', '80 / 10 ms', '0,62 M', '5k'],
    ['D5', 'D9', 'D2 + eğitimde gürültü (0–30 dB SNR)', '40 / 10 ms', '0,87 M', '5k'],
    ['D6', 'D8', 'Büyük model (3×256 BiLSTM) + tam veri + gürültüyle eğitim', '40 / 10 ms', '4,36 M', '26 458'],
  ], { left: [2] }),
  P('Raporda model deneyleri ardışık numaralandırılmıştır; "Depo kodu" sütunu GitHub deposundaki klasör ve sürüm kayıtlarında kullanılan adı verir. Depo kodlarında atlanan numaralar model deneyi değildir: depodaki D2 gürültülü test koşullarını, D6 kişisel kayıt testini, D7 ise bu raporda kullanılmayan isteğe bağlı Whisper karşılaştırmasını ifade eder.'),
  P('**Ölçütler.** Karakter hata oranı (CER) ve kelime hata oranı (WER), Levenshtein uzaklığındaki değiştirme (S), silme (D) ve ekleme (I) sayılarından hesaplanır:'),
  Eq('CER = (S + D + I) / N_{karakter} ,     WER = (S + D + I) / N_{kelime}'),
  P('Oranlar tüm kayıtların toplam hatası üzerinden hesaplanır. Gürültülü koşullarda, sinyal gücü P_{x} olan kayda gücü Denklem (2)\'yi sağlayacak biçimde ölçeklenmiş beyaz Gauss gürültüsü eklenir (3 farklı tohum):'),
  Eq('SNR = 10·log_{10}(P_{x} / P_{n}) = 20, 10 veya 0 dB'),
  P('Her model temiz test kümesinde, bu gürültülü koşullarda ve K1–K4 kişisel kümelerinde ölçülür. İki modelin farkının anlamlılığı, aynı cümlelerin 2000 kez yeniden örneklendiği eşleştirilmiş bootstrap ile %95 güven aralığı (GA) olarak verilir; cümleleri farklı olan kümeler bağımsız bootstrap ile karşılaştırılır. Ayrıca sınırlı cümle modunda (çıktının aday cümlelerden en yakınına eşlenmesi) doğru cümle oranı ve gerçek zaman oranı (RTF) raporlanır. Bir ölçümün yorumu yapılmadan önce nedeni ayrıca sınanır (örneğin Bölüm 2.1.3\'teki kesme deneyi).'),

  H(2, TOC[5][1]),
  P('Sistem, sesi önce log-Mel özniteliklerine çevirir, ardından CNN-BiLSTM modeli ve CTC çözme ile metne dönüştürür (Şekil 2). Bu akış eğitimde, testte ve canlı demoda aynıdır.', { keepNext: true }),
  ...Img('docs/diyagramlar/akis_cizenegi.png', 15.9, 'Sesin metne dönüştürülme akışı.'),
  H(3, TOC[6][1]),
  P('Şekil 3, araştırmacının (öğrenci) ve demo kullanıcısının sistemle etkileşimini göstermektedir. Eğitim, test ve canlı çeviri her seferinde log-Mel çıkarımını ve CTC çözmeyi içerir («include»); gürültüyle eğitim ve sözlükle düzeltme isteğe bağlıdır («extend»).'),
  ...Img('docs/diyagramlar/usecase_cizenegi.png', 13.5, 'Önerilen yöntemin test ve kullanım süreçlerine ait kullanım durumu çizeneği.'),
  H(3, TOC[7][1]),
  P('Yazılım, *logmel_ctc* adlı bir Python paketinde 12 modül ve dört katman halinde düzenlenmiştir (Şekil 4). Katmanlar arasındaki oklar kaynak koddaki import ilişkilerinden otomatik üretilmiştir. Kullanılan teknolojiler: Python 3.13, NumPy 2.5 (log-Mel), PyTorch 2.14 + CUDA 12.6 (model), FFmpeg (ses dönüştürme), Matplotlib (grafikler), librosa 1.0 (yalnız bağımsız doğrulama), pytest (28 birim testi) ve Git/GitHub (sürüm yönetimi).'),
  ...Img('docs/diyagramlar/bilesen_cizenegi.png', 14.5, 'Kullanılan teknolojileri içeren yazılım bileşen çizeneği (ok: kullanır; yeşil oklar kaynak koddaki import ilişkilerinden üretilmiştir, kesikli oklar dosya okuma/yazma).'),

  H(1, TOC[8][1]),
  H(2, TOC[9][1]),
  H(3, TOC[10][1]),
  P('Pilot kayıtlardan sonra dört kişisel küme oluşturulmuştur: K1 sessiz odada kendi sesim, K2 bilgisayardan yaklaşık 20 cm mesafede %60 ses düzeyinde belgesel oynarken kendi sesim, K3 onayı alınmış ikinci bir kişinin telefonla kaydı, K4 ise aynı cümlelerin ElevenLabs ile metinden sese üretilmiş yapay sesi. K1, K2 ve K4 aynı 21 cümleyi içerir; K3\'ü okuyan kişi bunlardan 5\'ini ve 15 farklı cümleyi okumuştur, bu nedenle kümeler ayrıca bu 5 ortak cümlede de karşılaştırılmıştır. 21. cümle ("Pijamalı hasta yağız şoföre çabucak güvendi") Türk alfabesinin tüm harflerini içeren bir pangramdır. Telefonla alınan kayıtlar WhatsApp ile aktarıldığından dosya adları kayıt sırasını vermemiş; kayıtlar dinlenerek eşleştirilmiş, kopyalar içerik özetiyle ayıklanmış ve eşleşme tabloları depoda saklanmıştır. Kayıtların hiçbirinde kırpılma yoktur.'),
  H(3, TOC[11][1]),
  ...Img('results/rapor/sonuclar.png', 15, '(a) Common Voice testinde beyaz gürültü düzeyine göre CER; (b) kişisel kayıt kümelerinde CER.'),
  P('Şekil 5(a), gürültüsüz eğitilen modellerin (D1, D2, D4) gürültüde hızla çöktüğünü göstermektedir: D1\'in CER\'i temizde %43,0 iken 20 dB\'de %90,4\'e çıkar. Yalnızca eğitime gürültü eklenen D5, temiz başarımı korurken (%38,8) 20 dB\'deki hatayı %61,0\'dan %40,8\'e, 0 dB\'deki hatayı %83,1\'den %58,1\'e indirmiştir. Nihai D6 modeli tüm koşullarda en iyisidir (temiz %24,6; 20 dB %26,8; 0 dB %47,1).'),
  P('Kişisel kümelerde (Şekil 5b) D6\'nın CER\'i K1\'de %14,7, K2\'de %14,4, K3\'te %19,8 ve K4\'te %11,1\'dir. Belgeselin K2 sonucunu değiştirmemesi ayrıca incelenmiştir: K2 tahminlerinde 21 cümlede toplam yalnızca 2 fazla kelime vardır ve cümle aralarındaki arka plan düzeyi K1 ile aynıdır (−56,8 ve −57,2 dBFS). Bu, telefonun ses kaydedicisinin ve/veya WhatsApp\'ın konuşma dışı sesi bastırdığını düşündürmektedir; bu nedenle modelin gürültü dayanıklılığı yapay gürültü testleriyle ayrıca ölçülmüştür. K2 bu hâliyle gerçek ortam gürültüsüne dayanıklılığı tek başına göstermez; bu sınırlılık, kaydın gürültü bastırması kapalı bir uygulamayla alınıp dosyaların sıkıştırılmadan aktarılmasıyla giderilebilir. K1–K2 farkı (−0,2 puan, %95 GA [−4,8; +4,1]) anlamlı değildir. Gerçek ikinci konuşmacıda (K3) CER K1\'e göre artmıştır (+5,1 puan, bağımsız bootstrap [+0,3; +9,9], p = 0,04); fark ortak 5 cümlede de görülür (%10,7 ve %22,5). K3\'ün arka plan düzeyi K1\'den yaklaşık 9 dB yüksektir (−48,1 ve −57,2 dBFS); bu nedenle fark yalnızca konuşmacı değişimine bağlanamaz. Yapay seste (K4) ise CER en düşüktür (ortak 5 cümlede %4,8): gürültüsüz, yankısız ve düzgün telaffuzlu sentetik ses en kolay koşuldur, ancak K1 ile farkı anlamlı değildir (−3,5 puan, [−7,9; +1,1]). Bu sonuç, sistemin yapay seslerle sınanmasının gerçek başarımı olduğundan iyi gösterebileceğini de ortaya koymaktadır.'),

  H(3, TOC[12][1]),
  P('Log-Mel spektrumu hazır bir kütüphaneye bırakılmadan NumPy ile hesaplanmıştır (Şekil 6). 16 kHz sinyal x[n], N = 400 örneklik (25 ms) çerçevelere H = 160 örnek (10 ms) adımla bölünür ve periyodik Hann penceresiyle çarpılır; K = 512 noktalı FFT ile güç spektrumu bulunur:'),
  Eq('w[n] = 0,5 − 0,5·cos(2πn / N),   n = 0, …, N − 1'),
  Eq('P_{m}[k] = | Σ_{n} x[mH + n]·w[n]·e^-j2πkn/K^ |^2^'),
  P('0–8 kHz aralığı Mel ölçeğinde [2] eşit aralıklarla B + 2 noktaya bölünür; her b bandı için tepe değeri 1 olan üçgen filtre H_{b}[k] kurulur ve log-Mel değeri hesaplanır:'),
  Eq('m(f) = 2595·log_{10}(1 + f / 700)'),
  Eq('L_{m}[b] = 10·log_{10}( max( Σ_{k} P_{m}[k]·H_{b}[k] , 10^-10^ ) )'),
  ...Img('results/logmel_analizi/01_adim_adim.png', 14, 'Log-Mel çıkarımının adımları ("Bugün hava oldukça güzel", K1 kaydı).'),
  P('**Doğruluk.** Uygulama librosa 1.0.1 [19] ile eşdeğer ayarlarda karşılaştırılmıştır. librosa 400 örneklik pencereyi 512\'lik çerçevenin ortasına yerleştirdiği için sinyalin iki ucuna 56\'şar sıfır eklenerek çerçeveler hizalanmıştır (fark FFT içinde dairesel kaymadır ve |FFT|^2^\'yi değiştirmez). Filtre bankaları birebir aynıdır; 61 kayıtta yaklaşık 2 milyon hücrede en büyük fark 7,6·10^-6^ dB\'dir. librosa\'nın varsayılan ayarlarıyla ise ortalama fark 19–22 dB\'dir; yani "log-Mel" ayarlara çok duyarlıdır.'),
  P('**Parametre etkileri.** (i) Pencere uzunluğu: 1000 ve 1120 Hz iki ton ile 15 ms arayla iki tık içeren yapay sinyalde 10 ms pencere tıkları ayırıp tonları birleştirmiş, 25 ve 50 ms pencereler tersini yapmıştır; 25 ms harmonik yapı ile geçişler arasında bir uzlaşmadır. (ii) Mel bandı sayısı ve FFT çözünürlüğü: 512 noktalı FFT\'de kutu aralığı 31,25 Hz\'dir; 80 bantta 3, 128 bantta 26 filtre tek bir FFT kutusundan beslenir ve 128 bantta ilk filtre tamamen boştur. (iii) Gürültü duyarlılığı: 20 dB gürültüde öznitelik bozulması (eğitim std\'si cinsinden) 40/64/80/128 bant için 0,61/0,89/0,92/1,04\'tür; geniş bantlar gürültüyü daha çok ortalar. Bu, D2\'nin 20 dB\'de D1\'den çok daha iyi olmasıyla (%61,0 ve %90,4) tutarlıdır.'),
  P('**Kanal uyumsuzluğu.** 80 Mel modelleri Common Voice testinde 40 Mel\'e yakınken telefon kayıtlarında çökmüştür (D1: K1\'de %78,7, D2: %31,2). Spektrum incelemesi nedeni ortaya koymuştur: Common Voice kayıtlarında 7,5–8 kHz bandı neredeyse boştur (−79 dB), telefon kayıtlarında ise doludur (−34 dB). 80 Mel\'in bu bölgedeki üst bantları eğitimde hep aynı değeri gördüğünden K1\'de normalleştirme sonrası z ≈ 11\'e varan uç değerler oluşur (üst bant hücrelerinin %29\'u |z|>4); 7–8 kHz\'i tek bantta ortalayan 40 Mel\'de sapma yalnızca z ≈ 0,8\'dir. Neden-sonuç ilişkisi K1 kayıtlarında 7,5 kHz üstü sıfırlanarak sınanmıştır (Şekil 7): 80 Mel modellerinin hepsi 13–22 puan iyileşmiş, D2 neredeyse değişmemiştir (+0,3 puan). Kalan fark, 1–6 kHz\'teki 7–9 dB\'lik spektral eğim farkına bağlanabilir; bu nedenle kanal uyumsuzluğu farkın tamamını değil önemli bir kısmını açıklamaktadır.'),
  ...Img('results/rapor/kesme_deneyi.png', 11.5, 'Kesme deneyi: telefon kayıtlarında 7,5 kHz üstünü sıfırlamak 80 Mel modellerini iyileştirir, 40 Mel\'i etkilemez.'),

  H(3, TOC[13][1]),
  P('Tablo 4, tasarım kararlarının etkisini eşleştirilmiş bootstrap ile vermektedir; tüm farklar %95 GA\'da sıfırı içermez (p < 0,001).'),
  ...Tbl('Tasarım kararlarının CER\'e etkisi (Common Voice testi, puan; eksi: iyileşme).', [3300, 1500, 1300, 2926], [
    ['Karar (A → B)', 'Koşul', 'Fark', '%95 GA'],
    ['CNN katmanı (D4 → D1)', 'temiz', '−4,7', '[−5,6; −3,8]'],
    ['40 Mel bandı (D1 → D2)', '20 dB', '−29,4', '[−30,7; −28,0]'],
    ['Gürültüyle eğitim (D2 → D5)', 'temiz', '−1,7', '[−2,6; −0,9]'],
    ['Gürültüyle eğitim (D2 → D5)', '20 dB', '−20,2', '[−21,3; −19,2]'],
    ['Tam veri + büyük model (D5 → D6)', 'temiz', '−14,3', '[−15,3; −13,3]'],
  ], { left: [] }),
  ...B([
    '**CNN\'in katkısı:** CNN katmanı eğitimi de 172 dakikadan 63 dakikaya kısaltmıştır.',
    '**20 ms adım (D3):** Temiz seste D1\'e yakın (%41,9) ama gürültüde daha kırılgandır (20 dB\'de %97,5); çerçeve başına daha az zaman bağlamı kalmaktadır.',
    '**Veri ölçeği:** Aynı Mel ayarında beş kat veri ve büyük model (D6) temiz CER\'i %38,8\'den (D5) %24,6\'ya indirmiştir; veri ve kapasite birlikte arttığı için katkıları ayrı ayrı ölçülmemiştir. D6\'nın en iyi doğrulama sonucu son dönemde gelmiştir; daha uzun eğitimle bir miktar daha iyileşme beklenebilir.',
    '**WER neden yüksek:** Dil modeli olmadığı için tek harf hatası kelimeyi yanlış saydırır; D6\'nın temiz testte CER\'i %24,6 iken WER\'i %71,2\'dir. Eğitim metinlerinden üretilen sözlükle düzeltme WER\'i %64,4\'e indirmiş, ancak K1\'de 8 kelimeyi düzeltirken 13 kelimeyi bozmuştur ("defver"→"defter"): sözlük dışı kelimeler en yakın yanlış kelimeye zorlanmaktadır.',
    '**Ezber denetimi:** Pangram tam eğitim verisinde geçtiği için D6\'nın K1 sonucu pangram hariç de hesaplanmıştır (%14,8; dahil %14,7). K2 ve K4\'te pangram en zor cümle olmuştur.',
    '**Tutmayan hipotez:** 80 Mel modellerinin telefon kayıtlarında çökmesi için ilk açıklama, telefonun gürültü bastırmasının bazı frekansları silmesiydi. Ölçüm bunu desteklemedi (dijital sessiz çerçeve oranı %0,3); neden tersine, eğitim verisinde olmayan 7,5 kHz üstü enerjiydi (Bölüm 2.1.3).',
  ]),
  P('**Harf düzeyinde hatalar.** D6\'nın test tahminleri referansla Levenshtein hizalamasıyla eşlenmiş, her harfin (S + D)/N hata oranı bulunmuştur (Şekil 8). En zor harfler p (%47), ğ (%45), h, f ve v (%41–42), en kolaylar ş (%17), a (%13) ve s\'dir (%10). ğ hatalarının %41\'i silmedir: yumuşak g çoğu zaman ayrı bir ses değil önceki ünlünün uzamasıdır. h, f, v zayıf enerjili sürtünmelilerdir; s ve ş ise yüksek frekanslarda güçlü enerji taşıdığından kolay ayırt edilir. p en çok diğer patlamalılarla (k, b) karışmakta, ayrıca eğitimde seyrek görülmektedir. En sık karışmalar ünlü düzleminde komşu e↔i ve a↔e çiftleridir; boşluk hatalarının %60\'ı silmedir, yani kelime birleşmesi WER\'i yükseltmektedir.'),
  ...Img('results/istatistik/harf_hatalari.png', 14.5, '(a) Harf grubuna göre değiştirme ve silme oranları, (b) harf başına hata oranı (D6, Common Voice testi).'),

  H(3, TOC[14][1]),
  P('Tablo 5, D6 modelinin kendi kayıtlarımdaki tahminlerinden örnekler vermektedir. Hataların çoğu ses benzerliği taşıyan harf değişimleri ve kelime sınırlarındaki birleşmelerdir. Kişisel kayıtlarda eğitim metinlerinde hiç geçmeyen 62 kelimenin %23\'ü, geçen kelimelerin %47\'si tam doğru yazılmıştır: model kelimeleri ezberlemeden harf harf kurabilmektedir.'),
  ...Tbl('D6 modelinin K1 kayıtlarındaki örnek çıktıları (temiz).', [3900, 3900, 1226], [
    ['Söylenen', 'Modelin yazdığı', 'CER (%)'],
    ['yarın arkadaşlarımla buluşacağım', 'yarın arkadaşlarımna buluşacağım', '3'],
    ['bazen küçük değişiklikler büyük sonuçlar doğurur', 'bazen küçük değişiklikler büyük tonuşlar doğrur', '6'],
    ['bugün hava oldukça güzel', 'bu gün hava oldukça güzeldi', '12'],
    ['pijamalı hasta yağız şoföre çabucak güvendi', 'picamalı hasta yağız refere çabacak güvendi', '12'],
    ['sabah kahvaltısında peynir ve zeytin yedim', 'fabaka olsında peynemezeytin yedim', '31'],
  ], { left: [1] }),
  P('**Sınırlı cümle modu ve canlı demo.** Model çıktısı aday cümlelerin (K1, K2, K4: 21; K3: 36) en yakınına eşlendiğinde D6, temiz kayıtlarda dört kümenin hepsinde tüm cümleleri doğru bulmuştur (K3\'te 20/20); 10 dB yapay gürültüde K2 ve K4\'te 21/21, K3\'te 20/20, K1\'de 20/21 doğrudur. En yakın cümleye olan CER %50\'yi aşarsa ya da adaylar arasındaki fark küçükse sistem "emin değilim" yanıtı verir. Dizüstü bilgisayar mikrofonuyla yapılan canlı denemelerde ham CER %34–38\'e çıkmasına rağmen iki denemede de doğru cümle bulunmuştur. D6, öznitelik çıkarımı dahil gerçek zamandan yaklaşık 500 kat hızlı çalışmaktadır (RTF ≈ 0,002).'),

  H(1, TOC[15][1]),
  P('Proje 25 Ekim 2026\'da başlamış ve teslim tarihi olan 15 Aralık 2026\'dan bir gün önce, 14 Aralık\'ta teslime hazır olacak biçimde planlanmıştır (Şekil 9). İlk planda teslim tarihi 27 Aralık olarak alınmış, takvim daha sonra 15 Aralık teslim tarihine göre güncellenmiştir. Her adım GitHub deposunda tarihli bir sürüm kaydı olarak izlenebilir.'),
  H(2, TOC[16][1]),
  ...B([
    '**25–26 Ekim:** Log-Mel çıkarımı, model kodu, pilot kayıtlar ve D1–D4 deneyleri. **26–28 Kasım:** GitHub deposu, geliştirme günlüğü ve K1 kayıtları.',
    '**6–7 Aralık:** Modüler paket, testler, kanal analizi, D5–D6 eğitimleri, sınırlı cümle demosu, K2–K4 kayıtları ve rapor taslağı.',
    '**8–14 Aralık:** Rapor gözden geçirme (8–11), sunum ve demo provası (12), son kontrol ve sürüm 1.0 (13), yedek gün (14). **15 Aralık:** Ön raporun teslimi.',
  ]),
  ...Img('results/rapor/takvim.png', 16, 'Proje takvimi (dolu: tamamlandı, taralı: planlanan; Ekim–Kasım arasındaki boş dönem kesik eksenle kısaltılmıştır).'),

  H(1, TOC[17][1]),
  ...[
    'S. Davis and P. Mermelstein, "Comparison of parametric representations for monosyllabic word recognition in continuously spoken sentences," *IEEE Trans. Acoust., Speech, Signal Process.*, vol. 28, no. 4, pp. 357–366, 1980.',
    'S. S. Stevens, J. Volkmann and E. B. Newman, "A scale for the measurement of the psychological magnitude pitch," *J. Acoust. Soc. Am.*, vol. 8, no. 3, pp. 185–190, 1937.',
    'L. R. Rabiner, "A tutorial on hidden Markov models and selected applications in speech recognition," *Proc. IEEE*, vol. 77, no. 2, pp. 257–286, 1989.',
    'S. Hochreiter and J. Schmidhuber, "Long short-term memory," *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.',
    'A. Graves, S. Fernández, F. Gomez and J. Schmidhuber, "Connectionist temporal classification: labelling unsegmented sequence data with recurrent neural networks," in *Proc. ICML*, 2006, pp. 369–376.',
    'D. Amodei et al., "Deep Speech 2: End-to-end speech recognition in English and Mandarin," in *Proc. ICML*, 2016, pp. 173–182.',
    'D. S. Park et al., "SpecAugment: A simple data augmentation method for automatic speech recognition," in *Proc. Interspeech*, 2019, pp. 2613–2617.',
    'A. Baevski, H. Zhou, A. Mohamed and M. Auli, "wav2vec 2.0: A framework for self-supervised learning of speech representations," in *Proc. NeurIPS*, 2020.',
    'A. Radford et al., "Robust speech recognition via large-scale weak supervision," in *Proc. ICML*, 2023.',
    'R. Ardila et al., "Common Voice: A massively-multilingual speech corpus," in *Proc. LREC*, 2020, pp. 4218–4222.',
    'Z. Ren, N. Yolwas, W. Slamu, R. Cao and H. Wang, "Improving hybrid CTC/attention architecture for agglutinative language speech recognition," *Sensors*, vol. 22, no. 19, 7319, 2022.',
    'Z. Ren, N. Yolwas, H. Wang and W. Slamu, "Exploring Turkish speech recognition via hybrid CTC/attention architecture and multi-feature fusion network," arXiv:2303.12300, 2023.',
    'D. E. Taşar, K. Koruyan and C. Çılgın, "Transformer-based Turkish automatic speech recognition," *Acta Infologica*, vol. 8, no. 1, pp. 1–10, 2024.',
    'IlhanBal57, "turkish-speech-emotion-recognition," GitHub deposu (ders yönergesinde önerilen kaynak), t.y. [Çevrimiçi]. Erişim: https://github.com/IlhanBal57/turkish-speech-emotion-recognition (erişim tarihi: 14 Aralık 2026).',
    'K. Köçeri, A. Arslan, A. Akçay, A. Aydıntürk and P. Aslan, "Speech emotion recognition in Turkish: A CNN-BiLSTM hybrid architecture with Bahdanau attention and the TEDK corpus," SSRN ön baskı, 2026. [Çevrimiçi]. Erişim: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7528324 (erişim tarihi: 14 Aralık 2026).',
    'Z. A. Güven, "Türkçe konuşmada duygu tanıma için makine öğrenme yöntemleri ve derin öğrenme tabanlı modellerin karşılaştırılması," *Journal of Engineering Sciences and Design*, 2024.',
    'ysdede, "commonvoice_17_tr_fixed" (Common Voice 17 Türkçe kopyası), Hugging Face veri seti, 2024. [Çevrimiçi]. Erişim: https://huggingface.co/datasets/ysdede/commonvoice_17_tr_fixed (erişim tarihi: 14 Aralık 2026).',
    'R. Kolobov et al., "MediaSpeech: Multilanguage ASR benchmark and dataset," arXiv:2103.16193, 2021.',
    'B. McFee et al., "librosa: Audio and music signal analysis in Python," in *Proc. 14th Python in Science Conf.*, 2015, pp. 18–25.',
  ].map((r, i) => {
    // başlık (tırnak içi) kaynağın web sayfasına gömülü bağlantıdır; ham adres yazılmaz
    const m = r.match(/^(.*?)(".*?,?")(.*)$/);
    return new Paragraph({ alignment: AlignmentType.LEFT, spacing: { after: 60, line: 240, lineRule: LineRuleType.AUTO }, indent: { left: 567, hanging: 567 },
      tabStops: [{ type: TabStopType.LEFT, position: 567 }],
      children: [new Bookmark({ id: `kaynak_${i + 1}`, children: [new TextRun({ text: `[${i + 1}]`, font: FONT })] }), new TextRun({ text: '\t', font: FONT }),
        ...runs(m[1], {}, false), new ExternalHyperlink({ link: KAYNAK_URL[i], children: [new TextRun({ text: m[2], font: FONT, color: '000000' })] }),
        ...runs(m[3], {}, 'url')] });
  }),
];

const doc = new Document({
  creator: 'Mustafa Çağatay Özdem', title: 'Log-Mel Tabanlı Ses Analizi ve CNN-BiLSTM-CTC ile Metne Dönüştürme',
  styles: {
    default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 240, lineRule: LineRuleType.AUTO } } } },
    paragraphStyles: [1, 2, 3].map((n) => ({ id: `Heading${n}`, name: `Heading ${n}`, basedOn: 'Normal', next: 'Normal', quickFormat: true,
      run: { font: FONT, size: 24, bold: true, color: '000000' }, paragraph: { spacing: { before: 140, after: 80 }, keepNext: true, outlineLevel: n - 1 } })),
  },
  numbering: { config: [{ reference: 'madde', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] }) },
    children: [...cover, ...toc, ...body],
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log(OUT); });
