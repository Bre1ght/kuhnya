import re, io, contextlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src = (ROOT / 'gen.py').read_text(encoding='utf-8').split("open('base.js'")[0]
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src, ns)
R = {r['id']: r for r in ns['R']}
fails = 0
def ok(c, m):
    global fails
    if not c: fails += 1
    print(('OK   ' if c else 'FAIL ') + m)

print('== КБЖУ на порцию и по дням ==')
for r in ns['R']:
    if 'n' in r: print(f"  {r['id']:13s} {r['n']}")
WEEK = {'Пн–Пт':['oats','tvorog','chicken_rice','shake','bolognese'],'Сб':['syrniki','tvorog','buck_chicken','shake','fish_potato'],'Вс':['omelet','tvorog','chicken_rice','shake','bolognese']}
for d, ms in WEEK.items():
    s = [sum(R[m]['n'][i] for m in ms) for i in range(4)]
    print(f'  {d:6s} {s}');  ok(3450 <= s[0] <= 3650 and s[2] <= 120, f'{d}: ккал в 3450–3650, жиры ≤ 120')

print('== Мастер-рецепт = сумма заготовок ==')
def amt(rid, name):
    return sum(i[1] for i in R[rid]['ings'] if i[0] == name and i[1] is not None)
M = {i[0]: i[1] for i in R['prep_day']['ings']}
expect = {
 'Куриное филе': amt('chicken_rice','Куриное филе'), 'Овощная смесь замороженная': amt('chicken_rice','Овощная смесь замороженная'),
 'Фарш говяжий (до 15% жира)': amt('bolognese','Фарш говяжий (до 15% жира)'), 'Томаты в собственном соку': amt('bolognese','Томаты в собственном соку'),
 'Лук репчатый': amt('bolognese','Лук репчатый'), 'Морковь': amt('bolognese','Морковь'), 'Чеснок': amt('bolognese','Чеснок'), 'Сыр': amt('bolognese','Сыр'),
 'Яйца': 5*amt('oats','Яйца'), 'Овсяные хлопья': 3*amt('oats','Овсяные хлопья'), 'Молоко 2,5%': 3*amt('oats','Молоко 2,5%'),
 'Арахисовая паста': 3*amt('oats','Арахисовая паста'), 'Мёд': 3*amt('oats','Мёд'),
 'Масло растительное': amt('chicken_rice','Масло растительное') + amt('bolognese','Масло растительное'),
}
for k, v in expect.items(): ok(M.get(k) == v, f'{k}: в мастер-рецепте {M.get(k)}, по рецептам {v}')
ok('Рис' not in M and 'Макароны' not in M, 'риса и макарон в мастер-рецепте нет (варятся перед едой)')

print('== Мастер-рецепт (только будни, 5 порций) ==')
MW = {i[0]: i[1] for i in R['prep_day']['work']['ings']}
expect_w = {
 'Куриное филе': 920, 'Овощная смесь замороженная': 750,
 'Фарш говяжий (до 15% жира)': 625, 'Томаты в собственном соку': 670,
 'Лук репчатый': 2, 'Морковь': 2, 'Чеснок': 3, 'Сыр': 100,
 'Яйца': 10, 'Овсяные хлопья': 300, 'Молоко 2,5%': 900,
 'Арахисовая паста': 45, 'Мёд': 45, 'Масло растительное': 65,
}
for k, v in expect_w.items(): ok(MW.get(k) == v, f'{k} (будни): {MW.get(k)} == {v}')
ok('Рис' not in MW and 'Макароны' not in MW, 'риса и макарон в буднем мастер-рецепте нет')
w_txt = ' '.join(R['prep_day']['work']['steps'])
ok('6 порций' not in w_txt and 'сегодняшн' not in w_txt, 'в шагах на будни нет лишних упоминаний 6 порций и воскресного обеда/ужина')
ok(len(R['prep_day']['work']['steps']) == len(R['prep_day']['steps']), 'число шагов в обоих режимах мастер-рецепта совпадает')
rx_t = re.compile(r'(\d+(?:[.,]\d+)?)(?:\s*[–—-]\s*\d+)?\s*(мин|час)', re.I)
tm_of = lambda steps: [[float(m.group(1).replace(',','.'))*(60 if m.group(2).lower().startswith('час') else 1) for m in rx_t.finditer(s)] for s in steps]
ok(tm_of(R['prep_day']['work']['steps']) == tm_of(R['prep_day']['steps']), 'таймеры в обоих режимах мастер-рецепта совпадают')

print('== Граммовки гарнира в шагах ==')
rice_pp = amt('chicken_rice','Рис') / R['chicken_rice']['serv']; pasta_pp = amt('bolognese','Макароны') / R['bolognese']['serv']
ok(f'{rice_pp:.0f} г' in ' '.join(R['chicken_rice']['steps']), f'рис на порцию {rice_pp:.0f} г указан в шагах')
ok(f'{pasta_pp:.0f} г' in ' '.join(R['bolognese']['steps']), f'макароны на порцию {pasta_pp:.0f} г указаны в шагах')

print('== Таймеры в каждом шаге (как их найдёт приложение — все в шаге) ==')
rx = re.compile(r'(\d+(?:[.,]\d+)?)(?:\s*[–—-]\s*\d+)?\s*(мин|час)', re.I)
for r in ns['R']:
    for k, s in enumerate(r['steps'], 1):
        vals = []
        for m in rx.finditer(s):
            n = float(m.group(1).replace(',', '.')) * (60 if m.group(2).lower().startswith('час') else 1)
            if n > 0 and n not in vals: vals.append(n)
        if vals:
            print(f'  {r["id"]:13s} шаг {k:2d}: {[f"{v:g} мин" for v in vals]}')

print('== Расписание мастер-рецепта ==')
for s in R['prep_day']['steps']:
    t = re.match(r'(\d):(\d\d)\.', s); print('  ', (t.group(0) if t else '   —  '), s[6:90] if t else s[:84])

if fails:
    raise SystemExit(f"AUDIT FAILED: {fails} checks failed")
print("ALL AUDIT CHECKS PASSED")
