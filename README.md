# Web de Minta Cafè

Web estàtic per publicitar **Circell**, **Confitura**, **Vitrall**, **Planxa** i **Finestreta** (iPhone),
**Ploma**, **Segell** i **Brillantor** (Mac), i **Vistes** (Apple TV i iPad). Sense dependències, sense build,
sense fonts externes: HTML, CSS i JS a mà. Les apps no tenen versió de prova, així que **la demo és la
web**: tot el que es pot provar aquí és el de debò, tret de quantitat.

## Com està feta la portada

D'amunt a avall:

0. **L'aparador** (`.aparador`), just sota el títol: les pantalles de debò de les nou apps, una al
   costat de l'altra, com en un aparador, que es desplacen a poc a poc cap a l'esquerra i tornen a
   començar (20 punts per segon, `SPEED` a `app.js`). S'aturen sota el ratolí o si un enllaç seu té
   el focus; un dit, el trackpad o les fletxes (només amb ratolí) les prenen, i tornen a moure's
   3,5 s després de deixar-les; el botonet de sota les atura del tot. Amb «menys moviment» no es
   mou mai. Mentre llisca es mou la cinta (`transform`); quan la prens, aquell desplaçament passa a
   ser el de la pista, perquè no salti res. Les imatges són a `assets/aparador/`, de les captures de
   la botiga (`Screenshots/AppStore-*`), reduïdes a WebP; les finestres de Mac, retallades amb les
   seves cantonades. (David, 7/11: un carrusel dels d'abans que passa d'un en un, no; que es
   desplaci a poc a poc, sí.)
1. **La carta** (`.carta`). Totes les apps d'un cop d'ull, com la carta d'un cafè, en tres grups:
   jocs per a iPhone, eines per al Mac, per a la tele. Cada plat és la icona de l'app, el nom, la
   frase i, si és el cas, «aviat» i «juga-hi aquí» / «prova-la aquí». Un clic porta al seu panell.
2. **El moll** (`.dock`, a la capçalera). Les nou icones, per saltar a qualsevol app des de qualsevol
   lloc. Surt quan la carta ja no es veu (`has-dock`, a `app.js`) i l'app que tens a la pantalla porta
   un anell de menta. A `privacy.html` hi és sempre, i hi porta (`index.html#app`).
3. **Els capítols** (`.chapter`): «Jocs per a iPhone», «Eines per al Mac», «Per a la tele i l'iPad». El
   que val per a tots els jocs (mode nit, català i anglès, res que et reclami) es diu un cop aquí i no a
   cada joc.
