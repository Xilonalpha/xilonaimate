XILONAI — Fereastră de biți cu resturi diadice

Metoda anterioară permitea liber un transport 0 sau 1 care intră
în fereastra superioară. Acest filtru păstrează limitele exacte
inferioare și superioare ale părților aruncate din operanzi, pentru
a elimina valorile imposibile ale transportului. Nu plafonează
lungimea lanțului sau deplasările binare.

La un întreg pozitiv x, fereastra X=floor(S*x/2^bit_length(x))
conține K biți, S=2^K. La alinierea cu d niveluri mai jos,
contribuția întreagă la fereastra rezultatului este A=floor(X/2^d).
Restul este în [(X mod 2^d)/2^d, ((X mod 2^d)+1)/2^d), dar
restul este exact limita inferioară dacă plafonul de pondere al
operandului este egal cu popcount(X). Când d>=K, contribuția
întreagă este zero; folosim zero ca limită inferioară și evaluăm
limita superioară la d=K, conservator pentru toate d>=K.
La egalitatea exactă cu 1, transportul intră în fereastră dacă
limita de sus nu e deschisă.

Dacă t este transportul dintre rest și fereastră, rezultatul în
fereastră este A+B+t. Numărul total de transporturi este cel puțin
v(A)+v(B)+2t-v(A+B+t): un transport din rest implică cel puțin
o fuziune acolo, pe lângă fuziunile din fereastră. Când nivelul
rezultatului este mai mare decât nivelul ambilor operanzi, dacă
distanțele sunt e>=d=1, transportul trebuie să traverseze e-d+1
coloane, deoarece sub operandul dominant fiecare coloană de
deasupra celui mic are cel mult un bit de intrare și trebuie să
propagheze transportul. Folosim maximul acestor limite, nu suma.

DP păstrează pentru fiecare fereastră compatibilă cel mai mare
plafon de pondere relaxat. Laturile reutilizate pot lua stări
independent, în afară de cazul în care sunt două copii ale
aceluiași nod în aceeași sumă. O stare compatibilă nu dovedește
existența unui lanț. O excludere cere ca toate stările finale să
aibă pondere cel mult 512. La un pas care nu urcă, baza următoare
este peste vârful anterior în același nivel, deci fereastra
următoare nu poate fi sub minimul ferestrelor încă admisibile
pentru nodul anterior. O adunare pură consecutivă către nodul i
impune cel puțin o dublare după nodul i-1, nu după i.

Verificare, din acest director, cu Python 3.10+ și un compilator C++17:
    c++ -O3 -std=c++17 scan.cpp -o scan
    c++ -O3 -std=c++17 verify.cpp -o verify
    python3 ledger.py ../artifacts/XILONAI_37_excluderi_bloc_pur_lung.zip

Ambele programe recalculează stările. Implementarea a doua folosește
un calcul separat al restului și al incluziunii extremităților.
Plafonarea de intrare provine din rutina anterioară de strămoși și
niveluri, refăcută cu Fraction în rational.py. Testul regression.py
folosește lanțuri concrete, perechi mici și martorul de 512 de biți
din xilon_twofork/serial_control.json (arhiva cu 5.430 excluderi).
Fără premisa verificării lui Clift. Domeniul rămâne inventarul
restrâns la 11 operații după eliminarea dublărilor consecutive.
