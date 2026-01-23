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
    // Optimisation: Blocking (tile-based) pour améliorer la localité mémoire
    // Taille de bloc optimale pour le cache L1 (généralement 32-64 KB)
    // Pour des doubles (8 bytes), un bloc de 64x64 = 32 KB
    // Ajuster dynamiquement selon la taille de la matrice
    int BLOCK_SIZE = 64;
    if (n < 500) BLOCK_SIZE = 32;
    else if (n > 2000) BLOCK_SIZE = 128;
    
    for (int i = 0; i < n; i++) {
        double *C_row = &C[i * n];
        
        // Initialiser la ligne de résultat à zéro
        for (int j = 0; j < n; j++) {
            C_row[j] = 0.0;
        }
        
        // Parcourir par blocs
        for (int kk = 0; kk < n; kk += BLOCK_SIZE) {
            int k_end = (kk + BLOCK_SIZE < n) ? kk + BLOCK_SIZE : n;
            
            for (int jj = 0; jj < n; jj += BLOCK_SIZE) {
                int j_end = (jj + BLOCK_SIZE < n) ? jj + BLOCK_SIZE : n;
                
                // Calculer le bloc
                for (int k = kk; k < k_end; k++) {
                    double A_ik = A[i * n + k];
                    double *B_k_row = &B[k * n];
                    double *C_row_local = C_row;
                    
                    // Loop unrolling agressif pour j (8 éléments à la fois)
                    int j;
                    for (j = jj; j < j_end - 7; j += 8) {
                        C_row_local[j] += A_ik * B_k_row[j];
                        C_row_local[j + 1] += A_ik * B_k_row[j + 1];
                        C_row_local[j + 2] += A_ik * B_k_row[j + 2];
                        C_row_local[j + 3] += A_ik * B_k_row[j + 3];
                        C_row_local[j + 4] += A_ik * B_k_row[j + 4];
                        C_row_local[j + 5] += A_ik * B_k_row[j + 5];
                        C_row_local[j + 6] += A_ik * B_k_row[j + 6];
                        C_row_local[j + 7] += A_ik * B_k_row[j + 7];
                    }
                    
                    // Traiter les éléments restants (4 à la fois si possible)
                    for (; j < j_end - 3; j += 4) {
                        C_row_local[j] += A_ik * B_k_row[j];
                        C_row_local[j + 1] += A_ik * B_k_row[j + 1];
                        C_row_local[j + 2] += A_ik * B_k_row[j + 2];
                        C_row_local[j + 3] += A_ik * B_k_row[j + 3];
                    }
                    
                    // Traiter les derniers éléments restants
                    for (; j < j_end; j++) {
                        C_row_local[j] += A_ik * B_k_row[j];
                    }
                }
            }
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