4. **Els panells** (`section.app`). Cada app és en un panell translúcid, el mateix per a totes
   (`--panel`), perquè els capítols quedin clarament a part. El color de cada app és el de la seva
   frase, les xifres i les vinyetes (`--say-<app>`, de dia i de nit, a dalt de `style.css`). Dins:
   icona, nom, què és i el botó de la botiga (més petit, per a qui ja s'ha decidit), la frase, l'art
   i el text (un paràgraf, tres punts i el botó de la botiga una altra vegada).
   En pantalla ampla l'art va a un costat i el text a l'altre, alternant; al mòbil, nom, frase, art
   i text. (Abans cada app tenia una franja del seu color; David, 7/11: «millor sense».)
5. **El compromís**, **Al foc** i el peu.

L'art de cada app:

| App | Què s'hi veu | D'on surt |
|---|---|---|
| Circell | un tauler 4×4 jugable | `app.js`: arbre d'expansió aleatori, sempre té solució |
| Confitura | la captura del joc, i de tant en tant una fruita obre els ulls, dues de iguals es miren o una badalla | `confitura-faces.js`, amb la imatge sense cares del mateix fotograma (vegeu més avall) |
| Vitrall | cinc finestres jugables, de les primeres del joc | `vitrall.js` i `vitrall.css` (vegeu més avall) |
| Planxa, Finestreta | captures del director del joc | `assets/<app>-dia.jpg` i `-nit.jpg` |
| Ploma | la finestra dibuixada en SVG, i un botó que la torna a obrir en el temps que triga de debò | `app.js`, `PLOMA_LAUNCH_MS` |
| Segell | la finestra, amb el requadre de signatura que dibuixa l'app | SVG a `index.html` |
| Brillantor | una foto fosca i el control de l'app, amb la correcció de gamma de debò | `app.js` |
| Vistes | dues captures de l'Apple TV en un marc de tele | `assets/vistes-*.jpg` |

Les captures de dia i de nit van amb `<picture>`: la de nit quan el navegador va en mode fosc. Surten
dels directors de captures de cada joc (mida de 6,3 polzades, reduïdes a 600 px d'amplada).

Segell: el requadre de la signatura és el que dibuixa l'app (`Features/Signing/SignatureAppearance.swift`
del repositori de Segell, amb els mateixos números per a un requadre de 240 × 84).

Ploma: la finestra té les mides de l'app (Menlo 16 en una graella de 9,633 × 19, el marge de números, el
minimapa de 96, la barra de pestanyes de 32 i la d'estat de 24) i els colors dels temes Minta Light i
Minta Dark de `Core/Theme/Theme.swift`, que d'entrada segueixen el Mac. La nota hi és en anglès i en
català: el CSS amaga la que no toca segons el `lang` de la pàgina.

### La velocitat de la Ploma

És el que més importa de la Ploma, i per això va just sota la frase: tres xifres i d'on surten. Són
les de `Apps/Ploma/Docs/Rendiment.md` (MacBook Pro M1 Max): **0,15 s** de clicar la icona al primer
fotograma amb el text, **0,2 ms** de feina per tecla, **0,19 s** per obrir un fitxer de 146 MB amb
37 MB de memòria. El botó «Torna-la a obrir» amaga la finestra i la torna a ensenyar al cap de
`PLOMA_LAUNCH_MS` (150 ms, a dalt de `app.js`): el que hi veus és el temps de debò. **Si es tornen a
mesurar, canvia les xifres als dos idiomes (`ploma.speed*`) i la constant.**

### El Vitrall jugable

`assets/vitrall.js` i `assets/vitrall.css`, sense res més: es munta a `[data-vitrall-demo]`, dins la
pantalla del telèfon (`.phone__screen--live`), i ho dibuixa tot ell (la paret, els números, el
vitrall, el botó Pinta/Nota). És un port del joc: les mateixes regles, els mateixos colors i el mateix
dibuix (`WindowArt`, `WallArt`).

Les cinc finestres són nivells del joc, en aquest ordre: **6, 8, 13, 25 i 36**. Cadascuna porta una
idea nova de l'escala del joc (amable, tancar línies amb notes, solapament, abast, bloc), perquè
qualsevol en pugui fer la primera i a la cinquena calgui pensar. Les solucions són les del joc
(`Sources/World/Nonogram.swift` i `Ladder.swift`); si l'escala del joc canvia, cal copiar-les de nou.

### Les cares de la Confitura

La captura de la Confitura és la de debò, i a sobre hi ha un `<canvas>` (`assets/confitura-faces.js`)
que només pinta quan una fruita fa una cara: retalla la mateixa fruita de la imatge sense cares
(`confitura-*-bare.jpg`, el mateix fotograma) i hi dibuixa la cara amb el codi del joc
(`FruitArt.paintExpression`). Quan ningú no fa res, el llenç és buit i es veu la captura tal qual. Les
imatges i les posicions de cada fruita surten del director `-ConfituraWebStill` del joc.

Res de tot això es fa si el navegador demana poc moviment (`prefers-reduced-motion`), ni quan la
secció no es veu.

### La frase i el tiquet

Al peu de la carta hi ha la frase de la casa: «Si el cafè t'agrada, demà el tornes a pagar. **Si el
joc t'agrada, ja és teu.**» La carta no porta preus, a posta: s'haurien de mantenir i l'embruten. A
«Com venem les coses» hi ha un sol tiquet, centrat i amb les regles a sota: el que costa un joc de
debò (el Vitrall, `data-receipt="vitrall"`, perquè un «joc sencer, 3 €» genèric feia pensar que tot
val 3) i el que no (la versió sense anuncis, les compres de dins, les actualitzacions, la família fins
a sis: 0), la frase de la casa, «Gràcies. Torna quan vulguis.», i que si no és el teu cafè pots
demanar a Apple que et torni els diners (`reportaproblem.apple.com`: a la UE i al Regne Unit són 14
dies sense explicacions; a la resta ho decideix Apple, per això diu «pots demanar»).

El preu del tiquet surt en la moneda de qui mira, sense dir mai el país: l'endevina per la zona
horària i, si no, per la regió de la llengua del navegador; si no en sap res, euros. `?store=JP`
ensenya el d'una altra botiga. És a `assets/preus.js`, generat per `Eines/preus-web.py` (al
repositori de Minta Cafè) des d'App Store Connect: **cal tornar-lo a generar si canvia el preu dels
jocs**, i `--comprova` el compara amb el que diu la botiga de debò. Sense aquest fitxer no surt el
tiquet: millor cap que un d'equivocat.

