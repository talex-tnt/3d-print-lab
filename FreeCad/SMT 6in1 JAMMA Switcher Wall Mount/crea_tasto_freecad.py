"""
Genera tasto_game_switch.FCStd: linguetta + prolunga per il pulsante "Game Switch" dello switcher.
Lo switch tattile sta sulla faccia di SOPRA di un pannello di legno; si preme da SOTTO attraverso un foro
da 8 mm, coperto sotto da una rete metallica forata. Foto e misure in riferimento/tasto_game_switch/.

Uso:
  "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" crea_tasto_freecad.py

Come funziona
- La PROLUNGA attraversa il foro: sotto appoggia sulla rete, sopra esce dal legno con un'impugnatura zigrinata (GRIP).
  Il gambo (PR_D) e' piu' stretto del foro, quindi tenendola per l'impugnatura la si puo' ruotare e spostare di
  (FORO - PR_D) / 2 per lato. Sotto ha UN perno (PIN_D), fuori asse di PIN_E, che passa in un foro della rete e sporge
  di PIN_FUORI: col dito si sente il tasto. Con PIN_E = 0.9 e lo spostamento di +-1 mm il perno raggiunge ogni punto
  entro 2 mm dal centro del foro, e in una rete a fori sfalsati c'e' sempre un foro entro RETE_PASSO/sqrt(3) = 1.73 mm.
- In cima all'impugnatura un incavo tondo (INC_D) accoglie il quadratino giallo e un perno (PERNO_D) entra nel suo
  mini foro. Lo switch, capovolto, appoggia per gravita' sulla prolunga (non va incollato).
- La LINGUETTA e' un ponticello avvitato al legno con due viti, con uno scivolo tra ogni gamba e il suo piede: le gambe stanno ai lati del corpo dello switch (X),
  i piedini restano liberi sui due lati scoperti (Y). Il ponte e' LG_LIBERO sopra il dorso dello switch: premendo,
  prolunga e switch salgono di LG_LIBERO, lo switch batte contro il ponte e scatta. LG_RIALZO e' la correzione
  trovata al montaggio con le rondelle (il modello da solo era 3.2 mm troppo basso) (corsa ~0.25 mm). Il perno rientra
  di LG_LIBERO + corsa: deve restare minore di PIN_FUORI. Se il legno e' piu' sottile di LG_LIBERO lo switch resterebbe premuto.
- Al montaggio servivano 3.2 mm di rondelle sotto i piedi e poi un tappino da 0.8 sul quadratino: il tappino ora e'
  dentro GRIP_H, le rondelle in LG_RIALZO (3.2 - 0.8).
- Montaggio: prolunga nel foro; la si gira e sposta tenendo l'impugnatura finche' il perno cade in un foro della rete
  (si sente). Switch sopra (quadratino nell'incavo), poi linguetta centrata sullo switch, viti.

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
    ('LEGNO', 18.0, 'spessore pannello nel punto del foro (rimisurato da Alex il 01/12/2026; la foto col calibro sul bordo dava 14.2)'),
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
    ('#', 'Prolunga'),
    ('PR_D', 6.0, 'diametro del gambo: nel foro da 8 si sposta di 1 mm per lato'),
    ('GRIP_D', 10.0, 'diametro impugnatura sopra il legno'),
    ('GRIP_Z0', 1.0, 'distanza impugnatura - legno (a riposo la prolunga appoggia sulla rete, non sul legno)'),
    ('GRIP_H', 5.8, 'altezza impugnatura (5.0 + 0.8 del tappino provato al montaggio il 01/12/2026)'),
    ('GRIP_N', 12.0, 'scanalature dell\'impugnatura'),
    ('INC_D', 6.2, 'incavo tondo che accoglie il quadratino (anche ruotato: diagonale 5.7)'),
    ('INC_P', 1.0, 'profondita\' incavo'),
    ('PERNO_D', 1.2, 'perno di centraggio nel mini foro del quadratino'),
    ('PERNO_L', 0.6, 'lunghezza perno dal fondo dell\'incavo'),
    ('PIN_D', 1.2, 'diametro del perno che passa nella rete'),
    ('PIN_FUORI', 1.5, 'sporgenza del perno oltre la rete'),
    ('PIN_E', 0.9, 'distanza del perno dall\'asse'),
    ('#', 'Linguetta'),
    ('LG_W', 9.0, 'larghezza (lungo Y); i piedini dello switch restano fuori'),
    ('LG_SP', 2.0, 'spessore del ponte sopra lo switch'),
    ('LG_PAR', 2.0, 'spessore delle gambe ai lati dello switch'),
    ('LG_GIOCO', 0.25, 'gioco per lato tra corpo dello switch e gambe'),
    ('LG_LIBERO', 0.4, 'gioco tra dorso dello switch e ponte: lo switch sale di tanto prima di scattare'),
    ('LG_RIALZO', 2.4, 'correzione misurata al montaggio: 2 rondelle (3.2 mm) sotto i piedi, meno 0.8 ora in GRIP_H'),
    ('RAMPA_GIOCO', 0.5, 'distanza tra piede dello scivolo e svasatura della vite'),
    ('LG_L', 38.0, 'lunghezza totale'),
    ('LG_PIEDE', 2.5, 'spessore dei piedi con le viti'),
    ('VITE_X', 14.0, 'distanza viti dal centro'),
    ('VITE_D', 3.6, 'foro vite a legno (viti da 3-3.5 mm)'),
    ('SVASO_D', 7.0, 'svasatura vite'),
]

DERIVATI = [
    ('#', 'Derivati (non modificare)'),
    ('Z_CIMA', 'GRIP_Z0 + GRIP_H', 'cima della prolunga (bordo dell\'incavo)'),
    ('Z_FONDO', '-LEGNO', 'base della prolunga, appoggiata sulla rete'),
    ('Z_FACCIA', 'Z_CIMA - INC_P + ATT_SP', 'faccia dello switch (appoggiato sulla prolunga)'),
    ('Z_PONTE', 'Z_FACCIA + SW_H + LG_LIBERO + LG_RIALZO', 'sotto del ponte della linguetta'),
    ('X_IN', 'SW_L / 2 + LG_GIOCO', 'filo interno delle gambe'),
    ('X_FUORI', 'X_IN + LG_PAR', 'filo esterno delle gambe'),
    ('RAMPA_X', 'VITE_X - SVASO_D / 2 - RAMPA_GIOCO', 'dove lo scivolo incontra il piede'),
    ('PIN_L', 'RETE_SP + PIN_FUORI', 'lunghezza perno'),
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
P_GRIP_N = [r[1] for r in PARAMETRI if r[0] == 'GRIP_N'][0]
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


def scivolo(nome, x_gamba, x_piede, z0, z1):
    """rampa triangolare: base sul piede da x_gamba a x_piede (quota z0), punta contro la gamba a quota z1"""
    o = doc.addObject('Part::Wedge', nome)
    o.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)  # Y locale -> Z, Z locale -> -Y
    for k, v in (('Ymin', z0), ('Ymax', z1), ('Zmin', '-LG_W / 2'), ('Zmax', 'LG_W / 2'),
                 ('Z2min', '-LG_W / 2'), ('Z2max', 'LG_W / 2')):
        o.setExpression(k, E(v))
    o.setExpression('Xmin', E('min(%s; %s)' % (x_gamba, x_piede)))
    o.setExpression('Xmax', E('max(%s; %s)' % (x_gamba, x_piede)))
    o.setExpression('X2min', E(x_gamba))
    o.setExpression('X2max', E(x_gamba))
    return o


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
    scivolo('lg_scivolo_dx', 'X_FUORI', 'RAMPA_X', 'LG_PIEDE - 0.01', 'Z_PONTE + LG_SP'),
    scivolo('lg_scivolo_sx', '-X_FUORI', '-RAMPA_X', 'LG_PIEDE - 0.01', 'Z_PONTE + LG_SP'),
])
viti = []
for s, lato in ((1, 'dx'), (-1, 'sx')):
    viti.append(cil('lg_vite_' + lato, '%d * VITE_X' % s, 0, -1, 'VITE_D', 'LG_PIEDE + 2'))
    viti.append(cono('lg_svaso_' + lato, '%d * VITE_X' % s, 0, 'LG_PIEDE - (SVASO_D - VITE_D) / 2',
                     'VITE_D', 'SVASO_D', '(SVASO_D - VITE_D) / 2 + 0.01'))
linguetta = taglio('linguetta_tasto', pieno, fuse('linguetta_viti', viti, refine=False))

# ---------------------------------------------------------------- prolunga
scan = [cil('pr_scan_%d' % k, '(GRIP_D / 2 + 0.2) * cos(%d * 360 deg / GRIP_N)' % k,
            '(GRIP_D / 2 + 0.2) * sin(%d * 360 deg / GRIP_N)' % k, 'GRIP_Z0 - 1', 1.6, 'GRIP_H + 2')
        for k in range(int(P_GRIP_N))]
pr_pieno = fuse('prolunga_pieno', [
    cil('pr_gambo', 0, 0, 'Z_FONDO', 'PR_D', 'GRIP_Z0 - Z_FONDO + 0.01'),
    cil('pr_impugnatura', 0, 0, 'GRIP_Z0', 'GRIP_D', 'GRIP_H'),
    cil('pr_perno_rete', 'PIN_E', 0, 'Z_FONDO - PIN_L', 'PIN_D', 'PIN_L + 0.01')])
pr_vuoti = fuse('prolunga_vuoti', scan + [cil('pr_incavo', 0, 0, 'Z_CIMA - INC_P', 'INC_D', 'INC_P + 1')], refine=False)
pr_incavo = taglio('prolunga_incavo', pr_pieno, pr_vuoti)
prolunga = fuse('prolunga_tasto', [pr_incavo, cil('pr_perno_centro', 0, 0, 'Z_CIMA - INC_P - 0.01', 'PERNO_D', 'PERNO_L + 0.01')])

# ---------------------------------------------------------------- riferimenti (non si stampano)
legno = taglio('legno', box('legno_pannello', -30, 30, -20, 20, '-LEGNO', 0), cil('legno_foro', 0, 0, '-LEGNO - 1', 'FORO', 'LEGNO + 2'))
rete = box('rete', -30, 30, -20, 20, '-LEGNO - RETE_SP', '-LEGNO')
switch = fuse('switch', [
    box('sw_corpo', '-SW_L / 2', 'SW_L / 2', '-SW_L / 2', 'SW_L / 2', 'Z_FACCIA', 'Z_FACCIA + SW_H'),
    cil('sw_base_tonda', 0, 0, 'Z_FACCIA - ATT_BASE', 'ATT_D', 'ATT_BASE + 0.01'),
    taglio('sw_quadratino', box('sw_stelo', '-STELO / 2', 'STELO / 2', '-STELO / 2', 'STELO / 2', 'Z_FACCIA - ATT_SP', 'Z_FACCIA - ATT_BASE + 0.01'),
           cil('sw_miniforo', 0, 0, 'Z_FACCIA - ATT_SP - 1', 'STELO_FORO', 2.5)),
] + [box('sw_piedino_%d' % i, '%s - 0.4' % x, '%s + 0.4' % x, y0, y1, 'Z_FACCIA + 1', 'Z_FACCIA + SW_H + 3')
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
margine = (q['Z_FACCIA'] - q['ATT_BASE']) - q['Z_CIMA'] - CORSA
sposta = (q['FORO'] - q['PR_D']) / 2
toll = (q['RETE_FORO'] - q['PIN_D']) / 2
portata = q['PIN_E'] + sposta + toll
print('premendo il perno rientra %.2f mm su %.2f; bordo incavo - base tonda a fine corsa %.2f mm; '
      'il perno raggiunge i fori fino a %.2f mm dal centro (serve %.2f); gioco impugnatura-gambe %.2f mm; piedini liberi %.2f mm' % (
          q['LG_LIBERO'] + CORSA, q['PIN_FUORI'], margine, portata, q['RETE_PASSO'] / math.sqrt(3),
          q['X_IN'] - q['GRIP_D'] / 2 - q['LG_GIOCO'], q['SW_L'] / 2 - q['LG_W'] / 2))
assert margine > 0.15, 'a fine corsa la prolunga tocca la base tonda dell\'attuatore'
assert q['INC_D'] > q['STELO'] * math.sqrt(2) + 0.3, 'il quadratino non gira nell\'incavo'
assert portata >= q['RETE_PASSO'] / math.sqrt(3) + 0.1 and q['PIN_E'] - sposta - toll <= 0, 'il perno non raggiunge ogni foro'
assert q['PIN_E'] + q['PIN_D'] / 2 < q['PR_D'] / 2 - 0.3, 'perno troppo vicino al bordo'
assert q['PIN_FUORI'] > q['LG_LIBERO'] + CORSA + 0.3, 'perno troppo corto per arrivare a premere'
assert q['X_IN'] - q['GRIP_D'] / 2 - q['LG_GIOCO'] > 0.4, 'l\'impugnatura tocca le gambe della linguetta'
assert all(linguetta.Shape.common(doc.getObject('sw_piedino_%d' % i).Shape).Volume < 1e-6 for i in range(4)), 'la linguetta tocca i piedini'
assert linguetta.Shape.common(switch.Shape).Volume < 1e-6 and linguetta.Shape.common(prolunga.Shape).Volume < 1e-6, 'collisione'
assert q['PERNO_D'] < q['STELO_FORO'] - 0.3, 'perno di centraggio troppo grosso per il mini foro'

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
#  prolunga capovolta, cima (incavo + perno di centraggio) sul piatto, perno per la rete in alto.
import Mesh
import MeshPart
os.makedirs(os.path.join(CARTELLA, 'stl'), exist_ok=True)
for vecchio in ['staffa_tasto.stl'] + ['%s_%d.stl' % (n, v) for n in ('prolunga_tasto', 'mollettina_tasto', 'tappino_tasto') for v in (1, 2, 3)]:
    if os.path.exists(os.path.join(CARTELLA, 'stl', vecchio)):
        os.remove(os.path.join(CARTELLA, 'stl', vecchio))
for o, gradi in [(linguetta, 90), (prolunga, 180)]:
    s = o.Shape.copy()
    s.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), gradi)
    bb = s.BoundBox
    s.translate(App.Vector(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.08, Relative=False)
    Mesh.Mesh(m).write(os.path.join(CARTELLA, 'stl', o.Name + '.stl'))
print('STL esportati in', os.path.join(CARTELLA, 'stl'))
