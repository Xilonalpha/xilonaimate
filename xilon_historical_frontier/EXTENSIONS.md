# Recertificare prin extensii de frontieră

Baza publicată pentru etapa aceasta este
`f48dc16d7981cf73b3ba76f345b2fe0c55b594d7`: 16 grafuri istorice
rămase, separat de cele 73 active. Nu recapitulăm drept progres cele
două grafuri deja certificate.

O extensie identifică arborele anterior prin digest și citează calea
exactă până la o frunză deschisă. Verificarea originalului reconstruiește
atât calea, cât și cutia cu limitele moștenite. Verificarea extensiei
începe din această cutie, nu din domeniul inițial. Două extensii care
încearcă aceeași frunză sunt respinse. O extensie care lasă descendenți
deschiși nu este o închidere integrală.

Pentru extensii se testează și prefixuri binare de până la 80 de poziții.
Cele 80 de poziții limitează doar câte inegalități de prefix încercăm,
nu valorile exponenților. Limitele inferioare pentru transporturi se
recalculează cu un numitor diadic comun: suma decalajelor finite acoperă
gradul tuturor monomiilor, fiindcă pe orice drum un decalaj apare cel mult
o dată. Astfel, deplasările întregi din evaluarea limitei sunt exacte.
Comparație metodologică, nu premisă:
[Thurber–Clift, Addition chains, vector chains, and efficient computation](https://doi.org/10.1016/j.disc.2020.112200).

Un pachet compact include toate subcelulele care lipseau pentru grafurile
creditate și extensiile necesare, dar nu și rezultatele deja publicate în
etape precedente. Recombinăm părțile numerotate, apoi verificăm independent:

```sh
cat xilon_historical_frontier/extensions/base.xz.part-* > base.xz
cat xilon_historical_frontier/extensions/delta.xz.part-* > delta.xz
python xilon_historical_frontier/verify_extension.py base.xz delta.xz
```

Arborii din pachetul de bază sunt recitiți în modul de prefix 16.
Extensiile acceptate sunt verificate în modul de prefix 80,
pe cutiile reconstruite în întregime din arborii de bază.

Arhiva separată `extension-work/` conservă și extensiile parțiale
verificate până la momentul împachetării. Nu acordă niciun credit
suplimentar de graf. După concatenarea și decomprimarea părților,
fiecare linie JSON este o extensie separată:
`python xilon_historical_frontier/delta_wave.py verify PACK_ORIGINAL.xz EXTENSIE.json`.
Pachetul original este identificat de câmpul `base_archive`.
