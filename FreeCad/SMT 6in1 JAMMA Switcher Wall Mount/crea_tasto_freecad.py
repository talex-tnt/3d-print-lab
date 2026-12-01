"""
Genera tasto_game_switch.FCStd: linguetta + prolunga per il pulsante "Game Switch" dello switcher.
Lo switch tattile sta sulla faccia di SOPRA di un pannello di legno; si preme da SOTTO attraverso un foro
da 8 mm, coperto sotto da una rete metallica forata. Foto e misure in riferimento/tasto_game_switch/.

Uso:
  "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" crea_tasto_freecad.py

Come funziona
- Lo switch (con i fili gia' saldati) si appoggia capovolto sul legno, con l'attuatore giallo dentro il foro.
  La LINGUETTA e' un ponticello che passa sopra il corpo dello switch e si avvita al legno con due viti;
  i piedini restano liberi sui due lati scoperti (lungo Y).
- La PROLUNGA sta nel foro, appoggiata sulla rete: 3 perni sottili (PIN_D) a triangolo equilatero di lato RETE_PASSO
  (tre fori vicini di una rete a fori sfalsati) passano nei fori e sporgono di PIN_FUORI: col dito si sente il tasto.
- In cima alla prolunga un incavo tondo (INC_D) accoglie il quadratino giallo e un perno (PERNO_D) entra nel suo
  mini foro: prolunga e attuatore restano centrati, ma la prolunga puo' ruotare (cosi' i perni seguono la rete).
- A riposo c'e' un gioco ATT_GIOCO tra fondo dell'incavo e quadratino: lo switch non resta mai premuto anche
  se legno o stampa sono un po' fuori misura. Premendo, i perni rientrano di ATT_GIOCO + corsa dello switch
  (~0.25 mm): deve restare minore di PIN_FUORI.
- Montaggio: rete fissata sotto (non stretta), prolunga infilata dall'alto: si sposta un poco la rete finche' i perni
  cadono nei fori, poi si fissa la rete. Switch sopra (il quadratino entra nell'incavo), linguetta, viti.

Riferimento: Z = 0 faccia di sopra del legno, Z = -LEGNO faccia di sotto (rete); asse del foro in X = Y = 0;
linguetta lungo X, piedini dello switch sui lati Y.
"""
import os
import re
import math
import FreeCAD as App
import Part  # noqa: F401

try:
    CARTELLA = os.path.dirname(os.path.abspath(__file__))
except NameError:
    CARTELLA = os.getcwd()
NOME_FILE = os.path.join(CARTELLA, 'tasto_game_switch.FCStd')

PARAMETRI = [
    ('#', 'Mobile e rete'),
    ('LEGNO', 14.2, 'spessore pannello (misurato col calibro)'),
    ('FORO', 8.0, 'foro nel legno'),
    ('RETE_SP', 1.0, 'spessore rete metallica (DA VERIFICARE)'),
    ('RETE_FORO', 1.5, 'diametro fori della rete'),
    ('RETE_PASSO', 3.0, 'interasse tra fori vicini della rete (fori sfalsati a 60 gradi, dalla foto)'),
    ('#', 'Switch tattile (misure col calibro: lato 0.449 in, spessore 0.12 in; il resto dalla foto)'),
    ('SW_L', 11.4, 'lato del corpo'),
    ('SW_H', 3.05, 'spessore del corpo senza attuatore'),
    ('ATT_D', 6.65, 'diametro base tonda dell\'attuatore giallo'),
    ('ATT_BASE', 0.25, 'sporgenza della base tonda dal corpo (dalla foto)'),
    ('ATT_SP', 1.85, 'sporgenza totale attuatore dal corpo, cima del quadratino (dalla foto, DA VERIFICARE)'),
    ('STELO', 4.05, 'lato del quadratino giallo'),
    ('STELO_FORO', 1.7, 'mini foro al centro del quadratino'),
    ('ATT_GIOCO', 0.4, 'gioco a riposo tra prolunga (fondo incavo) e cima del quadratino'),
    ('#', 'Prolunga'),
    ('PR_D', 7.4, 'diametro (nel foro da 8)'),
    ('INC_D', 6.2, 'incavo tondo che accoglie il quadratino (anche ruotato: diagonale 5.7)'),
    ('INC_P', 1.0, 'profondita\' incavo'),
    ('PERNO_D', 1.2, 'perno di centraggio nel mini foro del quadratino'),
    ('PERNO_L', 0.8, 'lunghezza perno dal fondo dell\'incavo'),
    ('PIN_D', 1.0, 'diametro perni che passano nella rete'),
    ('PIN_FUORI', 1.5, 'sporgenza dei perni oltre la rete'),
    ('#', 'Linguetta'),
    ('LG_W', 9.0, 'larghezza (lungo Y); i piedini dello switch restano fuori'),
    ('LG_SP', 2.0, 'spessore del ponte sopra lo switch'),
    ('LG_PAR', 2.0, 'spessore delle gambe ai lati dello switch'),
    ('LG_GIOCO', 0.25, 'gioco per lato tra corpo dello switch e gambe'),
    ('LG_SERRA', 0.1, 'il ponte e\' piu\' basso del corpo di questo, cosi\' tiene lo switch premuto sul legno'),
    ('LG_L', 38.0, 'lunghezza totale'),
    ('LG_PIEDE', 2.5, 'spessore dei piedi con le viti'),
    ('VITE_X', 14.0, 'distanza viti dal centro'),
    ('VITE_D', 3.6, 'foro vite a legno (viti da 3-3.5 mm)'),
    ('SVASO_D', 7.0, 'svasatura vite'),
]

