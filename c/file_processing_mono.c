/*
 * Traitement mono-thread de fichiers en C
 * Opérations: lecture, parsing, comptage de mots, statistiques
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <ctype.h>
#include <sys/time.h>
#include <dirent.h>
#include <sys/stat.h>

typedef struct {
    unsigned long total_chars;
    unsigned long total_words;
    unsigned long total_lines;
    unsigned long unique_words;
} FileStats;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return tv.tv_sec + tv.tv_usec / 1000000.0;
}

// Compter les mots dans une ligne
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

// Traiter un seul fichier
void process_file(const char *filepath, FileStats *stats) {
    FILE *fp = fopen(filepath, "r");
    if (!fp) {
        fprintf(stderr, "Erreur: impossible d'ouvrir %s\n", filepath);
        return;
    }
    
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

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <directory_path>\n", argv[0]);
        exit(1);
    }
    
    const char *dir_path = argv[1];
    
    FileStats stats = {0, 0, 0, 0};
    int num_files = 0;
    
    double start_time = get_time();
    
    // Lire tous les fichiers du répertoire
    DIR *dir = opendir(dir_path);
    if (!dir) {
        fprintf(stderr, "Erreur: impossible d'ouvrir le répertoire %s\n", dir_path);
        exit(1);
    }
    
    struct dirent *entry;
    while ((entry = readdir(dir)) != NULL) {
        // Ignorer . et .. et fichiers cachés
        if (entry->d_name[0] == '.') continue;
        
        char filepath[1024];
        snprintf(filepath, sizeof(filepath), "%s/%s", dir_path, entry->d_name);
        
        // Vérifier que c'est un fichier régulier
        struct stat st;
        if (stat(filepath, &st) == 0 && S_ISREG(st.st_mode)) {
            process_file(filepath, &stats);
            num_files++;
        }
    }
    
    closedir(dir);
    
    double end_time = get_time();
    double elapsed = end_time - start_time;
    
    // Afficher le résultat (format JSON pour le parsing Python)
    printf("{\"time\": %.6f, \"num_files\": %d, \"total_chars\": %lu, \"total_words\": %lu, \"total_lines\": %lu}\n",
           elapsed, num_files, stats.total_chars, stats.total_words, stats.total_lines);
    
    return 0;
}
