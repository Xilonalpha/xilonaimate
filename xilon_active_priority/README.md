# XILONAI: verificarea registrului activ prin ordonări compatibile

Baza este `b480c7c7fad2da567386351552e92a0074439bad`:
auditul istoric era închis, registrul activ avea 73 de grafuri.
Inventarul configurațiilor omise este separat și nu este modificat aici.

## Cele două cazuri prioritare

Arhivele `certificates/` conțin întreaga partiție a ambelor grafuri:
116 și 115 subcazuri. Pentru ultima celulă încă deschisă în fiecare graf,
ordonăm exponenții unui bloc pur inițial. Nicio valoare interioară nu este
folosită în afara blocului: produsul final al blocului rămâne identic.
Toate rezultatele din interior rămân sub prima creștere. Verificatorul
acceptă ordonarea doar dacă vechile rânduri care ating blocul impun
numai limite unitare compatibile cu permutarea (aici decalaje pozitive).
Nu eliminăm din ipoteze relații asimetrice fără un argument.

## Lotul celorlalte 71

Aplicăm întâi ordonarea blocurilor pure fără creșteri, cu capete
păstrate și fără referințe externe la nodurile interioare. Dacă
topologia permite, ordonăm apoi separat coada terminală, punând
factorul binomial maxim pe ultimul pas. Eventualele module trinomiale
din coadă își păstrează factorul după ordonarea termenilor. Produsul
final și prima creștere sunt neschimbate; penultima valoare nu crește.
Geometria păstrează doar relațiile vechi dintre coordonatele nemutate
la al doilea pas și adaugă ordinea terminală demonstrată. A se vedea
[argumentul complet al simetriei](../xilon_historical_terminal_order/README.md).

Arhivele `family-certificates/` conțin doar grafurile închise.
Punctele de control cu limită de noduri nu se numără ca excluderi.
Pragul este 512, fără plafon a priori asupra exponenților.
Referință metodologică, nu premisă a certificatelor:
[Thurber–Clift, Addition chains, vector chains, and efficient computation](https://doi.org/10.1016/j.disc.2020.112200).

## Verificare

Din rădăcina proiectului, concatenați părțile fiecărei arhive
`pack-NN.xz` în ordine, în două directoare distincte:

```sh
python xilon_active_priority/test_family_orders.py
python xilon_active_priority/priority_wave.py verify priority-packs/pack-*.xz
python xilon_active_priority/family_wave.py verify family-packs/pack-*.xz
python xilon_active_priority/active_registry.py
```

Ultima comandă reconciliază două liste de identificatori distincte
cu registrul de intrare și nu creditează același graf de două ori.
Funcțiile vechi care reconstruiesc registrul fix de 73 rămân disponibile
pentru replay-ul reproducibil al certificatelor istorice.
