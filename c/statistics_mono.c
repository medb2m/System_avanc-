/*
 * Calculs statistiques mono-thread en C
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
#include <sys/time.h>
#include <float.h>

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <array_size>\n", argv[0]);
        exit(1);
    }
    
    int array_size = atoi(argv[1]);
    if (array_size <= 0) {
        fprintf(stderr, "Erreur: taille de tableau invalide\n");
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
    
    double start_time = get_time();
    
    // Calculer min, max, somme
    double min_val = data[0];
    double max_val = data[0];
    double sum = 0.0;
    
    for (int i = 0; i < array_size; i++) {
        if (data[i] < min_val) min_val = data[i];
        if (data[i] > max_val) max_val = data[i];
        sum += data[i];
    }
    
    double mean = sum / array_size;
    
    // Calculer la variance
    double variance_sum = 0.0;
    for (int i = 0; i < array_size; i++) {
        double diff = data[i] - mean;
        variance_sum += diff * diff;
    }
    
    double variance = variance_sum / array_size;
    double std_dev = sqrt(variance);
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"array_size\": %d, \"mean\": %.10f, \"min\": %.10f, \"max\": %.10f, \"variance\": %.10f, \"std_dev\": %.10f}\n", 
           elapsed, array_size, mean, min_val, max_val, variance, std_dev);
    
    free(data);
    return 0;
}
