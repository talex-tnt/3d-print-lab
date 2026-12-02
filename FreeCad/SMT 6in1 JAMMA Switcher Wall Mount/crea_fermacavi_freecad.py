"""
Genera fermacavi.FCStd: clip fermacavi da avvitare sul legno, per una decina di cavetti da ~1-1.3 mm, apribile.

Uso:
  "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" crea_fermacavi_freecad.py

Come funziona
- Profilo a "U" coricata (sezione nel piano XZ, i cavi corrono lungo Y): una SPALLA con due ORECCHIE ai lati (Y),
  una vite a legno per orecchia,
  una BASE sotto i cavi e un BRACCIO elastico che passa sopra i cavi, tutti in un'unica fila.
- Il lato opposto alla spalla e' APERTO: in fondo al braccio un LABBRO scende fino a LABBRO_LIBERO sopra la base,
  con le facce dritte, quindi i cavi non escono ne' entrano da soli: la clip resta chiusa.
- Per aprirla si solleva con l'unghia la LINGUETTA che sporge oltre il labbro (3 mm sopra il legno): il braccio si flette di ~2 mm,
  si infilano i cavi di lato, si lascia e il braccio torna giu' da solo.
- Le orecchie stanno ai due lati della spalla e non oltre (X <= FC_PAR), cosi' non intralciano i cavi che escono
  dalla clip; il cacciavite resta fuori dal braccio.

Riferimento: Z = 0 faccia del legno; X = 0 filo esterno della spalla (orecchie verso X negativi, canale verso X positivi);
Y = direzione dei cavi, clip centrata su Y = 0.
"""
import os
import re
import FreeCAD as App
import Part  # noqa: F401

try:
    CARTELLA = os.path.dirname(os.path.abspath(__file__))
except NameError:
    CARTELLA = os.getcwd()
NOME_FILE = os.path.join(CARTELLA, 'fermacavi.FCStd')

PARAMETRI = [
    ('#', 'Cavi'),
    ('N_CAVI', 10.0, 'cavi in fila sotto il braccio'),
    ('CAVO_D', 1.2, 'diametro dei cavi (circa 1 mm o poco piu\')'),
    ('CAVO_GIOCO', 0.2, 'spazio in piu\' per ogni cavo nella larghezza del canale'),
    ('ALTO_GIOCO', 0.6, 'spazio tra cavo e braccio'),
    ('#', 'Clip'),
    ('FC_W', 10.0, 'larghezza lungo i cavi'),
    ('FC_SP', 1.4, 'spessore del braccio (deve flettere ~2 mm per aprire)'),
    ('FC_PAR', 2.0, 'spessore della spalla'),
    ('RACCORDO', 0.5, 'smusso tra spalla e braccio (il braccio non si spezza alla radice)'),
    ('FC_BASE', 1.2, 'spessore della base sotto i cavi'),
    ('LABBRO_L', 1.5, 'larghezza del labbro in fondo al braccio'),
    ('LABBRO_LIBERO', 0.3, 'luce tra labbro e base (minore del cavo: la clip resta chiusa)'),
    ('TAB_L', 2.5, 'linguetta per l\'unghia oltre il labbro'),
    ('TAB_SMUSSO', 1.5, 'smusso a 45 gradi sotto la linguetta (si stampa senza supporti)'),
    ('FC_PIEDE', 3.0, 'spessore delle orecchie'),
    ('ORECCHIA_W', 9.0, 'sporgenza di ogni orecchia di lato (lungo Y)'),
    ('VITE_X', -2.0, 'X delle viti (filo esterno spalla = 0)'),
    ('ORLO', 1.0, 'materiale intorno alla svasatura'),
    ('VITE_D', 3.6, 'foro vite a legno (viti da 3-3.5 mm)'),
    ('SVASO_D', 7.0, 'svasatura vite'),
]

DERIVATI = [
    ('#', 'Derivati (non modificare)'),
    ('CANALE', 'N_CAVI * (CAVO_D + CAVO_GIOCO)', 'larghezza utile del canale'),
    ('Z_BRACCIO', 'FC_BASE + CAVO_D + ALTO_GIOCO', 'sotto del braccio'),
    ('X_LABBRO', 'FC_PAR + CANALE', 'filo interno del labbro'),
    ('X_BASE', 'X_LABBRO + LABBRO_L', 'fine della base (filo esterno del labbro)'),
    ('X_FINE', 'X_BASE + TAB_L', 'fine del braccio (punta della linguetta)'),
    ('VITE_Y', 'FC_W / 2 + ORECCHIA_W / 2', 'Y delle viti (+ e -)'),
    ('X_RETRO', 'VITE_X - SVASO_D / 2 - ORLO', 'retro di spalla e orecchie'),
]

