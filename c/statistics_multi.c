/*
 * Calculs statistiques multi-thread en C avec pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/time.h>
#include <float.h>

typedef struct {
    double *data;
    int start_idx;
    int end_idx;
    double local_min;
    double local_max;
    double local_sum;
    double variance_sum;
    int thread_id;
    double global_mean;  // Pour calculer la variance
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void* worker_thread(void* arg) {
    thread_data_t *data = (thread_data_t*)arg;
    
    data->local_min = data->data[data->start_idx];
    data->local_max = data->data[data->start_idx];
    data->local_sum = 0.0;
    data->variance_sum = 0.0;
    
    for (int i = data->start_idx; i < data->end_idx; i++) {
        double val = data->data[i];
        if (val < data->local_min) data->local_min = val;
        if (val > data->local_max) data->local_max = val;
        data->local_sum += val;
    }
    
    // Calculer la variance avec la moyenne globale (sera calculée après)
    for (int i = data->start_idx; i < data->end_idx; i++) {
        double diff = data->data[i] - data->global_mean;
        data->variance_sum += diff * diff;
    }
    
    return NULL;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <array_size> <num_threads>\n", argv[0]);
        exit(1);
    }
    
    int array_size = atoi(argv[1]);
    int num_threads = atoi(argv[2]);
    
    if (array_size <= 0 || num_threads <= 0) {
        fprintf(stderr, "Erreur: paramètres invalides\n");
        exit(1);
    }
    
    // Allouer le tableau
    double *data = (double*)malloc(array_size * sizeof(double));
    if (!data) {
        fprintf(stderr, "Erreur: allocation mémoire échouée\n");
        exit(1);
    }
    
    // Générer des données aléatoires
    srand(time(NULL));
    for (int i = 0; i < array_size; i++) {
        data[i] = (double)rand() / RAND_MAX;
    }
    
    int chunk_size = array_size / num_threads;
    
    pthread_t *threads = (pthread_t*)malloc(num_threads * sizeof(pthread_t));
    thread_data_t *thread_data = (thread_data_t*)malloc(num_threads * sizeof(thread_data_t));
    
    if (!threads || !thread_data) {
        fprintf(stderr, "Erreur: allocation mémoire pour threads échouée\n");
        exit(1);
    }
    
    double start_time = get_time();
    
    // Première passe : calculer la moyenne
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].data = data;
        thread_data[t].start_idx = t * chunk_size;
        thread_data[t].end_idx = (t == num_threads - 1) ? array_size : (t + 1) * chunk_size;
        thread_data[t].thread_id = t;
        thread_data[t].global_mean = 0.0;  // Sera mis à jour après
    }
    
    // Calculer la somme en parallèle
    for (int t = 0; t < num_threads; t++) {
        pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]);
    }
    
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
    }
    
    // Calculer la moyenne globale
    double total_sum = 0.0;
    for (int t = 0; t < num_threads; t++) {
        total_sum += thread_data[t].local_sum;
    }
    double global_mean = total_sum / array_size;
    
    // Deuxième passe : calculer la variance avec la moyenne connue
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].global_mean = global_mean;
        thread_data[t].variance_sum = 0.0;
    }
    
    for (int t = 0; t < num_threads; t++) {
        pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]);
    }
    
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
    }
    
    // Combiner les résultats
    double global_min = thread_data[0].local_min;
    double global_max = thread_data[0].local_max;
    double total_variance_sum = 0.0;
    
    for (int t = 0; t < num_threads; t++) {
        if (thread_data[t].local_min < global_min) global_min = thread_data[t].local_min;
        if (thread_data[t].local_max > global_max) global_max = thread_data[t].local_max;
        total_variance_sum += thread_data[t].variance_sum;
    }
    
    double variance = total_variance_sum / array_size;
    double std_dev = sqrt(variance);
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"array_size\": %d, \"num_threads\": %d, \"mean\": %.10f, \"min\": %.10f, \"max\": %.10f, \"variance\": %.10f, \"std_dev\": %.10f}\n", 
           elapsed, array_size, num_threads, global_mean, global_min, global_max, variance, std_dev);
    
    // Nettoyer
    free(data);
    free(threads);
    free(thread_data);
    
    return 0;
}
