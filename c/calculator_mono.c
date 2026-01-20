/*
 * Calcul mono-thread de multiplication de matrices en C
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/time.h>

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void matrix_multiply(double *A, double *B, double *C, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            double sum = 0.0;
            for (int k = 0; k < n; k++) {
                sum += A[i * n + k] * B[k * n + j];
            }
            C[i * n + j] = sum;
        }
    }
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <matrix_size>\n", argv[0]);
        exit(1);
    }
    
    int n = atoi(argv[1]);
    if (n <= 0) {
        fprintf(stderr, "Erreur: taille de matrice invalide\n");
        exit(1);
    }
    
    // Allouer les matrices
    double *A = (double*)malloc(n * n * sizeof(double));
    double *B = (double*)malloc(n * n * sizeof(double));
    double *C = (double*)malloc(n * n * sizeof(double));
    
    if (!A || !B || !C) {
        fprintf(stderr, "Erreur: allocation mémoire échouée\n");
        exit(1);
    }
    
    // Initialiser les matrices avec des valeurs aléatoires
    srand(time(NULL));
    for (int i = 0; i < n * n; i++) {
        A[i] = (double)rand() / RAND_MAX;
        B[i] = (double)rand() / RAND_MAX;
    }
    
    // Mesurer le temps
    double start_time = get_time();
    matrix_multiply(A, B, C, n);
    double end_time = get_time();
    
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"matrix_size\": %d}\n", elapsed, n);
    
    // Nettoyer
    free(A);
    free(B);
    free(C);
    
    return 0;
}
