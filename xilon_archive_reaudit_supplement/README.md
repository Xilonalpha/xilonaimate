# XILONAI: audit suplimentar și transport la depășirea nivelului

Surse: commitul GitHub `1029a462cf2a06d28e4d62a58f7fd98fd562792f`
(`XILONAI_arhiva_cercetare.zip` și 27 fișiere individuale) și arhiva
`XILONAI_arhiva_suplimentara_10.zip`. Originalele nu sunt modificate.
Verificarea fizică a citit toate cele 213 apariții de fișiere (184 conținuturi
distincte). Cele 5.004 ID-uri istorice recuperate din câmpurile de excludere
identificabile apar deja în baza de date și în istoricul auditat. Niciunul
nu intersectează registrul activ de 73. Numerele fără cheie din
`results346.json` nu sunt tratate ca ID-uri. Stările istorice și verificarea
sintactică a unui fișier nu țin loc de certificat matematic.

`controls.py` reproduce independent numărătoarea din experimentul 391
(523.776 de perechi; 29.524 depășiri de nivel cu transport minim), analiza
primei treceri a produselor binomiale din 562, și numărătoarea celor 21.168
de scheme cu trei adunări fără deplasări din 609. Acest ultim control nu
acoperă grafuri ale căror drumuri au deplasări diferite. Pentru 619/620,
ecuația pe multisete exprimă exact, în fiecare coloană, relația
`a_j+b_j+c_(j-1)=s_j+2c_j`. Stările solverului din arhivă nu sunt
acceptate drept certificate exhaustive pentru registrul activ.

Am reconstituit și tabelul din experimentul 330 printr-o convoluție
independentă: 26 valori minime exacte, 10 perechi de prefixe imposibile,
20.762 perechi de subprefixe. Dacă într-o fereastră superioară rămân
`H` termeni de convoluție de masă scalată `P`, iar pentru depășire
trebuie să intre minimum `t` termeni din fereastra inferioară, pierderea
este cel puțin `H + 2t - popcount(P+t)`. Fiecare termen ce traversează
frontiera costă cel puțin o îmbinare dedesubt, iar în fereastra de sus
îmbinările sunt contabilizate exact de diferența de ponderi. Limita este
monotonă în `t`, pentru că popcount crește cu cel mult 1 la incrementare.
Aceasta este o verificare a tabelului pentru produse, nu o excludere
completă pentru grafuri generale.

## Regula refolosită de motor

Pentru doi operanzi pozitivi, cu maxime binare la pozițiile (H\ge L),
dacă suma atinge poziția (H+1), trebuie să existe transport de ieșire în
fiecare coloană (L,\ldots,H): deasupra lui (L) al doilea operand nu are
biți și niciun transport nu poate porni din nou. Dacă sunt exact (H-L+1)
transporturi, niciun transport nu intră în coloana (L). Ambii biți din
această coloană trebuie atunci să fie 1; în (L,\ldots,H) ieșirile de
sumă sunt toate zero. În consecință suma este strict mai mică decât
(2^{H+1}+2^L), inclusiv când (H=L).

Pe o celulă a grafului, la o creștere cu nivel de ieșire normalizat (h),
fie (d) limita inferioară pentru decalajul dintre nivelurile operanzilor.
Dacă limita inferioară exactă a sumei atinge (2^h+2^{h-1-d}), numărul
minim de transporturi crește de la (d+1) la (d+2). Pentru un decalaj
real mai mare decât (d) concluzia era deja adevărată. Altfel pragul
rezultă din regula de mai sus. Limita inferioară se obține punând fiecare
decalaj la capătul superior al celulei (la infinit, termenul deplasat
devine zero). Recurența normalizată e monotonă și are coeficienți
nenegativi. Produsul GMP compară întregi scalați, verificatorul Python
calculează independent fracții exacte. Eticheta certificatului este
`rise-extra`; celelalte etichete și tăieturile vechi rămân neschimbate.

Lectură pentru comparație de metodă, nu premisă de demonstrație:
[Thurber–Clift, Addition chains, vector chains, and efficient computation](https://www.sciencedirect.com/science/article/pii/S0012365X20303861),
[Clift, The Crouton Algorithm for Optimal Addition Chains](https://www.additionchains.com/crouton.pdf).
Nicio teoremă externă nu este importată în verificare.

## Reproducere

Din rădăcina proiectului, cu fișierele originale materializate local:

```sh
python xilon_archive_reaudit_supplement/supplement.py --audit DIRECTOR_GITHUB ARHIVA_10.zip
python xilon_archive_reaudit_supplement/controls.py ARHIVA_10.zip XILONAI_arhiva_cercetare.zip
python xilon_archive_reaudit_supplement/supplement.py --plan > plan.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_exhaustivity_live/screen_wave.py plan.jsonl ./head --profile colored --rise-extra --nodes 33000
```

`DIRECTOR_GITHUB` trebuie să conțină fișierele nou adăugate la commitul
fixat și răspunsul JSON al API-ului GitHub pentru acel commit, salvat ca
`commit.json`. Digesturile Git ale tuturor intrărilor sunt verificate.

Pentru verificarea independentă a certificatelor arhivate, fără producător:

```sh
out=$(mktemp -d)
for i in 00 01 02 03 04 05 06 07; do
  cat xilon_archive_reaudit_supplement/terminal/pack-$i.xz.part-* > "$out/pack-$i.xz"
done
python xilon_archive_reaudit_supplement/supplement.py --terminal "$out"/pack-*.xz
```

Verificatorul reconstruiește cele 279 ID-uri din baza SQLite, registrul
istoric și digesturile etapelor anterioare. Respinge ID-urile repetate,
domeniile greșite și nodurile neînchise, apoi recalculează fiecare frunză.
Rezultatele testate aici se referă doar la recertificarea excluderilor
istorice; nu modifică registrul activ sau inventarul configurațiilor omise.
