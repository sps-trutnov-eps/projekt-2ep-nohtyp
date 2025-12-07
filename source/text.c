#include <stdio.h>

#define str char*

#define bool int

#define true 1
#define false 0

#define True 1
#define False 0

#define print(x) _Generic((x), \
    int: print_int, \
    char*: print_str \
)(x)

void print_int(int x) { printf("%d", x); }
void print_str(char *x) { printf("%s", x); }

str input(str s, str buffer) {
    print(s);
    fgets(buffer, sizeof(buffer), stdin);
    return buffer;
}
void greet(str in ) {
print("Hello, ");
print(in);
}



int main() {

print("ahoj\n");
int cislo=16;
print(cislo);
if (cislo == 16) {
print("\nsmrdis\n");
}
int kamen=0;
int nuzky=1;
int papir=2;
print("konec if");
str muj_str="Pepa";
if ((12 == kamen) && (cislo == 17)) {
print("babicka\n");
for (int i = 0; i < 2; i++)  {
print("Heheheha\n");
}
}
while ((cislo > 14)) {
char buffer[1024];
str vstup = input("Jak se jmenujes?", buffer);
print(vstup);
cislo--;
}
char buffer[1024];
str vstup = input("Jak se jmenujes?", buffer);
greet(vstup);
}