DERIVATI = [
    ('#', 'Derivati (non modificare)'),
    ('Z_CIMA', '-ATT_SP - ATT_GIOCO + INC_P', 'cima della prolunga (bordo dell\'incavo)'),
    ('Z_FONDO', '-LEGNO', 'base della prolunga, appoggiata sulla rete'),
    ('Z_PONTE', 'SW_H - LG_SERRA', 'sotto del ponte della linguetta'),
    ('X_IN', 'SW_L / 2 + LG_GIOCO', 'filo interno delle gambe'),
    ('PIN_L', 'RETE_SP + PIN_FUORI', 'lunghezza perni'),
    ('PIN_R', 'RETE_PASSO / sqrt(3)', 'raggio del triangolo dei perni'),
]

if 'tasto_game_switch' in App.listDocuments():
    App.closeDocument('tasto_game_switch')
doc = App.newDocument('tasto_game_switch')

sh = doc.addObject('Spreadsheet::Sheet', 'Parametri')
sh.set('A1', 'Parametro'); sh.set('B1', 'Valore (mm)'); sh.set('C1', 'Note')
sh.setStyle('A1:C1', 'bold')
riga = 1
for r in PARAMETRI + DERIVATI:
    riga += 1
    if r[0] == '#':
        riga += 1
        sh.set('A%d' % riga, r[1]); sh.setStyle('A%d' % riga, 'bold')
        continue
    alias, val, nota = r
    sh.set('A%d' % riga, alias)
    sh.set('B%d' % riga, repr(float(val)) if not isinstance(val, str) else '=' + val)
    sh.setAlias('B%d' % riga, alias)
    sh.set('C%d' % riga, "'" + nota)
sh.setColumnWidth('A', 110); sh.setColumnWidth('C', 520)
doc.recompute()

TUTTI = [r[0] for r in PARAMETRI + DERIVATI if r[0] != '#']
ALIAS_RE = re.compile(r'\b(' + '|'.join(sorted(TUTTI, key=len, reverse=True)) + r')\b')


def E(s):
    return ALIAS_RE.sub(lambda m: 'Parametri.' + m.group(1), str(s))


def _pos(o, x, y, z):
    o.setExpression('Placement.Base.x', E(x))
    o.setExpression('Placement.Base.y', E(y))
    o.setExpression('Placement.Base.z', E(z))
    return o


def box(nome, x0, x1, y0, y1, z0, z1):
    o = doc.addObject('Part::Box', nome)
    o.setExpression('Length', E('(%s) - (%s)' % (x1, x0)))
    o.setExpression('Width', E('(%s) - (%s)' % (y1, y0)))
    o.setExpression('Height', E('(%s) - (%s)' % (z1, z0)))
    return _pos(o, x0, y0, z0)


def cil(nome, x, y, z, d, h):
    o = doc.addObject('Part::Cylinder', nome)
    o.setExpression('Radius', E('(%s) / 2' % d))
    o.setExpression('Height', E(h))
    return _pos(o, x, y, z)