if 'fermacavi' in App.listDocuments():
    App.closeDocument('fermacavi')
doc = App.newDocument('fermacavi')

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


def cil(nome, x, y, z, d, h, asse=None):
    o = doc.addObject('Part::Cylinder', nome)
    o.setExpression('Radius', E('(%s) / 2' % d))
    o.setExpression('Height', E(h))
    if asse:
        o.Placement.Rotation = asse
    return _pos(o, x, y, z)


def cono(nome, x, y, z, d1, d2, h):
    o = doc.addObject('Part::Cone', nome)
    o.setExpression('Radius1', E('(%s) / 2' % d1))
    o.setExpression('Radius2', E('(%s) / 2' % d2))
    o.setExpression('Height', E(h))
    return _pos(o, x, y, z)


def trapezio(nome, x0_basso, x1_basso, x0_alto, x1_alto, z0, z1):
    """prisma lungo Y (larghezza FC_W): sezione trapezia, a quota z0 da x0_basso a x1_basso, a quota z1 da x0_alto a x1_alto"""
    o = doc.addObject('Part::Wedge', nome)
    o.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)  # Y locale -> Z, Z locale -> -Y
    for k, v in (('Ymin', z0), ('Ymax', z1), ('Zmin', '-FC_W / 2'), ('Zmax', 'FC_W / 2'),
                 ('Z2min', '-FC_W / 2'), ('Z2max', 'FC_W / 2'),
                 ('Xmin', x0_basso), ('Xmax', x1_basso), ('X2min', x0_alto), ('X2max', x1_alto)):
        o.setExpression(k, E(v))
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


# ---------------------------------------------------------------- fermacavi
Y0, Y1 = '-FC_W / 2', 'FC_W / 2'
Z_TOP = 'Z_BRACCIO + FC_SP'
pieno = fuse('fermacavi_pieno', [
    box('fc_orecchie', 'X_RETRO', 'FC_PAR', '-VITE_Y - ORECCHIA_W / 2', 'VITE_Y + ORECCHIA_W / 2', 0, 'FC_PIEDE'),
    box('fc_spalla', 'X_RETRO', 'FC_PAR', Y0, Y1, 0, Z_TOP),
    box('fc_base', 0, 'X_BASE', Y0, Y1, 0, 'FC_BASE'),
    box('fc_braccio', 0, 'X_FINE', Y0, Y1, 'Z_BRACCIO', Z_TOP),
    trapezio('fc_raccordo', 'FC_PAR - 0.01', 'FC_PAR', 'FC_PAR - 0.01', 'FC_PAR + RACCORDO', 'Z_BRACCIO - RACCORDO', 'Z_BRACCIO + 0.01'),
    trapezio('fc_smusso_tab', 'X_BASE - 0.01', 'X_BASE', 'X_BASE - 0.01', 'X_BASE + TAB_SMUSSO', 'Z_BRACCIO - TAB_SMUSSO', 'Z_BRACCIO + 0.01'),
    box('fc_labbro', 'X_LABBRO', 'X_LABBRO + LABBRO_L', Y0, Y1, 'FC_BASE + LABBRO_LIBERO', 'Z_BRACCIO + 0.01'),
])
viti = []
for i, y in ((1, '-VITE_Y'), (2, 'VITE_Y')):
    viti.append(cil('fc_vite_%d' % i, 'VITE_X', y, -1, 'VITE_D', 'FC_PIEDE + 2'))
    viti.append(cono('fc_svaso_%d' % i, 'VITE_X', y, 'FC_PIEDE - (SVASO_D - VITE_D) / 2',
                     'VITE_D', 'SVASO_D', '(SVASO_D - VITE_D) / 2 + 0.01'))
fermacavi = taglio('fermacavi', pieno, fuse('fermacavi_viti', viti, refine=False))

