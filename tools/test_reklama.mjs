// 22.12.2026: какая реклама встанет «по теме» под каждым прошлым постом каналов. Запуск: node tools/test_reklama.mjs [сколько]
// Смотреть глазами: рядом с ключом показано слово, по которому он выбран. Правила — sait/_kg/ads.js
import fs from 'fs';
import { fileURLToPath } from 'url';
import path from 'path';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait');
const tmp = path.join(fs.mkdtempSync('/tmp/ads-'), 'ads.mjs'); fs.copyFileSync(path.join(S, '_kg/ads.js'), tmp);
const { TOPIC_NEWS, TOPIC_ECON, BEZ_TEMY, est, ROTA, adShort, pickAd } = await import(tmp);
const go = fs.readFileSync(path.join(S, 'functions/go/[key].js'), 'utf8');
const bad = [...new Set([...ROTA.map(r => r[0]), ...TOPIC_NEWS.map(r => r[1]), ...TOPIC_ECON.map(r => r[1])])].filter(k => !new RegExp(`['\\s{]${k}'?:|'${k}'`).test(go) || !adShort(k, (ROTA.find(r => r[0] === k) || [])[1] || pickAd('', '', 0, false, k)[1]));
console.log(bad.length ? 'НЕТ ССЫЛКИ ИЛИ НАДПИСИ: ' + bad : 'у каждой рекламы есть ссылка и надпись');
const n = +process.argv[2] || 200;
const show = (t, T) => BEZ_TEMY.test(t) ? 'круг (без темы)' : T.filter(([re]) => est(re, t)).map(([re, k]) => k).filter((k, i, a) => a.indexOf(k) === i).slice(0, 4).join(', ') || 'круг';
const news = Object.values(JSON.parse(fs.readFileSync(S + '/novosti/_data.json'))).filter(x => x.published).sort((a, b) => Date.parse(b.published) - Date.parse(a.published));
for (const x of news.slice(0, n)) console.log('Н', x.title.slice(0, 90), '→', show((x.title + ' ' + (x.desc || '')).toLowerCase(), TOPIC_NEWS));
for (const x of JSON.parse(fs.readFileSync(S + '/ekonomika/_data.json')).slice(-n)) console.log('Э', x.title.slice(0, 90), '→', show((x.title + ' ' + ((x.paras || [])[0] || '')).toLowerCase(), TOPIC_ECON));
