/*
 * Calcul hybride multi-processus × multi-thread de multiplication de matrices en C
 * Utilise fork() pour créer plusieurs processus, chaque processus utilise pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>
#include <sys/wait.h>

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

// Fonction exécutée par chaque processus enfant
// Note: En C, avec fork(), chaque processus a sa propre copie de la mémoire
// Pour une vraie mémoire partagée, il faudrait utiliser shm_open ou mmap
// Pour cette démo, on utilise fork() et chaque processus calcule sa partie
void process_worker(int process_id, int num_processes, int threads_per_process,
                   double *A, double *B, double *C, int n) {
    // Calculer les lignes assignées à ce processus
    int rows_per_process = n / num_processes;
    int start_row = process_id * rows_per_process;
    int end_row = (process_id == num_processes - 1) ? n : (process_id + 1) * rows_per_process;
    
    int rows_in_chunk = end_row - start_row;
    
    // Diviser les lignes de ce processus entre les threads
    int rows_per_thread = rows_in_chunk / threads_per_process;
    if (rows_per_thread == 0) rows_per_thread = 1;
    
    pthread_t *threads = (pthread_t*)malloc(threads_per_process * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(threads_per_process * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Créer et démarrer les threads
    for (int t = 0; t < threads_per_process; t++) {
        thread_data[t].A = A;
        thread_data[t].B = B;
        thread_data[t].C = C;
        thread_data[t].n = n;
        thread_data[t].start_row = start_row + t * rows_per_thread;
        thread_data[t].end_row = (t == threads_per_process - 1) ? end_row : start_row + (t + 1) * rows_per_thread;
        thread_data[t].thread_id = t;
        
        if (pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]) != 0) {
            fprintf(stderr, "Erreur: création du thread %d dans processus %d échouée\n", t, process_id);
            exit(1);
        }
    }
    
    // Attendre que tous les threads terminent
    for (int t = 0; t < threads_per_process; t++) {
        pthread_join(threads[t], NULL);
    }
    
    free(threads);
    free(thread_data);
}

int main(int argc, char *argv[]) {
    if (argc != 4) {
        fprintf(stderr, "Usage: %s <matrix_size> <num_processes> <threads_per_process>\n", argv[0]);
        fprintf(stderr, "Exemple: %s 1000 2 4  (2 processus × 4 threads = 8 threads total)\n", argv[0]);
        exit(1);
    }
    
    int n = atoi(argv[1]);
    int num_processes = atoi(argv[2]);
    int threads_per_process = atoi(argv[3]);
    
    if (n <= 0 || num_processes <= 0 || threads_per_process <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
        exit(1);
    }
    
    // Allouer les matrices en mémoire partagée (shm_open serait mieux, mais pour simplicité on utilise malloc)
    // Note: En production, utiliser shm_open pour la vraie mémoire partagée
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
    
    // Créer les processus enfants
    pid_t *pids = (pid_t*)malloc(num_processes * sizeof(pid_t));
    
    for (int p = 0; p < num_processes; p++) {
        pid_t pid = fork();
        
        if (pid == 0) {
            // Processus enfant
            process_worker(p, num_processes, threads_per_process, A, B, C, n);
            exit(0);
        } else if (pid > 0) {
            // Processus parent
            pids[p] = pid;
        } else {
            fprintf(stderr, "Erreur: fork() échoué pour processus %d\n", p);
            exit(1);
        }
    }
    
    // Attendre que tous les processus enfants terminent
    for (int p = 0; p < num_processes; p++) {
        waitpid(pids[p], NULL, 0);
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    int total_threads = num_processes * threads_per_process;
    printf("{\"time\": %.6f, \"matrix_size\": %d, \"num_processes\": %d, \"threads_per_process\": %d, \"total_threads\": %d}\n", 
           elapsed, n, num_processes, threads_per_process, total_threads);
    
    // Nettoyer
    free(A);
    free(B);
    free(C);
    free(pids);
    
    return 0;
}
