/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - VERSION MONO-THREAD
 * ============================================================================
 * !*! 1. PROGRAMMATION MONO-THREAD (Exécution séquentielle)
 * !*!    ✓ Code séquentiel simple avec boucle for traitant toutes les tâches
 * !*!    ✓ Tâche intensive parallélisable : Multiplication de matrices (O(n³))
 * !*!    ✓ Un seul thread d'exécution (traitement ligne par ligne)
 * 
 * !*! 2. MESURE DE PERFORMANCE (Comparaison avec multi-thread)
 * !*!    ✓ Mesure précise du temps d'exécution avec clock_gettime/gettimeofday
 * !*!    ✓ Output JSON pour analyse automatique (moyenne/écart-type sur 10 runs)
 * !*!    ✓ Seed fixe (srand(42)) pour reproductibilité des benchmarks
 * 
 * !*! 3. OPTIMISATIONS SÉQUENTIELLES
 * !*!    ✓ Blocking/Tiling pour améliorer localité cache (éviter cache misses)
 * !*!    ✓ Loop unrolling pour réduire overhead des boucles
 * !*!    ✓ Compilation avec -O3 -march=native pour vectorisation SIMD
 * ============================================================================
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
    // !*! CAHIER DES CHARGES - CODE SÉQUENTIEL MONO-THREAD
    // !*! Traitement séquentiel : Boucle for simple qui traite toutes les lignes
    // !*! de la matrice une par une (pas de parallélisme, un seul thread)
    // !*! 
    // !*! OPTIMISATION RESSOURCES (Analyse demandée dans cahier des charges):
    // !*! - Blocking/Tiling : Améliore localité cache → Réduit CPU cache misses
    // !*! - Adaptif selon taille matrice → Optimise usage mémoire L1/L2/L3
    // !*! - Résultat : Meilleure utilisation CPU même en mono-thread
    int BLOCK_SIZE = 64;
    if (n < 500) BLOCK_SIZE = 32;
    else if (n > 2000) BLOCK_SIZE = 128;
    
    // !*! EXÉCUTION SÉQUENTIELLE : Traite chaque ligne i de 0 à n-1
    // !*! Une seule tâche à la fois, pas de parallélisme → Baseline pour comparaison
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
    
    // !*! CAHIER DES CHARGES - REPRODUCTIBILITÉ DES BENCHMARKS
    // !*! Seed fixe (42 + n) : Garantit les mêmes données entre runs
    // !*! → Permet comparaison fiable mono vs multi (pas de variation aléatoire)
    srand(42 + n);
    for (int i = 0; i < n * n; i++) {
        A[i] = (double)rand() / RAND_MAX;
        B[i] = (double)rand() / RAND_MAX;
    }
    
    // !*! CAHIER DES CHARGES - MESURE PRÉCISE DES PERFORMANCES
    // !*! Utilisation de gettimeofday() pour timing haute précision (microsecondes)
    // !*! Cette mesure sera comparée avec le multi-thread pour calculer le speedup
    double start_time = get_time();
    matrix_multiply(A, B, C, n);
    double end_time = get_time();
    
    double elapsed = end_time - start_time;
    
    // !*! CAHIER DES CHARGES - OUTPUT POUR ANALYSE AUTOMATIQUE
    // !*! Format JSON : Permet parsing Python pour graphs (matplotlib)
    // !*! Timing réel utilisé pour calculer moyenne/écart-type sur 10+ runs
    printf("{\"time\": %.6f, \"matrix_size\": %d}\n", elapsed, n);
    
    // Nettoyer
    free(A);
    free(B);
    free(C);
    
    return 0;
}
