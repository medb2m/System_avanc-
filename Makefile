# Makefile pour compiler le serveur web C

CC = gcc
CFLAGS = -Wall -Wextra -O2 -pthread
TARGET = web/server
SOURCE = web/server.c

# Répertoire des résultats
RESULTS_DIR = results

.PHONY: all clean run

all: $(TARGET)

$(TARGET): $(SOURCE)
	$(CC) $(CFLAGS) -o $(TARGET) $(SOURCE)
	@echo "✓ Serveur compilé avec succès"
	@mkdir -p $(RESULTS_DIR)

clean:
	rm -f $(TARGET)
	@echo "✓ Nettoyage terminé"

run: $(TARGET)
	@echo "Démarrage du serveur sur http://localhost:4321"
	./$(TARGET)

install-deps:
	@echo "Installation des dépendances Python..."
	@echo "⚠️  Utilisez plutôt: ./setup.sh (créera un environnement virtuel)"
	@if [ -d "venv" ]; then \
		. venv/bin/activate && pip install -r requirements.txt; \
	else \
		echo "Création de l'environnement virtuel..."; \
		python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt; \
	fi

help:
	@echo "Commandes disponibles:"
	@echo "  make          - Compile le serveur"
	@echo "  make run      - Compile et lance le serveur"
	@echo "  make clean    - Nettoie les fichiers compilés"
	@echo "  make install-deps - Installe les dépendances Python"
