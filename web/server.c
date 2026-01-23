/*
 * Serveur HTTP simple en C pour servir les graphes et l'interface web
 * Compilation: gcc -o server server.c -pthread
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <pthread.h>
#include <dirent.h>
#include <time.h>
#include <fcntl.h>

#define PORT 4321
#define BUFFER_SIZE 8192
#define MAX_PATH 512

// Structure pour passer les données au thread
typedef struct {
    int client_fd;
} thread_data_t;

// Fonction pour obtenir le type MIME d'un fichier
const char* get_mime_type(const char* filename) {
    const char* ext = strrchr(filename, '.');
    if (!ext) return "text/plain";
    
    if (strcmp(ext, ".html") == 0) return "text/html";
    if (strcmp(ext, ".css") == 0) return "text/css";
    if (strcmp(ext, ".js") == 0) return "application/javascript";
    if (strcmp(ext, ".png") == 0) return "image/png";
    if (strcmp(ext, ".jpg") == 0 || strcmp(ext, ".jpeg") == 0) return "image/jpeg";
    if (strcmp(ext, ".json") == 0) return "application/json";
    return "text/plain";
}

// Fonction pour lire un fichier et l'envoyer
int send_file(int client_fd, const char* filepath) {
    FILE* file = fopen(filepath, "rb");
    if (!file) {
        return 0;
    }
    
    // Obtenir la taille du fichier
    fseek(file, 0, SEEK_END);
    long file_size = ftell(file);
    fseek(file, 0, SEEK_SET);
    
    // En-tête HTTP
    const char* mime_type = get_mime_type(filepath);
    char header[BUFFER_SIZE];
    snprintf(header, sizeof(header),
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: %s\r\n"
        "Content-Length: %ld\r\n"
        "Access-Control-Allow-Origin: *\r\n"
        "\r\n",
        mime_type, file_size);
    
    send(client_fd, header, strlen(header), 0);
    
    // Envoyer le contenu du fichier
    char buffer[BUFFER_SIZE];
    size_t bytes_read;
    while ((bytes_read = fread(buffer, 1, sizeof(buffer), file)) > 0) {
        send(client_fd, buffer, bytes_read, 0);
    }
    
    fclose(file);
    return 1;
}

// Fonction pour lister les exécutions disponibles (JSON)
int send_executions_list(int client_fd, const char* results_dir) {
    DIR* dir = opendir(results_dir);
    if (!dir) {
        return 0;
    }
    
    char json[BUFFER_SIZE * 10] = "[\n";
    int first = 1;
    struct dirent* entry;
    
    while ((entry = readdir(dir)) != NULL) {
        if (strstr(entry->d_name, "execution_") == entry->d_name && 
            strstr(entry->d_name, ".json") != NULL) {
            
            if (!first) strcat(json, ",\n");
            first = 0;
            
            char filepath[MAX_PATH];
            snprintf(filepath, sizeof(filepath), "%s/%s", results_dir, entry->d_name);
            
            FILE* f = fopen(filepath, "r");
            if (f) {
                char line[BUFFER_SIZE];
                char exec_id[256];
                sscanf(entry->d_name, "execution_%255[^.]", exec_id);
                
                // Lire le JSON et extraire les infos principales
                strcat(json, "  {\n");
                char id_line[512];
                snprintf(id_line, sizeof(id_line), "    \"id\": \"%s\",\n", exec_id);
                strcat(json, id_line);
                
                // Variables pour stocker les données
                double mono_time = 0, multi_time = 0;
                int matrix_size = 0, num_threads = 0, iterations = 0, array_size = 0, num_files = 0;
                char task_type[64] = "unknown";
                char language[32] = "Python";
                
                // Lire toutes les lignes pour extraire les données
                while (fgets(line, sizeof(line), f)) {
                    // Temps (supporter avec et sans virgule)
                    if (strstr(line, "\"mono_time\"")) {
                        sscanf(line, "  \"mono_time\": %lf", &mono_time);
                    }
                    if (strstr(line, "\"multi_time\"")) {
                        sscanf(line, "  \"multi_time\": %lf", &multi_time);
                    }
                    
                    // Paramètres selon le type de tâche (supporter avec et sans virgule)
                    if (strstr(line, "\"matrix_size\"")) {
                        sscanf(line, "  \"matrix_size\": %d", &matrix_size);
                    }
                    if (strstr(line, "\"num_threads\"")) {
                        sscanf(line, "  \"num_threads\": %d", &num_threads);
                    }
                    if (strstr(line, "\"iterations\"")) {
                        sscanf(line, "  \"iterations\": %d", &iterations);
                    }
                    if (strstr(line, "\"array_size\"")) {
                        sscanf(line, "  \"array_size\": %d", &array_size);
                    }
                    if (strstr(line, "\"num_files\"")) {
                        sscanf(line, "  \"num_files\": %d", &num_files);
                    }
                    
                    // Type de tâche (priorité à task_type, supporter avec et sans virgule)
                    if (strstr(line, "\"task_type\"")) {
                        char temp[64];
                        if (sscanf(line, "  \"task_type\": \"%63[^\"]\"", temp) == 1) {
                            strncpy(task_type, temp, sizeof(task_type) - 1);
                            task_type[sizeof(task_type) - 1] = '\0';
                        }
                    } else if (strstr(line, "\"type\"")) {
                        char temp[64];
                        if (sscanf(line, "  \"type\": \"%63[^\"]\"", temp) == 1 && strcmp(task_type, "unknown") == 0) {
                            strncpy(task_type, temp, sizeof(task_type) - 1);
                            task_type[sizeof(task_type) - 1] = '\0';
                        }
                    }
                    
                    // Langage (supporter avec et sans virgule)
                    if (strstr(line, "\"language\"")) {
                        char temp[32];
                        if (sscanf(line, "  \"language\": \"%31[^\"]\"", temp) == 1) {
                            strncpy(language, temp, sizeof(language) - 1);
                            language[sizeof(language) - 1] = '\0';
                        }
                    }
                }
                fclose(f);
                
                // Déterminer le type si non spécifié
                if (strcmp(task_type, "unknown") == 0) {
                    if (matrix_size > 0) {
                        strncpy(task_type, "matrix", sizeof(task_type) - 1);
                    } else if (iterations > 0) {
                        strncpy(task_type, "monte_carlo", sizeof(task_type) - 1);
                    } else if (array_size > 0) {
                        strncpy(task_type, "statistics", sizeof(task_type) - 1);
                    } else if (num_files > 0) {
                        strncpy(task_type, "file_processing", sizeof(task_type) - 1);
                    }
                }
                
                // Ajouter les données au JSON
                char mono_line[256], multi_line[256];
                snprintf(mono_line, sizeof(mono_line), "    \"mono_time\": %.4f,\n", mono_time);
                snprintf(multi_line, sizeof(multi_line), "    \"multi_time\": %.4f,\n", multi_time);
                strcat(json, mono_line);
                strcat(json, multi_line);
                
                if (matrix_size > 0) {
                    char size_line[256];
                    snprintf(size_line, sizeof(size_line), "    \"matrix_size\": %d,\n", matrix_size);
                    strcat(json, size_line);
                }
                if (num_threads > 0) {
                    char threads_line[256];
                    snprintf(threads_line, sizeof(threads_line), "    \"num_threads\": %d,\n", num_threads);
                    strcat(json, threads_line);
                }
                if (iterations > 0) {
                    char iter_line[256];
                    snprintf(iter_line, sizeof(iter_line), "    \"iterations\": %d,\n", iterations);
                    strcat(json, iter_line);
                }
                if (array_size > 0) {
                    char arr_line[256];
                    snprintf(arr_line, sizeof(arr_line), "    \"array_size\": %d,\n", array_size);
                    strcat(json, arr_line);
                }
                if (num_files > 0) {
                    char files_line[256];
                    snprintf(files_line, sizeof(files_line), "    \"num_files\": %d,\n", num_files);
                    strcat(json, files_line);
                }
                
                char type_line[256], lang_line[256];
                snprintf(type_line, sizeof(type_line), "    \"task_type\": \"%s\",\n", task_type);
                snprintf(lang_line, sizeof(lang_line), "    \"language\": \"%s\"\n", language);
                strcat(json, type_line);
                strcat(json, lang_line);
                strcat(json, "  }");
            }
        }
    }
    closedir(dir);
    
    strcat(json, "\n]");
    
    // Envoyer la réponse JSON
    char header[BUFFER_SIZE];
    snprintf(header, sizeof(header),
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: application/json\r\n"
        "Access-Control-Allow-Origin: *\r\n"
        "Content-Length: %zu\r\n"
        "\r\n",
        strlen(json));
    
    send(client_fd, header, strlen(header), 0);
    send(client_fd, json, strlen(json), 0);
    
    return 1;
}

// Fonction pour obtenir les données d'une exécution spécifique
int send_execution_data(int client_fd, const char* results_dir, const char* exec_id) {
    char filepath[MAX_PATH];
    snprintf(filepath, sizeof(filepath), "%s/execution_%s.json", results_dir, exec_id);
    
    return send_file(client_fd, filepath);
}

// Fonction pour obtenir les graphes d'une exécution
int send_graph(int client_fd, const char* results_dir, const char* exec_id, const char* graph_type) {
    char filepath[MAX_PATH];
    snprintf(filepath, MAX_PATH, "%s/%s_%s.png", results_dir, graph_type, exec_id);
    
    return send_file(client_fd, filepath);
}

// Fonction pour parser la requête HTTP
void handle_request(int client_fd, const char* results_dir) {
    char buffer[BUFFER_SIZE];
    ssize_t bytes_received = recv(client_fd, buffer, sizeof(buffer) - 1, 0);
    
    if (bytes_received <= 0) {
        close(client_fd);
        return;
    }
    
    buffer[bytes_received] = '\0';
    
    // Parser la requête
    char method[16], path[256];
    sscanf(buffer, "%s %s", method, path);
    
    printf("Requête: %s %s\n", method, path);
    
    // Route: /
    if (strcmp(path, "/") == 0 || strcmp(path, "/index.html") == 0) {
        char filepath[MAX_PATH];
        snprintf(filepath, sizeof(filepath), "%s/../web/index.html", results_dir);
        if (!send_file(client_fd, filepath)) {
            // Réponse 404
            const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
            send(client_fd, not_found, strlen(not_found), 0);
        }
    }
    // Route: /api/executions
    else if (strcmp(path, "/api/executions") == 0) {
        send_executions_list(client_fd, results_dir);
    }
    // Route: /api/execution/:id
    else if (strncmp(path, "/api/execution/", 15) == 0) {
        char exec_id[256];
        sscanf(path, "/api/execution/%255s", exec_id);
        if (!send_execution_data(client_fd, results_dir, exec_id)) {
            const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
            send(client_fd, not_found, strlen(not_found), 0);
        }
    }
    // Route: /api/graph/:exec_id/:graph_type
    else if (strncmp(path, "/api/graph/", 11) == 0) {
        char exec_id[256], graph_type[256];
        sscanf(path, "/api/graph/%255[^/]/%255s", exec_id, graph_type);
        if (!send_graph(client_fd, results_dir, exec_id, graph_type)) {
            const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
            send(client_fd, not_found, strlen(not_found), 0);
        }
    }
    // Route: /static/* (CSS, JS)
    else if (strncmp(path, "/static/", 8) == 0) {
        char filepath[MAX_PATH];
        const char* static_paths[] = {
            "web/static%s",
            "../web/static%s",
            "./web/static%s",
            "web%s",
            "../web%s",
            NULL
        };
        
        int found = 0;
        for (int i = 0; static_paths[i]; i++) {
            snprintf(filepath, sizeof(filepath), static_paths[i], path + 7); // +7 pour skip "/static"
            if (access(filepath, R_OK) == 0) {
                found = 1;
                break;
            }
        }
        
        if (found && send_file(client_fd, filepath)) {
            // Succès
        } else {
            const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
            send(client_fd, not_found, strlen(not_found), 0);
        }
    }
    // Route: /results/* (images PNG)
    else if (strncmp(path, "/results/", 9) == 0) {
        char filepath[MAX_PATH];
        snprintf(filepath, sizeof(filepath), "%s/%s", results_dir, path + 9);
        if (!send_file(client_fd, filepath)) {
            const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
            send(client_fd, not_found, strlen(not_found), 0);
        }
    }
    else {
        // 404 Not Found
        const char* not_found = "HTTP/1.1 404 Not Found\r\n\r\n";
        send(client_fd, not_found, strlen(not_found), 0);
    }
    
    close(client_fd);
}

// Fonction pour obtenir le chemin absolu du répertoire results
void get_results_dir(char* buffer, size_t size) {
    // Essayer plusieurs chemins possibles
    const char* paths[] = {
        "../results",
        "./results",
        "results",
        NULL
    };
    
    for (int i = 0; paths[i]; i++) {
        char test_path[MAX_PATH];
        snprintf(test_path, sizeof(test_path), "%s/.", paths[i]);
        if (access(test_path, F_OK) == 0) {
            snprintf(buffer, size, "%s", paths[i]);
            return;
        }
    }
    
    // Par défaut
    snprintf(buffer, size, "results");
}

// Thread handler
void* handle_client(void* arg) {
    thread_data_t* data = (thread_data_t*)arg;
    int client_fd = data->client_fd;
    free(data);
    
    // Obtenir le chemin vers le répertoire results
    char results_dir[MAX_PATH];
    get_results_dir(results_dir, sizeof(results_dir));
    
    handle_request(client_fd, results_dir);
    
    return NULL;
}

int main() {
    int server_fd, client_fd;
    struct sockaddr_in server_addr, client_addr;
    socklen_t client_len = sizeof(client_addr);
    
    // Créer le socket
    server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) {
        perror("Erreur création socket");
        exit(1);
    }
    
    // Configuration du socket
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(PORT);
    
    // Bind
    if (bind(server_fd, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        perror("Erreur bind");
        exit(1);
    }
    
    // Listen
    if (listen(server_fd, 10) < 0) {
        perror("Erreur listen");
        exit(1);
    }
    
    printf("Serveur démarré sur http://0.0.0.0:%d\n", PORT);
    printf("Accessible depuis: http://localhost:%d\n", PORT);
    printf("Appuyez sur Ctrl+C pour arrêter\n");
    fflush(stdout);
    
    // Boucle principale
    while (1) {
        client_fd = accept(server_fd, (struct sockaddr*)&client_addr, &client_len);
        if (client_fd < 0) {
            perror("Erreur accept");
            continue;
        }
        
        // Créer un thread pour gérer le client
        pthread_t thread;
        thread_data_t* data = malloc(sizeof(thread_data_t));
        data->client_fd = client_fd;
        
        if (pthread_create(&thread, NULL, handle_client, data) != 0) {
            perror("Erreur création thread");
            close(client_fd);
            free(data);
        }
        
        pthread_detach(thread);
    }
    
    close(server_fd);
    return 0;
}
