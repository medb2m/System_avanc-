/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - DÉFI 1: RACE CONDITION (Version BUGGÉE)
 * ============================================================================
 * !*! PROBLÈME: Plusieurs threads modifient une variable partagée SANS mutex
 * !*! RÉSULTAT: Résultat incorrect car opérations non atomiques interfèrent
 * !*! SYMPTÔME: compteur_final < valeur_attendue (pertes d'incréments)
 * ============================================================================
 */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <unistd.h>

// !*! Variable partagée SANS protection (VULNÉRABLE aux race conditions)
long long shared_counter = 0;

// !*! Combien d'incréments chaque thread doit faire
#define INCREMENTS_PER_THREAD 1000000

typedef struct {
    int thread_id;
    int num_increments;
} thread_arg_t;

void* increment_counter(void* arg) {
    thread_arg_t* data = (thread_arg_t*)arg;
    
    // !*! RACE CONDITION: Lecture-Modification-Écriture NON ATOMIQUE
    // !*! Thread A lit shared_counter=100
    // !*! Thread B lit shared_counter=100 (avant que A écrive!)
    // !*! Thread A écrit shared_counter=101
    // !*! Thread B écrit shared_counter=101 (devrait être 102!)
    // !*! → Perte d'un incrément!
    for (int i = 0; i < data->num_increments; i++) {
        shared_counter++;  // !*! PAS THREAD-SAFE!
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
    
    printf("=== DÉMONSTRATION RACE CONDITION (BUGGY) ===\n");
    printf("Configuration:\n");
    printf("  - Threads: %d\n", num_threads);
    printf("  - Incréments par thread: %d\n", INCREMENTS_PER_THREAD);
    printf("  - Valeur attendue: %lld\n\n", (long long)num_threads * INCREMENTS_PER_THREAD);
    
    pthread_t* threads = malloc(num_threads * sizeof(pthread_t));
    thread_arg_t* args = malloc(num_threads * sizeof(thread_arg_t));
    
    // Créer et lancer les threads
    printf("Lancement des threads...\n");
    for (int i = 0; i < num_threads; i++) {
        args[i].thread_id = i;
        args[i].num_increments = INCREMENTS_PER_THREAD;
        pthread_create(&threads[i], NULL, increment_counter, &args[i]);
    }
    
    // Attendre la fin
    for (int i = 0; i < num_threads; i++) {
        pthread_join(threads[i], NULL);
    }
    
    // Vérifier le résultat
    long long expected = (long long)num_threads * INCREMENTS_PER_THREAD;
    long long actual = shared_counter;
    long long lost = expected - actual;
    double loss_percent = (lost * 100.0) / expected;
    
    printf("\n=== RÉSULTATS ===\n");
    printf("Valeur attendue: %lld\n", expected);
    printf("Valeur obtenue:  %lld\n", actual);
    printf("Pertes:          %lld (%.2f%%)\n", lost, loss_percent);
    
    if (lost > 0) {
        printf("\n❌ RACE CONDITION DÉTECTÉE!\n");
        printf("   %lld incréments ont été perdus à cause d'accès concurrents.\n", lost);
        printf("   Solution: Utiliser un mutex pour protéger shared_counter.\n");
    } else {
        printf("\n⚠️  Aucune perte détectée (peut varier selon l'exécution)\n");
        printf("   Les race conditions sont non-déterministes!\n");
    }
    
    // Output JSON pour parsing Python
    printf("\n{\"type\": \"race_condition_buggy\", \"threads\": %d, \"expected\": %lld, \"actual\": %lld, \"lost\": %lld, \"loss_percent\": %.2f}\n",
           num_threads, expected, actual, lost, loss_percent);
    
    free(threads);
    free(args);
    
    return 0;
}
