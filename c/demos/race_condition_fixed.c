/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - DÉFI 1: RACE CONDITION (Version CORRIGÉE)
 * ============================================================================
 * !*! SOLUTION: Utiliser un mutex pour protéger les ressources partagées
 * !*! RÉSULTAT: Résultat correct car accès synchronisé
 * !*! COÛT: Performance réduite (~10-30% plus lent) à cause du mutex
 * ============================================================================
 */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <unistd.h>
#include <sys/time.h>

// !*! Variable partagée PROTÉGÉE par mutex
long long shared_counter = 0;

// !*! SOLUTION: Mutex pour synchronisation
// !*! pthread_mutex_lock() : Bloque jusqu'à obtenir le verrou
// !*! pthread_mutex_unlock() : Libère le verrou pour autres threads
pthread_mutex_t counter_mutex = PTHREAD_MUTEX_INITIALIZER;

#define INCREMENTS_PER_THREAD 1000000

typedef struct {
    int thread_id;
    int num_increments;
} thread_arg_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

void* increment_counter_safe(void* arg) {
    thread_arg_t* data = (thread_arg_t*)arg;
    
    // !*! SOLUTION RACE CONDITION: Mutex protège la section critique
    // !*! Seul 1 thread peut exécuter cette section à la fois
    for (int i = 0; i < data->num_increments; i++) {
        pthread_mutex_lock(&counter_mutex);     // !*! Acquérir verrou
        shared_counter++;                        // !*! Section critique (thread-safe)
        pthread_mutex_unlock(&counter_mutex);   // !*! Libérer verrou
    }
    
    return NULL;
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <num_threads>\n", argv[0]);
        exit(1);
    }
    
    int num_threads = atoi(argv[1]);
    if (num_threads <= 0 || num_threads > 32) {
        fprintf(stderr, "Erreur: num_threads doit être entre 1 et 32\n");
        exit(1);
    }
    
    printf("=== DÉMONSTRATION RACE CONDITION (FIXED avec MUTEX) ===\n");
    printf("Configuration:\n");
    printf("  - Threads: %d\n", num_threads);
    printf("  - Incréments par thread: %d\n", INCREMENTS_PER_THREAD);
    printf("  - Valeur attendue: %lld\n", (long long)num_threads * INCREMENTS_PER_THREAD);
    printf("  - Protection: MUTEX (pthread_mutex_t)\n\n");
    
    pthread_t* threads = malloc(num_threads * sizeof(pthread_t));
    thread_arg_t* args = malloc(num_threads * sizeof(thread_arg_t));
    
    // Mesurer le temps
    double start_time = get_time();
    
    printf("Lancement des threads...\n");
    for (int i = 0; i < num_threads; i++) {
        args[i].thread_id = i;
        args[i].num_increments = INCREMENTS_PER_THREAD;
        pthread_create(&threads[i], NULL, increment_counter_safe, &args[i]);
    }
    
    for (int i = 0; i < num_threads; i++) {
        pthread_join(threads[i], NULL);
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Vérifier le résultat
    long long expected = (long long)num_threads * INCREMENTS_PER_THREAD;
    long long actual = shared_counter;
    long long lost = expected - actual;
    
    printf("\n=== RÉSULTATS ===\n");
    printf("Valeur attendue: %lld\n", expected);
    printf("Valeur obtenue:  %lld\n", actual);
    printf("Pertes:          %lld\n", lost);
    printf("Temps écoulé:    %.3f secondes\n", elapsed);
    
    if (lost == 0) {
        printf("\n✓ AUCUNE RACE CONDITION!\n");
        printf("  Le mutex a correctement protégé la variable partagée.\n");
        printf("  Tous les %lld incréments ont été comptabilisés.\n", expected);
    } else {
        printf("\n⚠️  Pertes détectées: %lld (improbable avec mutex correct)\n", lost);
    }
    
    // Output JSON pour parsing Python
    double loss_percent = (expected > 0) ? (lost * 100.0 / expected) : 0.0;
    printf("\n{\"type\": \"race_condition_fixed\", \"threads\": %d, \"expected\": %lld, \"actual\": %lld, \"lost\": %lld, \"loss_percent\": %.2f, \"time\": %.3f}\n",
           num_threads, expected, actual, lost, loss_percent, elapsed);
    
    pthread_mutex_destroy(&counter_mutex);
    free(threads);
    free(args);
    
    return 0;
}
