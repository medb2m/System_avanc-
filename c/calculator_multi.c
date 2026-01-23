/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - VERSION MULTI-THREAD
 * ============================================================================
 * !*! 1. PROGRAMMATION MULTI-THREAD (Parallélisation avec pthread)
 * !*!    ✓ Divise la tâche en sous-tâches (chunks de lignes par thread)
 * !*!    ✓ Plusieurs threads en parallèle (4-8 threads selon CPU multi-cœur)
 * !*!    ✓ Vrai parallélisme en C (pas de GIL comme Python threading)
 * 
 * !*! 2. SYNCHRONISATION (Gestion des ressources partagées)
 * !*!    ✓ Pas de mutex nécessaire ici : Chaque thread travaille sur lignes séparées
 * !*!    ✓ Design "embarrassingly parallel" : Évite race conditions par conception
 * !*!    ✓ pthread_join() : Synchronisation finale (attend fin de tous threads)
 * 
 * !*! 3. AVANTAGES MULTI-THREAD (Démonstration requise)
 * !*!    ✓ PERFORMANCE : Speedup 2-6x sur CPU multi-cœur (mesure temps réel)
 * !*!    ✓ RESSOURCES : Utilisation multi-cœurs (200-600% CPU sur 6 cores)
 * !*!    ✓ SCALABILITÉ : Load balancing équilibré entre threads
 * 
 * !*! 4. DÉFIS MULTI-THREADING (Gestion des problèmes)
 * !*!    ✓ OVERHEAD : Création threads + synchronisation → Pas rentable si n < 500
 * !*!    ✓ AFFINITÉ CPU : pthread_setaffinity_np() pour éviter migration threads
 * !*!    ✓ CACHE COHERENCE : False sharing évité par design (lignes séparées)
 * ============================================================================
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>  // !*! CAHIER DES CHARGES: pthread pour multi-threading en C
#include <sys/time.h>
#ifdef __linux__
#include <sched.h>    // !*! CAHIER DES CHARGES: Gestion affinité CPU (optimisation ressources)
#endif

