// נוסח הודעות השגיאה שאושר בהדמיה. במערכת הן נכתבות ב-he.json.
// ---- field checks: one place for every screen
const TZ = (v) => { const s = String(v).trim(); if (!/^\d{5,9}$/.test(s)) return false; const d = s.padStart(9, '0'); let t = 0; for (let i = 0; i < 9; i += 1) { let n = +d[i] * (i % 2 + 1); if (n > 9) n -= 9; t += n; } return t > 0 && t % 10 === 0; };
const MIN = (v) => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(v).trim()); return m && +m[1] < 24 && +m[2] < 60 ? +m[1] * 60 + +m[2] : -1; };
const RULES = {
name: (v) => /^[A-Za-z\u0590-\u05FF][A-Za-z\u0590-\u05FF'"׳״.\- ]*$/.test(v) && v.length <= 50 ? '' : 'אפשר לכתוב רק אותיות, עד 50 תווים',
text: (v) => v.length <= 100 ? '' : 'עד 100 תווים',
tz: (v) => TZ(v) ? '' : 'מספר תעודת הזהות לא תקין. צריך 9 ספרות',
newtz: (v, el) => { const id = v.padStart(9, '0'); if (id === el.dataset.own) return ''; const w = [...W, ...OFF].find((x) => x.id === id); return !w ? '' : w.st === 'לא פעילה' ? 'תעודת הזהות הזאת כבר רשומה: ' + w.n + ', לא פעילה. אפשר להחזיר אותה לעבודה בכרטיס שלה' : 'תעודת הזהות הזאת כבר רשומה: ' + w.n; },
newgarden: (v) => G.some((g) => g.n === v) ? 'כבר יש גן בשם הזה' : '',
tel: (v) => /^0([23489]|[57]\d)-?\d{7}$/.test(v.replace(/\s/g, '')) ? '' : 'מספר הטלפון לא תקין. לדוגמה: 050-1234567',
mail: (v) => /^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/.test(v) ? '' : 'כתובת המייל לא תקינה. לדוגמה: name@example.com',
dig: (v) => /^\d+$/.test(v) ? '' : 'אפשר לכתוב רק ספרות',
user: (v) => /^[A-Za-z0-9._-]{3,30}$/.test(v) ? '' : 'אותיות באנגלית וספרות, בין 3 ל-30 תווים',
time: (v) => MIN(v) < 0 ? 'השעה לא תקינה. לדוגמה: 7:30' : MIN(v) % 5 ? 'רק בקפיצות של 5 דקות' : '',
hours: (v) => { if (v === 'לפי המשמרת') return ''; const p = v.split('-'); return p.length === 2 && MIN(p[0]) >= 0 && MIN(p[1]) > MIN(p[0]) ? '' : 'השעות לא תקינות. לדוגמה: 8:00-12:30'; },
pw: (v) => v.length >= 10 ? '' : 'הסיסמה צריכה להיות באורך 10 תווים לפחות',
past: (v) => v < '2027-01-13' && v > '1930-01-01' ? '' : 'התאריך צריך להיות בעבר',
future: (v) => v >= '2027-01-13' ? '' : 'התאריך כבר עבר',
after: (v, el) => { const p = prev(el); if (!p || !p.value) return ''; const d = el.type === 'date'; return d ? (v >= p.value ? '' : 'התאריך צריך להיות אחרי תאריך ההתחלה') : (MIN(v) > MIN(p.value) ? '' : 'שעת הסיום צריכה להיות אחרי ההתחלה'); },
same: (v, el) => { const p = prev(el); return p && p.value === v ? '' : 'הסיסמאות לא זהות'; }
};
const scopeOf = (el) => el.closest('form,[role=dialog],.box,section.card,main') || document.body;
const fieldsIn = (box) => [...box.querySelectorAll('input,select,textarea')].filter((x) => (x.offsetParent || x.type === 'file') && !x.disabled && (x.required || x.dataset.v || x.dataset.all));
const prev = (el) => { const l = [...scopeOf(el).querySelectorAll('input')].filter((x) => x.type === el.type && x.offsetParent && (el.type === 'date' || x.dataset.v)); return l[l.indexOf(el) - 1]; };
const problem = (el) => {
const v = (el.value || '').trim(); let need = el.required;
if (el.dataset.all && !need) need = [...scopeOf(el).querySelectorAll('[data-all]')].some((x) => !x.dataset.soft && x.value.trim());
if (!v) return need ? el.dataset.msg || (el.tagName === 'SELECT' || el.type === 'date' ? 'צריך לבחור' : 'צריך למלא את השדה הזה') : '';
for (const r of (el.dataset.v || '').split(' ')) { if (!r) continue; const m = /^num:(\d+)-(\d+)$/.exec(r); const e = m ? (/^\d+$/.test(v) && +v >= +m[1] && +v <= +m[2] ? '' : 'צריך מספר בין ' + m[1] + ' ל-' + m[2]) : RULES[r] ? RULES[r](v, el) : ''; if (e) return e; }
return '';
};
const mark = (el, text) => {
const host = el.closest('.lb') || (el.type === 'file' ? el.closest('label').parentElement : el.parentElement); let n = [...host.children].find((x) => x.className === 'err' && x.dataset.f === (el.dataset.k || ''));
if (!text) { if (el.getAttribute('aria-invalid')) { el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby'); } if (n) n.remove(); return true; }
if (!el.dataset.k) el.dataset.k = 'k' + Math.random().toString(36).slice(2, 8);
if (!n) { n = document.createElement('span'); n.className = 'err'; n.setAttribute('role', 'alert'); n.dataset.f = el.dataset.k; n.id = 'e' + el.dataset.k; host.appendChild(n); }
if (n.textContent !== text) n.textContent = text; el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', n.id); return false;
};
const checkAll = (box) => { const bad = fieldsIn(box).filter((el) => !mark(el, problem(el))); if (bad[0]) { bad[0].focus({ preventScroll: true }); (bad[0].closest('.lb') || bad[0]).scrollIntoView({ block: 'nearest' }); } return !bad.length; };
const VALID = {
click: (e) => { const b = e.target.closest && e.target.closest('button'); if (!b || b.disabled) return; let box = null; if (b.type === 'submit' && b.form) { b.form.noValidate = true; box = b.form; } else if (b.hasAttribute('data-save')) box = scopeOf(b); if (box && !checkAll(box)) { e.preventDefault(); e.stopPropagation(); } },
focusout: (e) => { const el = e.target; if (el.matches && el.matches('input,select,textarea') && el.dataset.v && el.value && el.type !== 'file') mark(el, problem(el)); },
input: (e) => { const el = e.target; if (!el.closest) return; setTimeout(() => scopeOf(el).querySelectorAll('[aria-invalid=true]').forEach((x) => mark(x, problem(x))), 0); },
change: (e) => { const el = e.target; if (el.type !== 'file') return; const f = el.files && el.files[0]; if (!f) return; const mb = +(el.dataset.mb || 10); const ok = (el.accept || '').split(',').some((x) => f.name.toLowerCase().endsWith(x)) || (/\.jpeg$/i.test(f.name) && el.accept.includes('.jpg')); const t = !ok ? 'אפשר לצרף רק ' + el.accept.replace(/\./g, '').split(',').join(', ').toUpperCase() : f.size > mb * 1048576 ? 'הקובץ גדול מדי. עד ' + mb + 'MB' : ''; mark(el, t); if (t) { el.value = ''; e.stopPropagation(); } }
};
