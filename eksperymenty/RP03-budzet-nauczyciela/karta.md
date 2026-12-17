# RP03. Czy warto wydawać cztery próby na każdy przykład?

Karta Codexa (GPT-6) z 17.12.2026 przed pierwszym treningiem CUDA. To automatyzacja
badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Znam E03–E05, fragment E06, liczebności i długości z RP02 i E05, pomiar RP01-T, nie znam
wyników na CUDA dla nowych uczniów. Archiwalne zadania E05 nie są nowym testem.
Nie używam wyników sprawdzianu do wyboru tempa uczenia, powtórzenia ani checkpointu.

## Dlaczego i co porównuję

W [RP02](../RP02-koszt-przykladu/karta.md) nauczyciel G1 przy dwóch próbach oddał 1198
sprawdzonych przykładów, przy czterech 1240. Te ostatnie 42 zadania mogą być szczególnie
ważne. W E05 uczeń G1 dostał też więcej tokenów treningowych niż uczeń M0. Tu chcę wyrównać
jednocześnie tokeny wejścia i tokeny odpowiedzi w porównaniach uczniów. Zachowuję pełne
przykłady. Nie rekonstruuję treningu MLX bit po bicie.

M0 to zamrożony Qwen2.5-Coder-1.5B-Instruct 4-bit, G1 to nauczyciel z puli A z E05.
Wszyscy nowi uczniowie startują od M0. Warianty określa nauczyciel i liczba prób dozwolona
przy tworzeniu jego danych na puli B. Próby są historyczne, z temperaturą 0,8. Biorę
pierwszą zaliczoną przez 12 ukrytych testów spośród pierwszych k prób, według numeru.
Szerokie testy nie zmieniają selekcji. Dla k=4 gotowe dane U0 i U1 z E05.

| Skrót ucznia | Nauczyciel | Próby na zadanie |
|---|---|---:|
| B2 | M0 | 2 |
| S2 | G1 | 2 |
| B4 | M0 | 4 |
| S4 | G1 | 4 |
| W | wzorce z tej samej puli B | bez losowania |

Kontrole to M0 bez treningu, B2 i B4 ze stałym nauczycielem oraz W na wzorcach. W jest
odniesieniem. Nie zakładam, że musi zwyciężyć. Wcześniejszy koszt przygotowania G1
pozostaje poza tym porównaniem. Nie jest to dowód przewagi całego cyklu nad D z E05.

## Próba techniczna i czas

Najpierw osobny trening techniczny na danych U1 z puli 4, bez doboru na teście.
120 kroków, wsad 8, Adam 1e-5, ranga 8, skala 20, brak dropout, wszystkie siedem
projekcji każdej z 28 warstw. PyTorch na tej samej RTX 5090 co RP01. Zamrożone wagi
z MLX rozwinięte do BF16, LoRA w FP32, obliczenia mnożeń w BF16. Słownik i szablon
z RP01. Strata na odpowiedzi i znaczniku końca. Należy sprawdzić wymiary, zgodność
tokenów, gradienty, skończoność liczb, zmianę wag, konwersję do GGUF i użycie adaptera
na 16 zadaniach technicznych spoza testu. Jeśli zawiedzie technika, zapisujemy poprawki
i powtarzamy. Nie kalibruję parametrów na trafności testu.

Porównuję czas pętli obliczeń z raportem MLX U1-z4 przy tej samej liczbie kroków,
odrębnie od przygotowania i eksportu. Hipoteza techniczna to mniej niż 490 s (około
dwukrotnie szybciej). Różne silniki, precyzja i kolejność przykładów ograniczają porównanie.
Trening techniczny nie zalicza się do uczniów w badaniu.

## Budżet i zmienność treningu

- Te same hiperparametry co w próbie technicznej, 960 prezentacji pełnych przykładów
  na trening. Kontrola przecieku na podstawie sygnatury i opisu oraz zarezerwowanych
  szablonów przed każdym treningiem. Żadna odpowiedź z testu ani jego wywołania nie
  wchodzą do danych. Używamy istniejących pul B z E05 (ziarna 4, 5 i 6).
- Dla czterech uczniów B2, S2, B4, S4 ustalam wspólny cel dla puli. To średnie długości
  promptu i odpowiedzi z czterech wariantów (każdy ma wagę 1/4) pomnożone przez 960
  i zaokrąglone do pełnych tokenów. Przed treningiem losowo powtarzam dane możliwie
  równomiernie. Korekta całkowitoliczbowa zmienia liczbę powtórzeń tak, aby liczba
  prezentacji, tokenów promptu i tokenów odpowiedzi była identyczna. Każdy przykład
  co najmniej raz, najwyżej o jedno wystąpienie więcej od sufitu 960/N. Preferujemy
  niewiele zmian, bez kierowania się identyfikatorem szablonu lub wynikiem testu.
  Jeśli nie można osiągnąć celu w tych granicach, nie oceniam głównej hipotezy.
  Podaję faktyczny zakres powtórzeń i odsetek podmian. W powtarza się równomiernie,
  bez dostosowania długości wzorców do odpowiedzi modelu.
