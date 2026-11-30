> Žákovský projekt třídy 2.EP, školní rok 2025/26, SPŠ Trutnov. Projekt se už neudržuje.

# Nohtyp

## Programovací jazyk jménem Nohtyp

syntaxe:

```
; base values;

#let 5 (int) <- hodnota_1
#let 5 (int) <- hodnota_2

; control structures;
#dif hodnota_1 <--> hodnota_2 (if) :
#run "ahoj" (print) $

; function definition;
#let in (str) f(void) <- greet :
#run "Hello, " (print)
#run in (print)
#run fDONE
```

Pro více ukázek: [source/text.yp](source/text.yp)

----------------------------------------------

+ `<-` = "="
+ `$` = ukončení loopu
+ `#` = začátek řádku
+ `;` = poznámka (vždy na konci řádku)

## Požadavky:

Na windows PC je potřeba mingw-w64, který se dá stáhnout na [winlibs.com](https://winlibs.com/).

Na GNU/Linux PC je potřeba gcc.
