/*
 * Calcul multi-thread de Pi par méthode Monte Carlo en C avec pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>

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
    unsigned int seed = time(NULL) ^ (data->thread_id * 12345);
    
    for (long long i = data->start_iter; i < data->end_iter; i++) {
        double x = (double)rand_r(&seed) / RAND_MAX;
        double y = (double)rand_r(&seed) / RAND_MAX;
        
        if (x*x + y*y <= 1.0) {
            data->inside_circle++;
        }
    }
    
    return NULL;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <iterations> <num_threads>\n", argv[0]);
        exit(1);
    }
    
    long long iterations = atoll(argv[1]);
    int num_threads = atoi(argv[2]);
    
    if (iterations <= 0 || num_threads <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
        exit(1);
    }
    
    long long iterations_per_thread = iterations / num_threads;
    
    pthread_t *threads = (pthread_t*)malloc(num_threads * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(num_threads * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire échouée\n");
        exit(1);
    }
    
    double start_time = get_time();
    
    // Créer et démarrer les threads
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].start_iter = t * iterations_per_thread;
        thread_data[t].end_iter = (t == num_threads - 1) ? iterations : (t + 1) * iterations_per_thread;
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
    
    // Combiner les résultats
    long long total_inside = 0;
    for (int t = 0; t < num_threads; t++) {
        total_inside += thread_data[t].inside_circle;
    }
    
    double pi_estimate = 4.0 * total_inside / iterations;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"iterations\": %lld, \"num_threads\": %d, \"pi_estimate\": %.10f, \"inside_circle\": %lld}\n", 
           elapsed, iterations, num_threads, pi_estimate, total_inside);
    
    // Nettoyer
    free(threads);
    free(thread_data);
    
    return 0;
}
