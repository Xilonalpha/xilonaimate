# XILONAI: permutarea factorilor la ultima creștere

Punct de plecare: `02c9601278c5bd32e7c5b7c90a5016de1f4ece8a`.
Domeniul constă în exact cele 13 grafuri rămase în auditul istoric.
Nu se acordă credit în registrul activ și nu se schimbă inventarul omis.

## Cel mai mare factor binomial la urmă

O succesiune de noduri pure după prima creștere are forma
(U_{i+1}=U_i(1+2^{-g_i})). Reordonarea factorilor lasă neschimbat
rezultatul final. Dacă punem **factorul cel mai mare** la urmă (cel mai
mic decalaj (g_i)), penultima valoare devine rezultatul final împărțit
la acel factor. Ea nu poate fi mai mare decât penultima valoare
originală, care era strict sub pragul celei de-a doua creșteri.
Monotonia fiecărei înmulțiri păstrează și toate valorile intermediare
sub prag. Prima creștere rămâne neschimbată.

## Module binomiale și trinomiale

Un modul în doi pași, (U_{v+1}=U_v(1+2^{-a})),
(U_{v+2}=U_{v+1}+2^{-b}U_v), are factorul
(1+2^{-a}+2^{-b}). El poate sta între factorii binomiali: la nivel de
produs aceștia încă se pot permuta, cu factorul binomial maxim pe ultimul
pas. În interiorul fiecărui trinom, interschimbarea (a,b) conservă
ieșirea modulului; alegerea (a\ge b) micșorează sau păstrează primul
pas. Ambele decalaje sunt pozitive: un (b=0) ar forța o creștere de
nivel în interiorul modulului. Toate modulele sunt integral după prima
creștere și sunt identificate din topologie, astfel încât nodurile
interioare nu au utilizări externe.

## Brațe înaintea primei creșteri

Când (U_{v+1}=U_v(1+2^{-a})) pornește din nodul imediat precedent și
singura utilizare ulterioară a lui (U_{v+1}) este în
(U_{w+1}=U_{v+1}(1+2^{-b})), se poate alege (a\ge b). Primul
rezultat strict crește față de (U_v), dar nu crește față de valoarea
sa înainte de permutare; ordinea față de nodurile intermediare
neschimbate se păstrează. Rezultatul copilului este identic. Acceptăm
această transformare numai dacă ambele operații sunt înaintea primei
creșteri. Profilul aplică și ordonarea deja demonstrată a blocurilor
fără creșteri, apoi ordonează blocul final.

În toate cele trei profiluri, eliminăm restricțiile geometrice vechi
care ating coordonate permutate și adăugăm doar pozitivitatea
demonstrată și ordinea nouă. Nu pretindem că orice punct canonic este un
lanț realizabil; este suficient ca fiecare candidat real să aibă
o imagine canonică cu același rezultat. Pragul verificat este 512.
Lectură comparativă, nu premisă:
[Thurber–Clift, Addition chains, vector chains, and efficient computation](https://doi.org/10.1016/j.disc.2020.112200).

## Verificare și reproducere

```sh
python xilon_historical_terminal_order/test_order.py
python xilon_historical_terminal_order/order_wave.py plan > plan.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_historical_terminal_order/order_wave.py produce plan.jsonl "$PWD/head" > pure.jsonl
python xilon_historical_terminal_order/order_wave.py plan --modules > modules.jsonl
python xilon_historical_terminal_order/order_wave.py produce modules.jsonl "$PWD/head" --modules --long --nodes 78000 > modules.out.jsonl
python xilon_historical_terminal_order/order_wave.py plan --diamond > diamonds.jsonl
python xilon_historical_terminal_order/order_wave.py produce diamonds.jsonl "$PWD/head" --diamond --long --nodes 112000 > diamonds.out.jsonl
python xilon_historical_terminal_order/order_wave.py freeze packs pure.jsonl modules.out.jsonl diamonds.out.jsonl
python xilon_historical_terminal_order/order_wave.py verify packs/pack-*.xz
```

Arhivele de pe GitHub sunt împărțite în părți numerotate. Concatenați
părțile fiecărui `pack-NN.xz` în ordine înainte de verificare.
`frontier-checkpoint/` conservă separat extensiile moștenite care nu
intraseră încă în arhivă; nu le mai numără ca excluderi.