La regla «Preu rodó» («res no acaba en .99») és certa a totes les botigues perquè
`Eines/preus-rodons.py` fixa a mà, a App Store Connect, els països on Apple deriva un preu
d'aparador (14,99 zł, 39 kr, 2.990 pesos xilens, 99.000 ₫) a l'esglaó rodó de just a sobre (15 zł,
40 kr, 3.000 pesos, 100.000 ₫). Aquests ja no els mou Apple. Quan surti una app o canviï un preu:
primer `preus-rodons.py --posa` i després `preus-web.py`.

Les regles «Sense anuncis» i «Sense seguiment» diuen que a dins no hi ha codi d'anuncis ni cap
llibreria d'altres, només el nostre codi i el d'Apple. Comprovat el 8/11/2026 a les nou apps (i a
MintaKit): només importen marcs d'Apple, MintaKit i els seus mòduls, i cap no fa servir la xarxa. Si
mai s'hi afegeix una dependència de fora, cal treure-ho.

```
Web/
├── index.html              la pàgina principal
├── privacy.html            política de privadesa (l'App Store en demana una URL)
├── sitemap.xml             les pàgines, en anglès i en català, per als cercadors
├── robots.txt              tot obert, i on és el sitemap
├── assets/
│   ├── style.css           paleta Solarpunk-Mint, sales de cada app, mode clar i fosc
│   ├── app.js              enllaços, idiomes, Circell, Brillantor, Ploma, el moll, el tiquet
│   ├── preus.js            els preus de cada botiga, per al tiquet (generat: no el toquis)
│   ├── vitrall.js / .css   el Vitrall jugable
│   ├── confitura-faces.js  les cares de la Confitura
│   ├── icons/<app>.webp    icones de 192 px, de l'AppIcon de cada app
│   ├── og.png              la imatge d'un enllaç compartit (1200 × 630), feta amb Tools/og.sh
│   └── <app>-dia.jpg, -nit.jpg   captures, de dia i de nit
├── Tools/
│   ├── comprova.py         avisa si l'HTML no diu el mateix que app.js, o app.js que l'App Store
│   └── og.sh, og.html      fan assets/og.png a partir del tiquet
├── .github/workflows/
│   └── comprova.yml        el passa cada dia i a cada push, i avisa per correu si falla
├── CNAME                   domini personalitzat de GitHub Pages
└── .nojekyll               serveix els fitxers tal com són
```

## Afegir una app

