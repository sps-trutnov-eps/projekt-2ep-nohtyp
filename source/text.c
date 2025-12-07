#include <stdio.h>
#include <string.h>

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
    buffer[strcspn(buffer, "\n")] = 0;
    return buffer;
}
void win(str in_1 ) {
print("Vyhrál: ");
print(in_1);
}



int main() {

print("Možnosti: kámen, nůžky, papír");
print(" ");
char buffer1[1024];
str hrac_1 = input("Volba hráče 1: ", buffer1);
char buffer2[1024];
str hrac_2 = input("Volba hráče 2: ", buffer2);
if ((strcmp(hrac_1, "kámen") == 0) && (strcmp(hrac_2, "nůžky") == 0)) {
print("Hráč 1");
}
if ((strcmp(hrac_1, "nůžky") == 0) && (strcmp(hrac_2, "papír") == 0)) {
print("Hráč 1");
}
if ((strcmp(hrac_2, "kámen") == 0) && (strcmp(hrac_1, "papír") == 0)) {
print("Hráč 1");
}
if ((strcmp(hrac_2, "kámen") == 0) && (strcmp(hrac_1, "nůžky") == 0)) {
print("Hráč 2");
}
if ((strcmp(hrac_2, "nůžky") == 0) && (strcmp(hrac_1, "papír") == 0)) {
print("Hráč 2");
}
if ((strcmp(hrac_1, "kámen") == 0) && (strcmp(hrac_2, "papír") == 0)) {
print("Hráč 2");
}
if (strcmp(hrac_2, hrac_1) == 0) {
print("Nikdo, je remíza");
}
}