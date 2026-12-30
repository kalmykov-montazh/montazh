// 29.12.2026 (да Евгения): откуда пришёл покупатель гайда. Метку в кнопку оплаты ставит sait/vis.js (web__<откуда>__<страница>) или sait/pin.js (pin_<пин>),
// Stripe возвращает её в client_reference_id. Текст приходит от браузера человека, поэтому берём только буквы, цифры и дефис.
// Метка группы Facebook — ?src=fbg-<код>. Коды — столбец «Метка» в таблицах «Группы ES — реестр» и «Группы EN — реестр».
// Новую группу сюда дописывать не обязательно: в уведомлении будет её код, имя видно в таблице.
export const GRUPPY = Object.setPrototypeOf({
  nacion: 'nacionalidad española por residencia (49k)', nacion28: 'Nacionalidad Española Por Residencia (28k)', memoria: 'LEY DE MEMORIA DEMOCRÁTICA',
  latval: 'Latinos en Valencia España', venval64: 'Venezolanos en valencia españa (64k)', venval57: 'VENEZOLANOS EN VALENCIA ESPAÑA (57k)', venval43: 'Venezolanos en Valencia España (43k)',
  colval60: 'Colombianos en Valencia España (60k)', colval22: 'Colombianos en Valencia, Empleo (22k)', latesp118: 'Latinos en España (118k)', latesp87: 'Latinos En España oficial (87k)',
  inmig: 'inmigrantes en españa', argesp: 'Argentinos en España', visados: 'visados de residencia en la embajada España',
  latmad137: 'Latinos en Madrid España actual (137k)', cubmad: 'Cubanos en Madrid', argmad: 'Argentinos en Madrid (Oficial)', latmad78: 'Latinos en madrid (78k)', latmad55: 'LATINOS EN MADRID (55k)', colmad: 'Colombianos en Madrid',
  expval92: 'Expats Valencia (92k)', expval3: 'Expats in Valencia (3.5k)', valexp: 'Valencia Expats (64k)', expwork: 'Expats living and working in Valencia', expcom: 'Expats in Community of Valencia', expfire: 'EXPATS IN VALENCIA (57k)',
  newval: 'New in Valencia', britval: 'Brits in Valencia', expfor: 'Expats & Foreigners in Spain', movesp: 'Moving to Spain', moveuk: 'Moving to Spain from UK', amermov4: 'Americans moving to Spain (4k)', amermov31: 'Americans Moving To Spain (31k)',
  britmov: 'British moving to Spain', expjobs: 'Expats, jobs and services in Madrid', expand: 'Expats and Internationals in Andalusia', expali27: 'Expats Foreigners Valencia Alicante (27k)', expali18: 'Expats Living in Spain Alicante', expalm: 'Expats in Almeria', madexp: 'Madrid expats',
}, null);
const SETI = Object.setPrototypeOf({ fbg: 'группы Facebook', fbgroup: 'группы Facebook (общая метка до 29.12)', fb: 'Facebook', fbk: 'Facebook, ответ под комментарием', ytk: 'YouTube, ответ под комментарием', thk: 'Threads, ответ под комментарием', ig: 'Instagram', tt: 'TikTok', yt: 'YouTube', th: 'Threads', tg: 'Telegram', nov: 'Telegram, новости', ek: 'Telegram, экономика', wa: 'WhatsApp',
  bot: 'бот', x: 'X', bs: 'Bluesky', li: 'LinkedIn', pin: 'Pinterest', dm: 'личка', google: 'Google', bing: 'другой поисковик', ai: 'нейросеть', other: 'другой сайт', partner: 'сайт партнёра', direct: 'прямой заход, источник не виден', quora: 'Quora' }, null);
export const gruppaImya = kod => GRUPPY[kod] ? `группа Facebook «${GRUPPY[kod]}»` : `группа Facebook с меткой ${kod}`;
export function otkuda(ref) {
  const t = String(ref || '');
  if (/^tg\d+$/.test(t)) return 'бот в Telegram';
  let m = t.match(/^pin_([A-Za-z0-9_-]{1,120})$/);
  if (m) return 'Pinterest, пин ' + m[1];
  m = t.match(/^web__([a-z0-9_-]{1,40}?)__([A-Za-z0-9-]{1,90})$/);
  if (!m) return '';
  const g = m[1].match(/^fbg-([a-z0-9]{2,20})$/);
  return (g ? gruppaImya(g[1]) : SETI[m[1]] || 'метка ' + m[1]) + ', страница ' + m[2];
}
