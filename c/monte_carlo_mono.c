/*
 * Calcul mono-thread de Pi par méthode Monte Carlo en C
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <sys/time.h>

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <iterations>\n", argv[0]);
        exit(1);
    }
    
    long long iterations = atoll(argv[1]);
    if (iterations <= 0) {
        fprintf(stderr, "Erreur: nombre d'itérations invalide\n");
        exit(1);
    }
    
    srand(time(NULL));
    
    long long inside_circle = 0;
    double start_time = get_time();
    
    for (long long i = 0; i < iterations; i++) {
        double x = (double)rand() / RAND_MAX;
        double y = (double)rand() / RAND_MAX;
        
        if (x*x + y*y <= 1.0) {
            inside_circle++;
        }
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    double pi_estimate = 4.0 * inside_circle / iterations;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"iterations\": %lld, \"pi_estimate\": %.10f, \"inside_circle\": %lld}\n", 
           elapsed, iterations, pi_estimate, inside_circle);
    
    return 0;
}