// !*! CAHIER DES CHARGES - STRUCTURE POUR DIVISION DES TÂCHES
// !*! Chaque thread reçoit sa portion de travail (start_row → end_row)
// !*! Permet parallélisation : Thread 0 fait lignes 0-249, Thread 1 fait 250-499, etc.
// !*! Matrices partagées (A, B, C) mais pas de conflit car lignes différentes
typedef struct {
    double *A;           // !*! Matrice A partagée (lecture seule → thread-safe)
    double *B;           // !*! Matrice B partagée (lecture seule → thread-safe)
    double *C;           // !*! Matrice C partagée (écriture lignes différentes → pas de race condition)
    int n;               // !*! Taille matrice
    int start_row;       // !*! Ligne de début pour ce thread
    int end_row;         // !*! Ligne de fin pour ce thread
    int thread_id;       // !*! ID du thread (pour affinité CPU)
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

// !*! CAHIER DES CHARGES - FONCTION WORKER THREAD
// !*! Chaque thread exécute cette fonction en parallèle
// !*! Traite uniquement son chunk de lignes (start_row à end_row)
// !*! → Permet speedup linéaire (2x avec 2 threads, 4x avec 4 threads, etc.)
void* worker_thread(void* arg) {
    thread_data_t *data = (thread_data_t*)arg;
    int n = data->n;
    double *A = data->A;
    double *B = data->B;
    double *C = data->C;
    
    // !*! CAHIER DES CHARGES - OPTIMISATION RESSOURCES (Cache + CPU)
    // !*! Même optimisations que mono-thread MAIS réparties entre threads
    // !*! → Chaque thread optimise son propre cache L1/L2
    // !*! → Évite false sharing car lignes C différentes
    int BLOCK_SIZE = 64;
    if (n < 500) BLOCK_SIZE = 32;
    else if (n > 2000) BLOCK_SIZE = 128;
    
    // !*! CAHIER DES CHARGES - EXÉCUTION PARALLÈLE
    // !*! Boucle UNIQUEMENT sur les lignes assignées à CE thread
    // !*! Ex: Si 1500 lignes et 6 threads → Chaque thread fait ~250 lignes
    // !*! Thread 0: lignes 0-249, Thread 1: lignes 250-499, etc.
    // !*! PAS de mutex nécessaire : Chaque thread écrit dans lignes C différentes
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
    
    // !*! CAHIER DES CHARGES - REPRODUCTIBILITÉ (Même seed que mono)
    // !*! Seed identique (42 + n) : Assure comparaison juste mono vs multi
    // !*! → Mêmes données d'entrée = Différence timing due uniquement au parallélisme
    srand(42 + n);
    for (int i = 0; i < n * n; i++) {
        A[i] = (double)rand() / RAND_MAX;
        B[i] = (double)rand() / RAND_MAX;
    }
    
    // !*! CAHIER DES CHARGES - DIVISION DES TÂCHES (Load Balancing)
    // !*! Répartition équilibrée : Si 1500 lignes ÷ 6 threads = 250 lignes/thread
    // !*! Gère reste : Si 1501 lignes, thread 0 prend 1 ligne extra (251 lignes)
    // !*! → Évite qu'un thread finisse trop tôt (overhead minimisé)
    int rows_per_thread = n / num_threads;
    int remainder = n % num_threads;
    
    // !*! CAHIER DES CHARGES - CRÉATION DES THREADS PTHREAD
    // !*! Allocation dynamique pour supporter 1-16+ threads selon CPU
    pthread_t *threads = (pthread_t*)malloc(num_threads * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(num_threads * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Mesurer le temps
    double start_time = get_time();
    
    // !*! CAHIER DES CHARGES - LANCEMENT THREADS PARALLÈLES
    // !*! Boucle de création : Démarre num_threads en parallèle
    // !*! Chaque pthread_create() lance un thread qui exécute worker_thread()
    int current_row = 0;
    for (int t = 0; t < num_threads; t++) {
        // !*! Configuration données thread : Partage matrices mais assigne chunk unique
        thread_data[t].A = A;
        thread_data[t].B = B;
        thread_data[t].C = C;
        thread_data[t].n = n;
        
        // !*! CAHIER DES CHARGES - RÉPARTITION ÉQUITABLE DES TÂCHES
        // !*! Calcul dynamique : Chaque thread sait exactement quelles lignes traiter
        int rows_for_this_thread = rows_per_thread + (t < remainder ? 1 : 0);
        thread_data[t].start_row = current_row;
        thread_data[t].end_row = current_row + rows_for_this_thread;
        thread_data[t].thread_id = t;
        
        current_row += rows_for_this_thread;
        
        // !*! CAHIER DES CHARGES - CRÉATION THREAD PTHREAD
        // !*! pthread_create() : Lance thread qui s'exécute en parallèle sur autre cœur CPU
        if (pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]) != 0) {
            fprintf(stderr, "Erreur: création du thread %d échouée\n", t);
            exit(1);
        }
        
        // !*! CAHIER DES CHARGES - OPTIMISATION RESSOURCES (Affinité CPU)
        // !*! pthread_setaffinity_np() : Pin thread à cœur CPU spécifique
        // !*! → Évite migration entre cœurs (overhead scheduler)
        // !*! → Maximise utilisation cache L1/L2 par cœur
        #ifdef __linux__
        cpu_set_t cpuset;
        CPU_ZERO(&cpuset);
        CPU_SET(t % sysconf(_SC_NPROCESSORS_ONLN), &cpuset);
        pthread_setaffinity_np(threads[t], sizeof(cpu_set_t), &cpuset);
        #endif
    }
    
    // !*! CAHIER DES CHARGES - SYNCHRONISATION (Attente fin threads)
    // !*! pthread_join() : Bloque jusqu'à ce que TOUS les threads terminent
    // !*! → Garantit que matrice C est complète avant mesure temps final
    // !*! → Solution au problème de synchronisation (évite résultats partiels)
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // !*! CAHIER DES CHARGES - MESURE PERFORMANCE MULTI-THREAD
    // !*! Temps inclut : création threads + calcul parallèle + join
    // !*! Speedup = temps_mono / temps_multi (ex: 6.0s / 1.0s = 6x speedup)
    // !*! Efficacité = speedup / num_threads (ex: 6x / 6 threads = 100%)
    printf("{\"time\": %.6f, \"matrix_size\": %d, \"num_threads\": %d}\n", elapsed, n, num_threads);
    
    // Nettoyer
    free(A);
    free(B);
    free(C);
    free(threads);
    free(thread_data);
    
    return 0;
}
