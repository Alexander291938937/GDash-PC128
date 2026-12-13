# GDash PC128

Porting 6809E per Thomson MO6 / Olivetti Prodest PC 128. Include motore assembly, cassette K7, convertitore grotte e editor Windows.

## Avvio rapido
Monta GDash_PC128.k7 con BASIC 1.0, riavvolgi e digita LOADM"",,R. Spazio avvia. Frecce muovono Rockford, Spazio con una freccia scava, P pausa, R riavvio, Z cambia vista.

## Build
Su Windows x64 con Python 3 avvia build.bat. asm6809 2.17 è incluso. python check.py controlla i file. editor.bat apre l editor K7.

## Contenuto
Il motore è in game.asm, classic.asm, zoom.asm e sound.asm. caves.py e build.py convertono le raccolte. K7 contiene le cassette classiche e le conversioni aggiuntive in Extra. catalogo.csv riporta conversioni ed esclusioni. Sorgente GDash e licenza MIT sono inclusi.

## Limiti
Test con Theodore PC128 e MO6. Fisica e colori sono approssimati, alcune raccolte ed elementi speciali non sono supportati. Nessun test su hardware fisico e DCMOTO non confermato.

## Anteprime

Schermata del titolo acquisita nell'emulatore Theodore.

![Schermata del titolo](Anteprime/splash.png)

Vista classica della grotta A.

![Grotta A](Anteprime/caveA.png)

Grotta B con la palette viola.

![Grotta B](Anteprime/caveB.png)

Vista panoramica della grotta.

![Vista panoramica](Anteprime/overview.png)

## Hurrican PC128

È disponibile la campagna 6809E a cinque mondi per Olivetti Prodest PC128 / Thomson MO6, con cassetta, sorgenti e anteprime.

[Apri la pagina Hurrican PC128](Hurrican-PC128/README.md)
