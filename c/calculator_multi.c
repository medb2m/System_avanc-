/*
 * Calcul multi-thread de multiplication de matrices en C avec pthread
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>
#ifdef __linux__
#include <sched.h>
#endif

typedef struct {
    double *A;
    double *B;
    double *C;
    int n;
    int start_row;
    int end_row;
    int thread_id;
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void* worker_thread(void* arg) {
    thread_data_t *data = (thread_data_t*)arg;
    int n = data->n;
    double *A = data->A;
    double *B = data->B;
    double *C = data->C;
    
    // Optimisation: Blocking (tile-based) pour améliorer la localité mémoire
    // Taille de bloc optimale pour le cache L1 (généralement 32-64 KB)
    // Pour des doubles (8 bytes), un bloc de 64x64 = 32 KB
    // Ajuster dynamiquement selon la taille de la matrice
    int BLOCK_SIZE = 64;
    if (n < 500) BLOCK_SIZE = 32;
    else if (n > 2000) BLOCK_SIZE = 128;
    
    for (int i = data->start_row; i < data->end_row; i++) {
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
    
    return NULL;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <matrix_size> <num_threads>\n", argv[0]);
        exit(1);
    }
    
    int n = atoi(argv[1]);
    int num_threads = atoi(argv[2]);
    
    if (n <= 0 || num_threads <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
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
    
    // Calculer le nombre de lignes par thread avec meilleur load balancing
    // Utiliser une répartition qui garantit que chaque thread a à peu près le même nombre de lignes
    int rows_per_thread = n / num_threads;
    int remainder = n % num_threads;
    
    // Créer les threads
    pthread_t *threads = (pthread_t*)malloc(num_threads * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(num_threads * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Mesurer le temps
    double start_time = get_time();
    
    // Créer et démarrer les threads avec affinité CPU
    int current_row = 0;
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].A = A;
        thread_data[t].B = B;
        thread_data[t].C = C;
        thread_data[t].n = n;
        
        // Répartition équilibrée : donner une ligne supplémentaire aux premiers threads si nécessaire
        int rows_for_this_thread = rows_per_thread + (t < remainder ? 1 : 0);
        thread_data[t].start_row = current_row;
        thread_data[t].end_row = current_row + rows_for_this_thread;
        thread_data[t].thread_id = t;
        
        current_row += rows_for_this_thread;
        
        if (pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]) != 0) {
            fprintf(stderr, "Erreur: création du thread %d échouée\n", t);
            exit(1);
        }
        
        // Définir l'affinité CPU pour ce thread (sur Linux)
        #ifdef __linux__
        cpu_set_t cpuset;
        CPU_ZERO(&cpuset);
        CPU_SET(t % sysconf(_SC_NPROCESSORS_ONLN), &cpuset);
        pthread_setaffinity_np(threads[t], sizeof(cpu_set_t), &cpuset);
        #endif
    }
    
    // Attendre que tous les threads terminent
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"matrix_size\": %d, \"num_threads\": %d}\n", elapsed, n, num_threads);
    
    // Nettoyer
    free(A);
    free(B);
    free(C);
    free(threads);
    free(thread_data);
    
    return 0;
}
