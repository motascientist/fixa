// Checks the sample decks in examples/. Run: node tests/examples.test.js
// Every line must import (front and back), every card must have its reverse, the romaji must match
// the app's own romaji → kana converter, and no question may have two possible answers.
const fs = require('fs');
const path = require('path');
const { toKana } = require('../kana.js');

const DIR = path.join(__dirname, '..', 'examples');
const files = fs.readdirSync(DIR, { recursive: true }).filter(f => f.endsWith('.txt')).sort();
const KANA = /[぀-ヿ]/;
let failures = 0;
const fail = msg => { failures++; console.log('FAILED ' + msg); };

for (const rel of files) {
  const katakana = rel.startsWith('katakana');
  const loanwords = rel.includes('loanword');
  const lines = fs.readFileSync(path.join(DIR, rel), 'utf8').split(/\r?\n/).filter(l => l.trim() && !l.startsWith('#'));
  // same columns the app reads: front | back | small line under front | small line under back
  const cards = lines.map(l => l.split('|').map(s => s.trim()));
  const bad = cards.filter(c => !c[0] || !c[1]);
  if (bad.length) fail(`${rel}: ${bad.length} line(s) without front or back`);

  const toRomaji = cards.filter(c => KANA.test(c[0]));
  const toKanaCards = cards.filter(c => !KANA.test(c[0]));
  for (const [kana, romaji] of toRomaji) {
    if (!toKanaCards.some(c => c[0] === romaji && c[1] === kana)) fail(`${rel}: ${kana} → ${romaji} has no reverse card`);
    const exception = loanwords || cards.find(c => c[0] === kana)[3]; // a note marks the deliberate exceptions (ぢ, づ, を)
    if (!exception && toKana(romaji, katakana) !== kana) fail(`${rel}: ${romaji} converts to ${toKana(romaji, katakana)}, not ${kana}`);
  }
  const seen = new Set();
  for (const [front, , sub = ''] of cards) {
    const key = front + '|' + sub;
    if (seen.has(key)) fail(`${rel}: two cards ask "${front}${sub ? ' (' + sub + ')' : ''}"`);
    seen.add(key);
  }
  console.log(`ok     ${rel}: ${cards.length} cards (${toRomaji.length} each way)`);
}
console.log(failures ? `\n${failures} failure(s)` : `\nAll ${files.length} sample decks are consistent.`);
process.exit(failures ? 1 : 0);
