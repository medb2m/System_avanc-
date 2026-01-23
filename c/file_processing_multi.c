/*
 * Traitement multi-thread de fichiers en C avec pthread
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <ctype.h>
#include <sys/time.h>
#include <pthread.h>
#include <dirent.h>
#include <sys/stat.h>

typedef struct {
    unsigned long total_chars;
    unsigned long total_words;
    unsigned long total_lines;
} FileStats;

typedef struct {
    char **files;
    int start_idx;
    int end_idx;
    FileStats stats;
    pthread_mutex_t *stats_mutex;
} ThreadData;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

int count_words(const char *line) {
    int count = 0;
    int in_word = 0;
    
    while (*line) {
        if (isspace(*line)) {
            in_word = 0;
        } else if (!in_word) {
            in_word = 1;
            count++;
        }
        line++;
    }
    return count;
}

void process_file(const char *filepath, FileStats *stats) {
    FILE *fp = fopen(filepath, "r");
    if (!fp) return;
    
    char *line = NULL;
    size_t len = 0;
    ssize_t read;
    
    while ((read = getline(&line, &len, fp)) != -1) {
        stats->total_lines++;
        stats->total_chars += read;
        stats->total_words += count_words(line);
        
        // Simulation de traitement intensif
        // Calculer checksum multiple fois pour ralentir l'exécution
        unsigned long checksum = 0;
        for (int pass = 0; pass < 10; pass++) {  // 10 passes pour plus de CPU
            for (ssize_t i = 0; i < read; i++) {
                checksum = (checksum * 31 + line[i]) % 1000000007;
                // Ajouter des calculs supplémentaires
                checksum = (checksum + (line[i] * line[i])) % 1000000007;
            }
        }
    }
    
    free(line);
    fclose(fp);
}

void* worker_thread(void* arg) {
    ThreadData *data = (ThreadData*)arg;
    
    for (int i = data->start_idx; i < data->end_idx; i++) {
        process_file(data->files[i], &data->stats);
    }
    
    return NULL;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <directory_path> <num_threads>\n", argv[0]);
        exit(1);
    }
    
    const char *dir_path = argv[1];
    int num_threads = atoi(argv[2]);
    
    if (num_threads <= 0) {
        fprintf(stderr, "Erreur: nombre de threads invalide\n");
        exit(1);
    }
    
    // Lire la liste des fichiers
    DIR *dir = opendir(dir_path);
    if (!dir) {
        fprintf(stderr, "Erreur: impossible d'ouvrir le répertoire %s\n", dir_path);
        exit(1);
    }
    
    // Compter les fichiers d'abord
    int max_files = 1000;
    char **files = malloc(max_files * sizeof(char*));
    int num_files = 0;
    
    struct dirent *entry;
    while ((entry = readdir(dir)) != NULL && num_files < max_files) {
        if (entry->d_name[0] == '.') continue;
        
        char filepath[1024];
        snprintf(filepath, sizeof(filepath), "%s/%s", dir_path, entry->d_name);
        
        struct stat st;
        if (stat(filepath, &st) == 0 && S_ISREG(st.st_mode)) {
            files[num_files] = strdup(filepath);
            num_files++;
        }
    }
    closedir(dir);
    
    if (num_files == 0) {
        fprintf(stderr, "Aucun fichier trouvé dans %s\n", dir_path);
        exit(1);
    }
    
    // Limiter le nombre de threads au nombre de fichiers
    if (num_threads > num_files) {
        num_threads = num_files;
    }
    
    double start_time = get_time();
    
    // Créer les threads
    pthread_t *threads = malloc(num_threads * sizeof(pthread_t));
    ThreadData *thread_data = malloc(num_threads * sizeof(ThreadData));
    
    int files_per_thread = num_files / num_threads;
    int remainder = num_files % num_threads;
    
    int current_idx = 0;
    for (int t = 0; t < num_threads; t++) {
        thread_data[t].files = files;
        thread_data[t].start_idx = current_idx;
        thread_data[t].end_idx = current_idx + files_per_thread + (t < remainder ? 1 : 0);
        thread_data[t].stats = (FileStats){0, 0, 0};
        
        current_idx = thread_data[t].end_idx;
        
        pthread_create(&threads[t], NULL, worker_thread, &thread_data[t]);
    }
    
    // Attendre les threads
    FileStats total_stats = {0, 0, 0};
    for (int t = 0; t < num_threads; t++) {
        pthread_join(threads[t], NULL);
        total_stats.total_chars += thread_data[t].stats.total_chars;
        total_stats.total_words += thread_data[t].stats.total_words;
        total_stats.total_lines += thread_data[t].stats.total_lines;
    }
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat
    printf("{\"time\": %.6f, \"num_files\": %d, \"total_chars\": %lu, \"total_words\": %lu, \"total_lines\": %lu}\n",
           elapsed, num_files, total_stats.total_chars, total_stats.total_words, total_stats.total_lines);
    
    // Nettoyer
    for (int i = 0; i < num_files; i++) {
        free(files[i]);
    }
    free(files);
    free(threads);
    free(thread_data);
    
    return 0;
}
