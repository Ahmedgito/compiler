// sample_with_errors.c
// This program deliberately contains lexical errors so you can see how the
// analyzer detects and reports each one in the "Errors" tab.

int main() {
    int value = 12abc;          // malformed number (digits + letters)
    float ratio = 1.2.3;        // malformed number (two decimal points)
    float bad = 45.;            // malformed number (no digits after '.')

    int amount = 50 @ 3;        // '@' is an invalid character
    int price = 99 $ 2;         // '$' is an invalid character

    char letter = 'x;           // unterminated character literal
    char empty  = '';           // empty character literal

    printf("hello world);       // unterminated string literal

    /* this block comment is never closed, so the rest of the file
       is treated as an unterminated comment
}
