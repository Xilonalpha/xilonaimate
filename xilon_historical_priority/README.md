# Prioritatea XILONAI: cele 201 recertificări istorice

Punctul de plecare este commitul `76675481ca81bfb6c8610df5df820c13b6484456`.
`priority.py` reconstruiește domeniul exact pornind de la baza SQLite,
registrul istoric și toate digesturile certificatelor deja creditate.
Nicio respingere nouă nu se aplică registrului activ de 73 sau inventarului
distinct al configurațiilor omise.

## Două întăriri ale verificatorului independent

**Transport și prefix în aceeași recurență.** Pe fiecare celulă se combină
ponderile deja limitate ale operanzilor cu transportul suplimentar demonstrat
la depășirea nivelului. Apoi luăm minimul cu plafonul obținut din masa
prefixului. Sunt două limite superioare asupra aceleiași ponderi, nu o
adunare de pierderi care ar putea dubla transportul. În continuare,
un candidat cu (w>512) trebuie să aibă decalajul final cel mult
(w_{p}^{\rm sup}+w_{q}^{\rm sup}-512-2-[q<j]), din numărul minim
de transporturi al ultimei creșteri. Tipul 5 de tăietură recalculează
ponderile întărite și acceptă limita mai slabă sau egală, nu una mai tare.

**Ordonare canonică pe blocuri binomiale închise.** Un bloc de pași puri
consecutivi care nu conține o creștere de nivel are forma
(U_{k+1}=U_k(1+2^{-g_k})), cu (g_k\ge1). Dacă fiecare nod interior
este citit numai de pasul imediat următor din bloc, permutarea factorilor
lasă identice valoarea finală a blocului și toate valorile din exterior.
Valorile interioare cresc strict și rămân între aceleași capete, deci nu
introduc o creștere de nivel. Putem ordona (g_k) crescător în fiecare bloc,
păstrând condițiile pe variabilele nemutate. Eliminăm relațiile de
geometrie veche care ating variabile mutate: doar restricțiile unitare
(g_k\ge1) și noua relație de ordine sunt folosite pe acestea.
Nu este necesar ca punctul canonic să fie un lanț realizabil: domeniul
verificat poate fi o supramulțime; fiecare candidat real are o imagine
canonică cu aceeași valoare finală. Cele patru praguri de fază se află
în afara interioarelor.

Într-un bloc ordonat, (g_i\ge z+1) ridică simultan limitele inferioare
din dreapta; (g_i\le z-1) coboară simultan limitele superioare din
stânga. Tipul 6 verifică relațiile exacte de ordine în domeniu și aplică
monotonia recurenței cu coeficienți pozitivi. Nu se acceptă un simplu
rezultat UNSAT sau un arbore incomplet.

Comparație metodologică, nu premisă: [Thurber–Clift, Addition chains,
vector chains, and efficient computation](https://doi.org/10.1016/j.disc.2020.112200)
și [The Crouton Algorithm](https://www.additionchains.com/crouton.pdf).

## Reproducere

```sh
python xilon_historical_priority/test_symmetry.py
python xilon_historical_priority/priority.py --plan > plan.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_exhaustivity_live/screen_wave.py plan.jsonl "$PWD/head" --profile colored --rise-coupled --nodes 56000 > baseline.jsonl
python xilon_historical_priority/run_symmetry.py plan.jsonl "$PWD/head" --nodes 18000 > symmetry.jsonl
python xilon_historical_priority/freeze_priority.py packs baseline.jsonl symmetry.jsonl
python xilon_historical_priority/priority.py --verify packs/pack-*.xz
```

Arhivele de pe GitHub sunt împărțite în părți numerotate: concatenați
părțile fiecărui `pack-NN.xz` în ordine înainte de verificare. Testul finit
verifică 3.618 puncte dyadice pentru conservarea nodurilor observabile;
rigurozitatea reducerii nu se bazează pe acest test.

După verificarea arhivelor publicate,
`python xilon_historical_priority/priority.py --remainder`
reconstruiește exact planul restant, fără a reintroduce ID-uri creditate.