def cono(nome, x, y, z, d1, d2, h):
    o = doc.addObject('Part::Cone', nome)
    o.setExpression('Radius1', E('(%s) / 2' % d1))
    o.setExpression('Radius2', E('(%s) / 2' % d2))
    o.setExpression('Height', E(h))
    return _pos(o, x, y, z)


def fuse(nome, forme, refine=True):
    o = doc.addObject('Part::MultiFuse', nome)
    o.Shapes = forme
    o.Refine = refine
    for f in forme:
        f.Visibility = False
    return o


def taglio(nome, base, attrezzo):
    o = doc.addObject('Part::Cut', nome)
    o.Base, o.Tool, o.Refine = base, attrezzo, True
    base.Visibility = attrezzo.Visibility = False
    return o


# ---------------------------------------------------------------- linguetta (ponticello sopra lo switch)
Y0, Y1 = '-LG_W / 2', 'LG_W / 2'
pieno = fuse('linguetta_pieno', [
    box('lg_ponte', '-(X_IN + LG_PAR)', 'X_IN + LG_PAR', Y0, Y1, 'Z_PONTE', 'Z_PONTE + LG_SP'),
    box('lg_gamba_sx', '-(X_IN + LG_PAR)', '-X_IN', Y0, Y1, 0, 'Z_PONTE'),
    box('lg_gamba_dx', 'X_IN', 'X_IN + LG_PAR', Y0, Y1, 0, 'Z_PONTE'),
    box('lg_piede_sx', '-LG_L / 2', '-X_IN', Y0, Y1, 0, 'LG_PIEDE'),
    box('lg_piede_dx', 'X_IN', 'LG_L / 2', Y0, Y1, 0, 'LG_PIEDE'),
])
viti = []
for s, lato in ((1, 'dx'), (-1, 'sx')):
    viti.append(cil('lg_vite_' + lato, '%d * VITE_X' % s, 0, -1, 'VITE_D', 'LG_PIEDE + 2'))
    viti.append(cono('lg_svaso_' + lato, '%d * VITE_X' % s, 0, 'LG_PIEDE - (SVASO_D - VITE_D) / 2',
                     'VITE_D', 'SVASO_D', '(SVASO_D - VITE_D) / 2 + 0.01'))
linguetta = taglio('linguetta_tasto', pieno, fuse('linguetta_viti', viti, refine=False))

# ---------------------------------------------------------------- prolunga
perni = []
for i, ang in enumerate((90, 210, 330)):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    perni.append(cil('pr_perno_%d' % (i + 1), 'PIN_R * %.6f' % c, 'PIN_R * %.6f' % s,
                     'Z_FONDO - PIN_L', 'PIN_D', 'PIN_L + 0.01'))
pr_pieno = fuse('prolunga_pieno', [cil('pr_gambo', 0, 0, 'Z_FONDO', 'PR_D', 'Z_CIMA - Z_FONDO')] + perni)
pr_incavo = taglio('prolunga_incavo', pr_pieno, cil('pr_incavo', 0, 0, 'Z_CIMA - INC_P', 'INC_D', 'INC_P + 1'))
prolunga = fuse('prolunga_tasto', [pr_incavo, cil('pr_perno_centro', 0, 0, 'Z_CIMA - INC_P - 0.01', 'PERNO_D', 'PERNO_L + 0.01')])

# ---------------------------------------------------------------- riferimenti (non si stampano)
legno = taglio('legno', box('legno_pannello', -30, 30, -20, 20, '-LEGNO', 0), cil('legno_foro', 0, 0, '-LEGNO - 1', 'FORO', 'LEGNO + 2'))
rete = box('rete', -30, 30, -20, 20, '-LEGNO - RETE_SP', '-LEGNO')
switch = fuse('switch', [
    box('sw_corpo', '-SW_L / 2', 'SW_L / 2', '-SW_L / 2', 'SW_L / 2', 0, 'SW_H'),
    cil('sw_base_tonda', 0, 0, '-ATT_BASE', 'ATT_D', 'ATT_BASE + 0.01'),
    taglio('sw_quadratino', box('sw_stelo', '-STELO / 2', 'STELO / 2', '-STELO / 2', 'STELO / 2', '-ATT_SP', '-ATT_BASE + 0.01'),
           cil('sw_miniforo', 0, 0, '-ATT_SP - 1', 'STELO_FORO', 2.5)),
] + [box('sw_piedino_%d' % i, '%s - 0.4' % x, '%s + 0.4' % x, y0, y1, 1.0, 'SW_H + 3')
     for i, (x, y0, y1) in enumerate(((-2.5, 'SW_L / 2', 'SW_L / 2 + 0.7'), (2.5, 'SW_L / 2', 'SW_L / 2 + 0.7'),
                                      (-2.5, '-(SW_L / 2 + 0.7)', '-SW_L / 2'), (2.5, '-(SW_L / 2 + 0.7)', '-SW_L / 2')))],
    refine=False)