# ---------------------------------------------------------------- riferimenti (non si stampano)
legno = box('legno', -12, 30, -20, 20, -5, 0)
asse_y = App.Rotation(App.Vector(1, 0, 0), -90)  # Z locale -> +Y
cavi = [cil('cavo_%d' % i, 'FC_PAR + CAVO_GIOCO / 2 + CAVO_D / 2 + %d * (CAVO_D + CAVO_GIOCO)' % i,
            -20, 'FC_BASE + CAVO_D / 2', 'CAVO_D', 40, asse_y) for i in range(10)]
gruppo_cavi = fuse('cavi', cavi, refine=False)
rif = doc.addObject('App::DocumentObjectGroup', 'Riferimenti_non_stampare')
for o in (legno, gruppo_cavi):
    rif.addObject(o)

doc.recompute()
errori = [o.Name for o in doc.Objects if 'Invalid' in o.State or 'Error' in o.State]
assert not errori, 'oggetti in errore: %s' % errori
s = fermacavi.Shape
bb = s.BoundBox
assert s.isValid() and len(s.Solids) == 1, (s.isValid(), len(s.Solids))
q = {a: sh.get(a) for a in TUTTI}
L_braccio = q['X_FINE'] - q['FC_PAR']
APRE = q['CAVO_D'] + 0.6  # quanto si solleva la punta per far passare un cavo sotto il labbro
deform = 3 * q['FC_SP'] * APRE / (2 * L_braccio ** 2) * 100
print('fermacavi ingombro %.1f x %.1f x %.1f mm, volume %.2f cm3; canale %.1f x %.1f mm; '
      'per aprire la punta sale %.1f mm, deformazione alla radice %.1f%% (PLA ok sotto ~1.5%%)' % (
          bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000, q['CANALE'], q['Z_BRACCIO'] - q['FC_BASE'], APRE, deform))
assert q['TAB_SMUSSO'] <= q['Z_BRACCIO'] - q['FC_BASE'] - q['LABBRO_LIBERO'] and q['TAB_SMUSSO'] < q['TAB_L'], 'smusso della linguetta'
assert deform < 1.5, 'braccio troppo rigido/corto: si spezza aprendo'
assert q['LABBRO_LIBERO'] < q['CAVO_D'] - 0.6, 'i cavi escono sotto il labbro'
assert q['Z_BRACCIO'] - q['RACCORDO'] > q['FC_BASE'] + q['CAVO_D'], 'il raccordo tocca i cavi'
assert s.common(gruppo_cavi.Shape).Volume < 1e-6, 'i cavi toccano il fermacavi'
assert s.common(legno.Shape).Volume < 1e-6
assert q['VITE_X'] + q['SVASO_D'] / 2 + 0.5 <= q['FC_PAR'] and q['ORECCHIA_W'] >= q['SVASO_D'] + 1, 'svasatura fuori dall\'orecchia'
assert q['FC_PIEDE'] > (q['SVASO_D'] - q['VITE_D']) / 2 + 0.8, 'piede troppo sottile per la svasatura'

if App.GuiUp:
    fermacavi.ViewObject.ShapeColor = (0.30, 0.45, 0.80)
    legno.ViewObject.ShapeColor = (0.80, 0.65, 0.45); legno.ViewObject.Transparency = 60
    gruppo_cavi.ViewObject.ShapeColor = (0.85, 0.15, 0.15)

doc.saveAs(NOME_FILE)
print('Salvato:', NOME_FILE)

# STL gia' orientato per la stampa: come si monta, orecchie sul piatto. Il braccio e' un ponte dalla spalla al labbro;
# il labbro nasce LABBRO_LIBERO sopra la base (al primo uso si stacca sollevando la linguetta, se ha fatto presa);
# sotto la linguetta lo smusso a 45 gradi. Gli strati sono paralleli al braccio, che flette senza aprirli.
import Mesh
import MeshPart
os.makedirs(os.path.join(CARTELLA, 'stl'), exist_ok=True)
s = fermacavi.Shape.copy()
bb = s.BoundBox
s.translate(App.Vector(-bb.Center.x, -bb.Center.y, -bb.ZMin))
m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.08, Relative=False)
Mesh.Mesh(m).write(os.path.join(CARTELLA, 'stl', 'fermacavi.stl'))
print('STL esportato in', os.path.join(CARTELLA, 'stl'))