1. **Icona**: `assets/icons/<app>.webp`, 192 × 192, de l'`icon-1024.png` de l'AppIcon. Les de Mac
   porten la seva forma i un marge transparent de 100 px: retalla'l (de 100 a 924) abans de reduir-la.
   A l'HTML, `icon--ios` (el navegador l'arrodoneix) o `icon--mac` (ja és rodona).
2. **Un plat a la carta** i **una icona al moll**, a `index.html` i al moll de `privacy.html`.
3. **Un panell**: `<section class="app" id="<app>">`, copiant-ne un de la mateixa plataforma
   (`app--flip` si toca l'art a l'esquerra), i el seu color, `--say-<app>`, de dia i de nit, a dalt
   de `style.css`, més la línia `#<app> { --say: …; }`.
4. **Una pantalla a l'aparador**: una imatge a `assets/aparador/` i el seu `<li class="vitrina">`.
5. **Els textos** als dos idiomes de `app.js`: `<app>.kind`, `.tagline`, `.body`, `.f1`–`.f3`,
   `.caption`, i l'`alt` de les captures. Pensant en qui la voldria, no com una llista de funcions.
6. **L'enllaç de la botiga** a `STORE_LINKS` i als dos botons del panell (mentre no hi sigui, buit
   i `is-soon`: vegeu «Enllaços de l'App Store») i **la fila de privadesa**.
7. **Si és de Mac**, a l'aparador porta la icona a la cantonada: `<img class="vitrina__badge icon
   icon--mac" …>` just després del seu `.vitrina__glass`.
8. **`python3 Tools/comprova.py`**, que avisa si l'HTML no diu el mateix que `app.js`.

## Veure'l en local

```bash
cd Web && python3 -m http.server 8000
```

I obre <http://localhost:8000>. (Dins de Claude Code també hi ha la
configuració `mintacafe-web`, que serveix aquesta carpeta amb
`.claude/serve.js` al port 8766.)

## Forçar la llengua per URL

El web tria la llengua sol (el que vas triar l'últim cop, i si no, el
navegador), però es pot manar des de la URL. Serveix per als enllaços de
suport de l'App Store, o per enviar una pàgina a algú sabent com la veurà.

| Enllaç | Què obre |
|---|---|
| `mintacafe.com/?lang=ca` | portada en català |
| `mintacafe.com/privacy.html?lang=en` | privadesa en anglès |
| `mintacafe.com/ca/` | el mateix que `/?lang=ca` |
| `mintacafe.com/ca/privacy.html` | el mateix que `/privacy.html?lang=ca` |

Qui mana de debò és **`?lang=`**. Les carpetes `ca/` i `en/` són quatre fitxers
d'una línia que hi redirigeixen, perquè GitHub Pages és estàtic i no pot
reescriure rutes. Així el contingut no està duplicat enlloc: hi ha un sol
`index.html` i un sol `privacy.html`.

La llengua demanada per URL es desa, perquè els enllaços interns no porten el
paràmetre i si no es perdria en el primer clic. I el botó CA/EN actualitza
l'adreça, o sigui que copiar-la de la barra ja dona un enllaç que obre la
pàgina tal com la veus. Les demos (Vitrall, Confitura) escolten el mateix canvi
(`langchange`).