- Przykłady grupujemy według długości, bez mieszania między wariantami, losujemy
  kolejność paczek. Dla czterech porównywanych uczniów wspólny rozmiar po dopełnieniu
  w każdym kroku. Pomijamy dopełnienia przy liczeniu straty. Czas minutnika raportujemy
  osobno, nie zatrzymujemy treningu z powodu różnicy kilku sekund. Loteria nauczyciela
  jest już ustalona przez E05. Równe liczby prób w porównaniach przy tym samym k
  nie wyrównują długości wygenerowanych tekstów ani wcześniejszej pracy nad G1.
- Zaplanowane trzy bloki powtórzeń. Ziarna treningu 7000 + 10 × numer puli + numer
  powtórzenia (1, 2, 3). Pary w puli mają wspólną inicjalizację LoRA. W trenuje raz
  w każdej puli, przy pierwszym powtórzeniu. Razem najwyżej 39 uczniów i jedna baza.
  Cały blok obejmuje trzy pule. Przerwanie tylko z powodu czasu, kosztu lub techniki.
  Jeśli nie zmieszczą się trzy bloki, podstawą są wszystkie pełne, opisujemy liczbę
  wykonanych i niepełny blok. Bez pierwszego kompletu 15 uczniów i M0 jedynie opis.
  Nie zaglądam do trafności uczniów przed ustaleniem liczby bloków. Niewykorzystany
  budżet nie jest powodem do dalszego dobierania wariantów.

## Test i decyzje

Każdy uczeń otrzymuje te same 540 poleceń E05, po jednej próbie przy temperaturze 0,
limit 320 tokenów. Silnik i parametry generowania RP01. M0 to pierwszy pełny pomiar RP01-T.
Sędzia programowy z E05 w odizolowanej maszynie, 12 testów na zadanie, bez sieci
i danych roboczych dla generowanego kodu. Kontrola zgodności na oryginalnych ocenionych
odpowiedziach z Maca przed interpretacją. Awaria infrastruktury wymaga naprawy. Wynik to
procent w pełnym teście, dodatkowo osobno 360 zadań ze znanych i 180 z nowych szablonów.

Podstawą porównań jest średnia po powtórzeniach tego samego ucznia w danej puli, potem
trzy sparowane różnice między uczniami. Raportuję średnią i odchylenie próbki tych różnic.
Dla przedziału 95% losuję całe szablony ze zwracaniem osobno w znanych (27) i nowych (9),
10 000 razy z ziarnem 20261217, zachowując pary i wagi 2/3 oraz 1/3 grup. W grupie każda
wylosowana kopia zadania ma tę samą wagę. Przedział opisuje dobór szablonów przy tych
treningach, nie populację przyszłych nauczycieli.

1. Pytanie główne. Czy przy limicie dwóch prób zmiana nauczyciela z M0 na G1 pomaga?
   Hipoteza dodatnia dla S2 − B2. Za przewagę uznaję ten sam dodatni znak we wszystkich
   trzech pulach, średnią co najmniej 3 p.p. i większą od odchylenia różnic oraz dolną
   granicę przedziału powyżej zera. Symetrycznie wynik odwrotny, inaczej brak rozstrzygnięcia.
2. Pytanie praktyczne. Co tracimy ograniczając G1 do dwóch prób? Przyjmuję tolerancję
   2 p.p. dla S2 − S4. Poniżej 2 p.p. straty oznacza, że w żadnej puli średnia nie spada
   o 2 p.p. lub więcej i dolna granica przedziału przekracza −2 p.p. Jeżeli warunki nie
   zajdą, nie rekomenduję ograniczenia na tej podstawie. Sam brak istotnej przewagi S4
   nie wystarcza do uznania równoważności. To ocena użytkowa, nie przewaga przy równym
   koszcie wytworzenia danych.
3. Dodatkowo opisowo S2 − B4, S4 − B4 po wyrównaniu tokenów i B2 − B4, bez nowego
   rozstrzygnięcia E05. Pokazuję też wyniki względem M0 i W oraz wahania między powtórzeniami.
   Odmienny dobór liczby ekspozycji przykładów to koszt wyrównania tokenów. Nie wyciągam
   z niego wniosków o jedynej przyczynie efektu.

Ograniczenia czasu i kosztów oraz lokalizacje danych są w zleceniu. Wagi, surowe odpowiedzi
i oceny pozostają poza Git.

## Wynik

S2 − B2 wyniosło +5,53 p.p. i spełniło kryterium. Dla S2 − S4 nie potwierdzono
tolerancji dwóch punktów. [Wyniki, czasy i zastrzeżenia](wyniki.md).
