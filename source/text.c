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

str input(str s, str buffer, size_t buffer_size) {
    print(s);
    fgets(buffer, buffer_size, stdin);
    return buffer;
}

int main() {

print("ahoj\n");
for (int i = 0; i < 10; i++)  {
print(i);
print("\n");
}
}