# XILONAI: celule afine pentru ultimele 83 de recertificări istorice

Punct de plecare: commitul `293de0bf43007a4a07a2528f311d2eebf8dbb312`.
Intrarea se reconstituie din registrele și certificatele anterioare,
nu din contoare sau dintr-un rezultat extern.

Pentru fiecare graf, se alege primul bloc binomial închis dintre cele de
lungime maximă, în reprezentarea canonică precedentă. Fie (a,b)
primii doi indici din bloc și (d=g_b-g_a\ge0). Cele trei domenii
(d=0), (d=1) și (d\ge2) formează o partiție exactă, fiindcă decalajele
sunt întregi. Toate cele trei certificate sunt necesare pentru o
recertificare de graf. Un certificat parțial se păstrează separat.

În primele două celule punem (x_b=2^{-d}x_a), cu (x_i=2^{-g_i}).
Un monom care conținea (x_b) preia factorul constant (2^{-d}) și un
factor (x_a); dacă deja conținea (x_a), devine pătrat în acea variabilă.
Termenii cu același monom rămas împart un singur coeficient diadic.
Scrierea în binar a coeficientului păstrează valoarea exactă și furnizează
atomi care pot fi numărați o singură dată. Greutatea sumei nu poate depăși
numărul acestor atomi; pentru limitele de masă maximă evaluăm fiecare
variabilă liberă la limita inferioară a decalajului. Verificarea Python
grupează monomii cu tuple de indici și reconstruiește independent pozițiile
binare ale coeficienților. Producătorul GMP folosește măști întregi.
Ambele tăieturi bazate pe identitate (frunza `rel-prefix` și tipul de tăietură
7) cer cele două inegalități opuse care certifică (g_b-g_a=d).
În domeniul (d\ge2) nu se invocă identitatea.

Sunt verificate 1.870.198 noduri în etapa anterioară; aceasta este o etapă
nouă și nu le numără din nou. Metodă de comparație, nu premisă sau revendicare
de prioritate: [Neill Clift, The Crouton Algorithm for Optimal Addition Chains](https://www.additionchains.com/crouton.pdf).

## Reproducere

```sh
python xilon_historical_affine/test_affine.py
python xilon_historical_priority/priority.py --remainder > plan83.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_historical_affine/affine_wave.py produce plan83.jsonl "$PWD/head" > affine.jsonl
python xilon_historical_affine/affine_wave.py freeze packs affine.jsonl
python xilon_historical_affine/affine_wave.py verify packs/pack-*.xz
```

Arhivele publicate sunt împărțite pe opt fire de lucru; concatenați părțile
fiecărui `pack-NN.xz` în ordine. Pentru continuare,
`python xilon_historical_affine/affine_wave.py remaining` reconstruiește
grafurile rămase și celulele care mai necesită un certificat.
