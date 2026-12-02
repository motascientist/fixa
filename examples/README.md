# Sample decks

Fixa starts empty: you write your own cards. These files are optional — the whole Japanese syllabary, split into
small steps so you can add one when you are ready for it. Every character comes in both directions: read it
(あ → a) and write it by hand (a → あ).

| Step | Hiragana | Katakana | Characters |
|---|---|---|---|
| 1. Rows a, ka, sa, ta, na | [file](hiragana/1-a-ka-sa-ta-na.txt) | [file](katakana/1-a-ka-sa-ta-na.txt) | 25 |
| 2. Rows ha, ma, ya, ra, wa and n | [file](hiragana/2-ha-ma-ya-ra-wa-n.txt) | [file](katakana/2-ha-ma-ya-ra-wa-n.txt) | 21 |
| 3. Voiced rows ga, za, da, ba, pa | [file](hiragana/3-ga-za-da-ba-pa.txt) | [file](katakana/3-ga-za-da-ba-pa.txt) | 25 |
| 4. Combinations (kya, sha, cha…) | [file](hiragana/4-combinations-kya-sha-cha.txt) | [file](katakana/4-combinations-kya-sha-cha.txt) | 33 |
| 5. Loanword sounds (fa, ti, vu…) and ー | — | [file](katakana/5-loanword-sounds.txt) | 15 |

Romaji is Hepburn (shi, chi, tsu, fu, ji). Where two characters share a romaji (じ and ぢ are both *ji*, ず and づ
both *zu*), the rarer one carries a small line, "da row", so the question has a single answer.

## Import

In the app: **Cards → open a deck (or + New deck) → Add cards → Paste many at once**, then **Open file** with the
downloaded `.txt` — or open the file's *Raw* view, copy all the text and paste it — and tap **Add all**. Lines
starting with `#` are comments and are ignored. Importing the same file twice adds nothing new.

`node tests/examples.test.js` checks every file: each line imports, each card has its reverse, the romaji matches
the app's romaji → kana converter, and no question has two answers.
