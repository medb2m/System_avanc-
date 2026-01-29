/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - DÉFI 2: DEADLOCK
 * ============================================================================
 * !*! PROBLÈME: Deux threads attendent mutuellement des ressources
 * !*! Thread A: Lock(mutex1) → attends mutex2
 * !*! Thread B: Lock(mutex2) → attends mutex1
 * !*! RÉSULTAT: Blocage permanent (deadlock) - Aucun thread ne progresse
 * !*! SOLUTION: Ordre d'acquisition cohérent ou timeout
 * ============================================================================
 */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <unistd.h>
#include <time.h>

// !*! Deux ressources (ex: comptes bancaires) avec mutex séparés
pthread_mutex_t resource_A = PTHREAD_MUTEX_INITIALIZER;
pthread_mutex_t resource_B = PTHREAD_MUTEX_INITIALIZER;

int balance_A = 1000;
int balance_B = 1000;

// Flag pour détecter deadlock
int deadlock_occurred = 0;
pthread_mutex_t deadlock_flag_mutex = PTHREAD_MUTEX_INITIALIZER;

void* thread_1_buggy(void* arg) {
    int mode = *(int*)arg;
    
    printf("[Thread 1] Démarré\n");
    sleep(1);
    
    if (mode == 0) {
        // !*! MODE BUGGY: Ordre différent → DEADLOCK possible
        printf("[Thread 1] 🔒 Essaie de verrouiller ressource A...\n");
        pthread_mutex_lock(&resource_A);
        printf("[Thread 1] ✓ Ressource A verrouillée\n");
        
        sleep(2);  // Simulation traitement
        
        printf("[Thread 1] 🔒 Essaie de verrouiller ressource B...\n");
        printf("[Thread 1] ⏳ ATTENTE... (Thread 2 détient ressource B)\n");
        
        // !*! DEADLOCK: Attend resource_B que Thread 2 détient
        // !*! Thread 2 attend resource_A que Thread 1 détient
        struct timespec timeout;
        clock_gettime(CLOCK_REALTIME, &timeout);
        timeout.tv_sec += 5;  // Timeout 5 secondes
        
        if (pthread_mutex_timedlock(&resource_B, &timeout) != 0) {
            printf("[Thread 1] ❌ TIMEOUT - DEADLOCK DÉTECTÉ!\n");
            pthread_mutex_lock(&deadlock_flag_mutex);
            deadlock_occurred = 1;
            pthread_mutex_unlock(&deadlock_flag_mutex);
            pthread_mutex_unlock(&resource_A);
            return NULL;
        }
        
        printf("[Thread 1] ✓ Ressource B verrouillée\n");
    } else {
        // !*! MODE FIXED: Ordre cohérent (toujours A puis B)
        printf("[Thread 1] 🔒 Verrouille A puis B (ordre cohérent)\n");
        pthread_mutex_lock(&resource_A);
        pthread_mutex_lock(&resource_B);
    }
    
    // Transfert A → B
    printf("[Thread 1] 💰 Transfert 100€: A → B\n");
    balance_A -= 100;
    balance_B += 100;
    sleep(1);
    
    pthread_mutex_unlock(&resource_B);
    pthread_mutex_unlock(&resource_A);
    printf("[Thread 1] ✓ Terminé (A=%d, B=%d)\n", balance_A, balance_B);
    
    return NULL;
}

