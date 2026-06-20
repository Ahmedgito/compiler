// sample_clean.c
// A small, error-free program used to demonstrate the lexical analyzer.

int main() {
    int count = 0;
    float average = 0.0;
    int total = 100;

    // Compute the average over a loop
    for (int i = 1; i <= total; i++) {
        count = count + i;
    }

    average = count / 2.0;

    if (average >= 50.0 && count != 0) {
        printf("Average is high");
    } else {
        printf("Average is low");
    }

    char grade = 'A';
    return 0;
}