⚠️ Si hi afegeixes pàgines noves, recorda fer-ne els dos redirectors a `ca/` i
`en/`, o les rutes boniques donaran 404 per a aquella pàgina, i posar-la a
`sitemap.xml` en les dues llengües (`comprova.py` t'avisa si no hi és).

## Enllaços de l'App Store

Manen els de dalt de tot de `assets/app.js`, a `STORE_LINKS`. Amb la cadena buida, en lloc del botó
surt «Aviat a l'App Store»; quan hi poses una URL, surt el botó. Les de Mac porten `?mt=12`.

L'HTML diu el mateix, perquè sense JavaScript (o abans que s'executi) el botó també porti a la
botiga: cada panell té dos botons, un sota el nom i l'altre al final del text, i tots dos porten
l'`href` de `STORE_LINKS`. Les apps que encara no hi són porten `is-soon` a la caixa (`<div
class="store is-soon" …>`), que amaga el botó i ensenya l'«aviat», i a la carta, «aviat» al costat
del nom (`<small class="dish__soon">`).

Quan surti una app, doncs: l'enllaç a `STORE_LINKS` i als dos botons, fora els dos `is-soon` i fora
l'«aviat» de la carta. Si te'n deixes res, `python3 Tools/comprova.py` t'ho diu.

## Comprovar el web: app.js i l'App Store

```bash
python3 Tools/comprova.py                 # l'HTML amb app.js, i app.js amb l'App Store
python3 Tools/comprova.py --sense-botiga  # només l'HTML amb app.js, sense xarxa
```

Amb JavaScript, `app.js` reescriu la pàgina amb `STORE_LINKS` i l'I18N; sense, es llegeix l'HTML tal
com és, i és també el que llegeixen els cercadors. Si no diuen el mateix, qui no té JavaScript veu
una altra cosa (com el Vitrall, que deia «The app has 300» quan l'I18N ja deia «fins a 8×8»). El
guió mira els `.html` de l'arrel i avisa, amb el fitxer i la línia, de cada botó sense l'enllaç de
`STORE_LINKS` o sense `is-soon`, de cada «aviat» de la carta que ja no toca o que hi falta, i de cada
text, `alt` o `aria-label` que no és el de l'I18N anglès o que no hi és en tots dos idiomes.

I pregunta a l'App Store quines apps nostres es venen: la consulta pública d'Apple
(`itunes.apple.com/lookup` amb el número de desenvolupador), sense claus, de totes les plataformes i
sense haver de saber el número de les que encara no hi són. Avisa si se'n ven alguna que el web no
enllaça, i amb quin enllaç; si `STORE_LINKS` en porta alguna que no es ven o amb un enllaç que no és
el de la botiga, i si una que es ven no té cap botó a l'HTML. Va ser el cas de Vistes: va sortir
sola per a l'Apple TV l'1/12, i el web continuava dient «aviat».

Si una app ja es ven però encara no la vols enllaçar, posa-la a `WAITING`, a dalt de
`Tools/comprova.py`, amb el perquè: el guió l'esmenta cada vegada, sense fallar, i quan l'enllacis,
o si deixa de vendre's, falla perquè la treguis, que no quedi tapant res. Ara hi ha Vistes (David,
15/12): l'Apple TV ja la ven, però el panell diu «Apple TV i iPad», i l'iPad encara no hi és.

Si tot quadra, ho diu i torna 0; si no, torna 1 (i 2 si no sap llegir `app.js` o no pot preguntar
a la botiga).

**Cada dia, tot sol.** Com que una app pot sortir sense que ningú toqui el web (el llançament
automàtic), GitHub el passa cada dia a les 7:17 UTC i a cada push a `main`
(`.github/workflows/comprova.yml`), i si falla, ho avisa per correu. Només al repositori que
publica, no a la còpia. GitHub atura les tasques diàries d'un repositori públic que fa 60 dies que
no es toca (abans n'avisa per correu): si passa, es torna a engegar a la pestanya Actions.

## La política de privadesa

`privacy.html` no ha de créixer amb cada app. Les seccions generals («què
recollim», «tercers», «aquest web»…) **no anomenen cap app**: parlen de «les
nostres apps». El que és de cada app és una fila de la llista de «What stays on
your device» (`<dl class="appdata">`), amb la plataforma al costat del nom.

Afegir una app hi és:

1. una fila nova a `privacy.html`, amb `id` igual a la clau de l'app (així
   `privacy.html#segell` porta a la seva fila);
2. el text de la fila, `privacy.app.<clau>`, als dos idiomes de `assets/app.js`;
3. la seva icona al moll de dalt, com a la portada.