rif = doc.addObject('App::DocumentObjectGroup', 'Riferimenti_non_stampare')
for o in (legno, rete, switch):
    rif.addObject(o)

doc.recompute()
errori = [o.Name for o in doc.Objects if 'Invalid' in o.State or 'Error' in o.State]
assert not errori, 'oggetti in errore: %s' % errori
for o in (linguetta, prolunga):
    s = o.Shape
    bb = s.BoundBox
    assert s.isValid() and len(s.Solids) == 1, (o.Name, s.isValid(), len(s.Solids))
    print('%-16s ingombro %5.1f x %5.1f x %5.1f mm  volume %5.2f cm3' % (
        o.Name, bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000))
q = {a: sh.get(a) for a in TUTTI}
CORSA = 0.3  # corsa dello switch, con margine
margine = -q['ATT_BASE'] - (q['Z_CIMA'] + q['ATT_GIOCO'] + CORSA)
dentro = q['PERNO_L'] - q['ATT_GIOCO']
print('gioco a riposo %.2f mm, bordo prolunga - base tonda a fine corsa %.2f mm, perno nel mini foro a riposo %.2f mm, '
      'perni oltre la rete %.2f mm, piedini liberi per %.2f mm' % (
          q['ATT_GIOCO'], margine, dentro, q['PIN_FUORI'], q['SW_L'] / 2 - q['LG_W'] / 2))
assert margine > 0.15, 'a fine corsa la prolunga tocca la base tonda dell\'attuatore'
assert dentro > 0.2, 'il perno non entra nel mini foro'
assert q['INC_D'] > q['STELO'] * math.sqrt(2) + 0.3, 'il quadratino non gira nell\'incavo'
assert q['PIN_FUORI'] > q['ATT_GIOCO'] + CORSA + 0.3, 'perni troppo corti per arrivare a premere'
assert all(linguetta.Shape.common(doc.getObject('sw_piedino_%d' % i).Shape).Volume < 1e-6 for i in range(4)), 'la linguetta tocca i piedini'

if App.GuiUp:
    linguetta.ViewObject.ShapeColor = (0.30, 0.45, 0.80)
    prolunga.ViewObject.ShapeColor = (0.90, 0.75, 0.15)
    legno.ViewObject.ShapeColor = (0.80, 0.65, 0.45); legno.ViewObject.Transparency = 60
    rete.ViewObject.ShapeColor = (0.1, 0.1, 0.1); rete.ViewObject.Transparency = 70
    switch.ViewObject.ShapeColor = (0.15, 0.15, 0.15)

doc.saveAs(NOME_FILE)
print('Salvato:', NOME_FILE)

# STL gia' orientati per la stampa:
#  linguetta di fianco (profilo a cappello sul piatto: niente sbalzi, strati paralleli al profilo);
#  prolunga capovolta, cima (incavo + perno di centraggio) sul piatto, perni per la rete in alto: usare un brim.
import Mesh
import MeshPart
os.makedirs(os.path.join(CARTELLA, 'stl'), exist_ok=True)
for vecchio in ('staffa_tasto.stl',):
    if os.path.exists(os.path.join(CARTELLA, 'stl', vecchio)):
        os.remove(os.path.join(CARTELLA, 'stl', vecchio))
for o, gradi in ((linguetta, 90), (prolunga, 180)):
    s = o.Shape.copy()
    s.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), gradi)
    bb = s.BoundBox
    s.translate(App.Vector(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.08, Relative=False)
    Mesh.Mesh(m).write(os.path.join(CARTELLA, 'stl', o.Name + '.stl'))
print('STL esportati in', os.path.join(CARTELLA, 'stl'))
