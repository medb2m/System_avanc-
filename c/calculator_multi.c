/*
 * Calcul multi-thread de multiplication de matrices en C avec pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>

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
    
    for (int i = data->start_row; i < data->end_row; i++) {
        for (int j = 0; j < data->n; j++) {
            double sum = 0.0;
            for (int k = 0; k < data->n; k++) {
                sum += data->A[i * data->n + k] * data->B[k * data->n + j];
            }
            data->C[i * data->n + j] = sum;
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
    
    // Calculer le nombre de lignes par thread
    int rows_per_thread = n / num_threads;
    
    // Créer les threads
    pthread_t *threads = (pthread_t*)malloc(num_threads * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(num_threads * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Mesurer le temps
    double start_time = get_time();
    
    // Créer et démarrer les threads
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].A = A;
        thread_data[t].B = B;
        thread_data[t].C = C;
        thread_data[t].n = n;
        thread_data[t].start_row = t * rows_per_thread;
        thread_data[t].end_row = (t == num_threads - 1) ? n : (t + 1) * rows_per_thread;
        thread_data[t].thread_id = t;
        
        if (pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]) != 0) {
            fprintf(stderr, "Erreur: création du thread %d échouée\n", t);
            exit(1);
        }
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