Si una app recull o envia alguna cosa, això ja no és una fila: cal tornar a
escriure les seccions generals, perquè deixarien de ser veritat.

La secció del web (`privacy.p4`) diu que la web només recorda al navegador la
llengua triada (`minta-lang`, a `localStorage`), i res més. `comprova.py`
avisa si algun `.js` o `.html` hi desa res més (una altra clau, galetes,
`sessionStorage`…): si cal, primer es canvia la política, als dos idiomes.

## Les llicències

`licenses.html` (enllaçada al peu de la portada) té una secció per a cada app que porta codi
d'altres, i només aquestes; ara, només Vistes (three.js, earcut i Chromium). Els textos legals hi
van tal com són, en anglès i en un `<pre>`, i surten del mateix `Acknowledgements.txt` que porta
l'app a dins (`Apps/Vistes/Vistes/`): si canvia l'un, ha de canviar l'altre. És l'arxiu de dins de
l'app el que compleix les llicències; la pàgina és perquè es puguin llegir (David, 22/11).

## La imatge per compartir i el sitemap

Quan algú comparteix un enllaç a `mintacafe.com`, surt `assets/og.png` (`og:image` i
`twitter:card` a `index.html`): el tiquet de «Com venem les coses», tal com el dibuixa la pàgina,
amb la tassa i el nom al costat. 1200 × 630, de dia, en anglès i en euros. La fa `Tools/og.sh`, que
obre `Tools/og.html` amb Chrome sense finestra i en fa la captura amb el mateix `style.css`,
`app.js` i `preus.js` del web. **Torna-la a fer si canvia el tiquet, el preu del Vitrall o la marca.**

`sitemap.xml` porta les tres pàgines, cadascuna en anglès i en català (`?lang=ca`), amb les
alternatives `hreflang`. Les carpetes `ca/` i `en/` només hi redirigeixen, i no hi són.
`robots.txt` ho deixa tot obert i diu on és el sitemap, perquè els cercadors el trobin sols.

`google7cb5c139732ac97e.html` és el fitxer amb què **Google Search Console** sap que el web és nostre
(el compte de David, 17/12/2026). **No l'esborris**: Google el torna a mirar, i sense ell deixa de
veure el web com a nostre. No és cap pàgina, i `comprova.py` no el llegeix com una ni el demana al sitemap.

## Desplegar a GitHub Pages

Es publica fent push a `main` del repositori de la web (`env -u GH_TOKEN -u GITHUB_TOKEN`). El fitxer
`CNAME` apunta a `mintacafe.com` i el DNS del domini ja va cap a GitHub. Abans del push,
`python3 Tools/comprova.py`.

## Coses que hi ha per decidir

- **Preus.** No surten escrits enlloc del web (la majoria costen 3 €, la Ploma 5 €), i així no
  s'ha de mantenir per a cada país. El compromís («un sol pagament, preu rodó») sí que hi és.
- **Botons de l'App Store.** Són fets a mà amb la tipografia del web. Apple
  demana el seu *badge* oficial per a la promoció; val la pena
  baixar-lo de l'Apple Marketing Resources i posar-lo al seu lloc.

## Accessibilitat i detalls

- Bilingüe anglès/català amb el botó CA/EN; recorda la tria i, la primera
  vegada, tria segons l'idioma del navegador.
- Mode fosc automàtic (`prefers-color-scheme`).
- Respecta `prefers-reduced-motion`: res es mou sol.
- Sense animacions d'entrada: el que es mou sol és l'aparador, a poc a poc, i les fruites.
- El tauler de Circell del web és jugable de veritat: genera un arbre
  d'expansió aleatori sobre la graella, així sempre té solució.
- El control de Brillantor aplica una correcció de gamma real (filtre SVG
  `feFuncR/G/B type="gamma"`, exponent `1/boost`), exactament el que fa l'app
  a les pantalles.
