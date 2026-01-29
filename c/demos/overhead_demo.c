/*
 * ============================================================================
 * !*! CAHIER DES CHARGES - DÉFI 3: OVERHEAD (Coût création threads)
 * ============================================================================
 * !*! PROBLÈME: Créer threads coûte du temps (context switch, allocation)
 * !*! RÉSULTAT: Pour petites tâches, mono-thread peut être PLUS RAPIDE
 * !*! DÉMONSTRATION: Compare mono vs multi pour tâches de tailles variées
 * !*! LEÇON: Multi-threading n'est pas toujours la solution!
 * ============================================================================
 */
#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <sys/time.h>
#include <math.h>

typedef struct {
    int start;
    int end;
    double result;
} thread_data_t;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

// Tâche simple: calcul mathématique
void* compute_chunk(void* arg) {
    thread_data_t* data = (thread_data_t*)arg;
    double sum = 0.0;
    
    // !*! Calcul simple pour simuler traitement
    for (int i = data->start; i < data->end; i++) {
        sum += sqrt(i) * sin(i) + cos(i);
    }
    
    data->result = sum;
    return NULL;
}

double run_mono(int workload_size) {
    double start = get_time();
    
    // !*! MONO-THREAD: Tout calculer séquentiellement
    double sum = 0.0;
    for (int i = 0; i < workload_size; i++) {
        sum += sqrt(i) * sin(i) + cos(i);
    }
    
    double end = get_time();
    return end - start;
}

double run_multi(int workload_size, int num_threads) {
    double start = get_time();
    
    // !*! MULTI-THREAD: Diviser le travail
    pthread_t* threads = malloc(num_threads * sizeof(pthread_t));
    thread_data_t* data = malloc(num_threads * sizeof(thread_data_t));
    
    int chunk_size = workload_size / num_threads;
    
    // !*! OVERHEAD 1: Création des threads (coût fixe)
    for (int t = 0; t < num_threads; t++) {
        data[t].start = t * chunk_size;
        data[t].end = (t == num_threads - 1) ? workload_size : (t + 1) * chunk_size;
        data[t].result = 0.0;
        pthread_create(&threads[t], NULL, compute_chunk, &data[t]);
    }
    
    // !*! OVERHEAD 2: Synchronisation (pthread_join)
    double total_sum = 0.0;
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
        total_sum += data[t].result;
    }
    
    free(threads);
    free(data);
    
    double end = get_time();
    return end - start;
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <workload_size>\n", argv[0]);
        fprintf(stderr, "  Tailles suggérées:\n");
        fprintf(stderr, "    - Petit:  1000-10000 (overhead visible)\n");
        fprintf(stderr, "    - Moyen:  100000-500000\n");
        fprintf(stderr, "    - Grand:  1000000+ (multi-thread gagne)\n");
        exit(1);
    }
    
    int workload_size = atoi(argv[1]);
    int num_threads = 4;
    
    printf("=== DÉMONSTRATION OVERHEAD MULTI-THREADING ===\n");
    printf("Tâche: Calculs mathématiques (sqrt, sin, cos)\n");
    printf("Taille workload: %d itérations\n", workload_size);
    printf("Nombre de threads: %d\n\n", num_threads);
    
    // Test MONO
    printf("⏱️  Test MONO-THREAD...\n");
    double time_mono = run_mono(workload_size);
    printf("   Temps: %.6f secondes\n\n", time_mono);
    
    // Test MULTI
    printf("⏱️  Test MULTI-THREAD (%d threads)...\n", num_threads);
    double time_multi = run_multi(workload_size, num_threads);
    printf("   Temps: %.6f secondes\n\n", time_multi);
    
    // Analyse
    double speedup = time_mono / time_multi;
    double overhead_ms = (time_multi - time_mono / num_threads) * 1000;
    
    printf("=== ANALYSE OVERHEAD ===\n");
    printf("Temps MONO:  %.6f s\n", time_mono);
    printf("Temps MULTI: %.6f s\n", time_multi);
    printf("Speedup:     %.2fx\n", speedup);
    
    if (speedup < 1.0) {
        printf("\n❌ MULTI-THREAD PLUS LENT!\n");
        printf("   L'overhead de création/synchronisation dépasse les gains.\n");
        printf("   Overhead estimé: %.2f ms\n", fabs(overhead_ms));
        printf("   Leçon: Pour petites tâches, restera en mono-thread!\n");
    } else if (speedup < 2.0) {
        printf("\n⚠️  Speedup faible (< 2x)\n");
        printf("   L'overhead réduit les gains du parallélisme.\n");
        printf("   Pour %d threads, speedup idéal serait %.1fx\n", num_threads, (double)num_threads);
    } else {
        printf("\n✓ MULTI-THREAD EFFICACE!\n");
        printf("   Les gains dépassent l'overhead de création.\n");
        printf("   Efficacité: %.1f%%\n", (speedup / num_threads) * 100);
    }
    
    // !*! CALCUL OVERHEAD DÉTAILLÉ
    double theoretical_parallel_time = time_mono / num_threads;
    double measured_overhead = time_multi - theoretical_parallel_time;
    
    printf("\nDétails overhead:\n");
    printf("  Temps parallèle théorique: %.6f s\n", theoretical_parallel_time);
    printf("  Temps mesuré:              %.6f s\n", time_multi);
    printf("  Overhead mesuré:           %.6f s (%.1f%%)\n", 
           measured_overhead, (measured_overhead / time_multi) * 100);
    
    // Output JSON
    printf("\n{\"type\": \"overhead_demo\", \"workload_size\": %d, \"num_threads\": %d, \"time_mono\": %.6f, \"time_multi\": %.6f, \"speedup\": %.2f, \"overhead_ms\": %.2f}\n",
           workload_size, num_threads, time_mono, time_multi, speedup, measured_overhead * 1000);
    
    return 0;
}