void* thread_2_buggy(void* arg) {
    int mode = *(int*)arg;
    
    printf("[Thread 2] Démarré\n");
    sleep(1);
    
    if (mode == 0) {
        // !*! MODE BUGGY: Ordre inversé → DEADLOCK!
        printf("[Thread 2] 🔒 Essaie de verrouiller ressource B...\n");
        pthread_mutex_lock(&resource_B);
        printf("[Thread 2] ✓ Ressource B verrouillée\n");
        
        sleep(2);  // Simulation traitement
        
        printf("[Thread 2] 🔒 Essaie de verrouiller ressource A...\n");
        printf("[Thread 2] ⏳ ATTENTE... (Thread 1 détient ressource A)\n");
        
        // !*! DEADLOCK: Attente mutuelle!
        struct timespec timeout;
        clock_gettime(CLOCK_REALTIME, &timeout);
        timeout.tv_sec += 5;
        
        if (pthread_mutex_timedlock(&resource_A, &timeout) != 0) {
            printf("[Thread 2] ❌ TIMEOUT - DEADLOCK DÉTECTÉ!\n");
            pthread_mutex_lock(&deadlock_flag_mutex);
            deadlock_occurred = 1;
            pthread_mutex_unlock(&deadlock_flag_mutex);
            pthread_mutex_unlock(&resource_B);
            return NULL;
        }
        
        printf("[Thread 2] ✓ Ressource A verrouillée\n");
    } else {
        // !*! MODE FIXED: Même ordre (toujours A puis B)
        printf("[Thread 2] 🔒 Verrouille A puis B (ordre cohérent)\n");
        pthread_mutex_lock(&resource_A);
        pthread_mutex_lock(&resource_B);
    }
    
    // Transfert B → A
    printf("[Thread 2] 💰 Transfert 50€: B → A\n");
    balance_B -= 50;
    balance_A += 50;
    sleep(1);
    
    pthread_mutex_unlock(&resource_B);
    pthread_mutex_unlock(&resource_A);
    printf("[Thread 2] ✓ Terminé (A=%d, B=%d)\n", balance_A, balance_B);
    
    return NULL;
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <mode>\n", argv[0]);
        fprintf(stderr, "  mode 0 = BUGGY (deadlock)\n");
        fprintf(stderr, "  mode 1 = FIXED (ordre cohérent)\n");
        exit(1);
    }
    
    int mode = atoi(argv[1]);
    
    if (mode == 0) {
        printf("=== DÉMONSTRATION DEADLOCK (MODE BUGGY) ===\n");
        printf("Scénario: Transferts bancaires avec ordre d'acquisition différent\n");
        printf("  Thread 1: Lock(A) puis Lock(B)\n");
        printf("  Thread 2: Lock(B) puis Lock(A)  ← ORDRE INVERSÉ!\n\n");
    } else {
        printf("=== DÉMONSTRATION DEADLOCK (MODE FIXED) ===\n");
        printf("Solution: Ordre d'acquisition cohérent\n");
        printf("  Thread 1: Lock(A) puis Lock(B)\n");
        printf("  Thread 2: Lock(A) puis Lock(B)  ← MÊME ORDRE\n\n");
    }
    
    pthread_t t1, t2;
    
    pthread_create(&t1, NULL, thread_1_buggy, &mode);
    pthread_create(&t2, NULL, thread_2_buggy, &mode);
    
    pthread_join(t1, NULL);
    pthread_join(t2, NULL);
    
    printf("\n=== RÉSULTATS ===\n");
    printf("Balance finale A: %d€\n", balance_A);
    printf("Balance finale B: %d€\n", balance_B);
    printf("Total système: %d€\n", balance_A + balance_B);
    
    if (deadlock_occurred) {
        printf("\n❌ DEADLOCK DÉTECTÉ!\n");
        printf("   Les threads se sont bloqués mutuellement.\n");
        printf("   Solution: Utiliser un ordre d'acquisition cohérent.\n");
    } else {
        printf("\n✓ AUCUN DEADLOCK!\n");
        if (mode == 1) {
            printf("   L'ordre d'acquisition cohérent a prévenu le deadlock.\n");
        }
    }
    
    // Output JSON
    printf("\n{\"type\": \"deadlock_demo\", \"mode\": \"%s\", \"deadlock_occurred\": %d, \"balance_A\": %d, \"balance_B\": %d}\n",
           mode == 0 ? "buggy" : "fixed", deadlock_occurred, balance_A, balance_B);
    
    return 0;
}
