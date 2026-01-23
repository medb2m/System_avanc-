/*
 * Calcul hybride multi-processus × multi-thread de Pi par méthode Monte Carlo en C
 * Utilise fork() pour créer plusieurs processus, chaque processus utilise pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>
#include <sys/wait.h>

typedef struct {
    long long start_iter;
    long long end_iter;
    long long inside_circle;
    int thread_id;
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void* worker_thread(void* arg) {
    thread_data_t *data = (thread_data_t*)arg;
    data->inside_circle = 0;
    
    // Utiliser un seed différent pour chaque thread
    unsigned int seed = time(NULL) ^ (data->thread_id * 12345) ^ getpid();
    
    for (long long i = data->start_iter; i < data->end_iter; i++) {
        double x = (double)rand_r(&seed) / RAND_MAX;
        double y = (double)rand_r(&seed) / RAND_MAX;
        
        if (x*x + y*y <= 1.0) {
            data->inside_circle++;
        }
    }
    
    return NULL;
}

// Fonction exécutée par chaque processus enfant
void process_worker(int process_id, int num_processes, int threads_per_process,
                   long long iterations) {
    // Calculer les itérations assignées à ce processus
    long long iterations_per_process = iterations / num_processes;
    long long start_iter = process_id * iterations_per_process;
    long long end_iter = (process_id == num_processes - 1) ? iterations : (process_id + 1) * iterations_per_process;
    
    long long iterations_in_chunk = end_iter - start_iter;
    
    // Diviser les itérations de ce processus entre les threads
    long long iterations_per_thread = iterations_in_chunk / threads_per_process;
    if (iterations_per_thread == 0) iterations_per_thread = 1;
    
    pthread_t *threads = (pthread_t*)malloc(threads_per_process * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(threads_per_process * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    // Créer et démarrer les threads
    for (int t = 0; t < threads_per_process; t++) {
        thread_data[t].start_iter = start_iter + t * iterations_per_thread;
        thread_data[t].end_iter = (t == threads_per_process - 1) ? end_iter : start_iter + (t + 1) * iterations_per_thread;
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
    
    // Combiner les résultats de ce processus
    long long process_inside = 0;
    for (int t = 0; t < threads_per_process; t++) {
        process_inside += thread_data[t].inside_circle;
    }
    
    // Écrire le résultat dans un fichier temporaire (pour communication avec le parent)
    char filename[256];
    snprintf(filename, sizeof(filename), "/tmp/monte_carlo_%d.tmp", process_id);
    FILE *f = fopen(filename, "w");
    if (f) {
        fprintf(f, "%lld\n", process_inside);
        fclose(f);
    }
    
    free(threads);
    free(thread_data);
}

int main(int argc, char *argv[]) {
    if (argc != 4) {
        fprintf(stderr, "Usage: %s <iterations> <num_processes> <threads_per_process>\n", argv[0]);
        fprintf(stderr, "Exemple: %s 10000000 2 4  (2 processus × 4 threads = 8 threads total)\n", argv[0]);
        exit(1);
    }
    
    long long iterations = atoll(argv[1]);
    int num_processes = atoi(argv[2]);
    int threads_per_process = atoi(argv[3]);
    
    if (iterations <= 0 || num_processes <= 0 || threads_per_process <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
        exit(1);
    }
    
    // Mesurer le temps
    double start_time = get_time();
    
    // Créer les processus enfants
    pid_t *pids = (pid_t*)malloc(num_processes * sizeof(pid_t));
    
    for (int p = 0; p < num_processes; p++) {
        pid_t pid = fork();
        
        if (pid == 0) {
            // Processus enfant
            process_worker(p, num_processes, threads_per_process, iterations);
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
    
    // Lire les résultats des fichiers temporaires
    long long total_inside = 0;
    for (int p = 0; p < num_processes; p++) {
        char filename[256];
        snprintf(filename, sizeof(filename), "/tmp/monte_carlo_%d.tmp", p);
        FILE *f = fopen(filename, "r");
        if (f) {
            long long process_inside;
            if (fscanf(f, "%lld", &process_inside) == 1) {
                total_inside += process_inside;
            }
            fclose(f);
            unlink(filename);  // Supprimer le fichier temporaire
        }
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    double pi_estimate = 4.0 * total_inside / iterations;
    int total_threads = num_processes * threads_per_process;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"iterations\": %lld, \"num_processes\": %d, \"threads_per_process\": %d, \"total_threads\": %d, \"pi_estimate\": %.10f, \"inside_circle\": %lld}\n", 
           elapsed, iterations, num_processes, threads_per_process, total_threads, pi_estimate, total_inside);
    
    free(pids);
    
    return 0;
}
