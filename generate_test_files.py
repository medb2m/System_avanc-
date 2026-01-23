#!/usr/bin/env python3
"""
Générateur de fichiers de test pour le traitement parallèle
"""
import os
import random
import string

def generate_random_text(num_words):
    """Génère un texte aléatoire avec un nombre de mots donné"""
    words = []
    word_list = [
        'parallèle', 'thread', 'processus', 'performance', 'speedup',
        'ordinateur', 'système', 'calcul', 'algorithme', 'optimisation',
        'matrice', 'données', 'fichier', 'traitement', 'concurrent',
        'synchronisation', 'mutex', 'pthread', 'multiprocessing', 'GIL',
        'efficacité', 'scalabilité', 'latence', 'débit', 'ressource'
    ]
    
    for _ in range(num_words):
        word = random.choice(word_list)
        words.append(word)
        
        # Ajouter de la ponctuation aléatoirement
        if random.random() < 0.1:
            words.append(random.choice(['.', ',', '!', '?']))
    
    return ' '.join(words)

def create_test_files(output_dir, num_files=100, words_per_file=10000):
    """
    Crée des fichiers de test
    
    Args:
        output_dir: Répertoire de sortie
        num_files: Nombre de fichiers à créer
        words_per_file: Nombre de mots par fichier
    """
    os.makedirs(output_dir, exist_ok=True)
    
    total_size = 0
    
    print(f"Génération de {num_files} fichiers avec ~{words_per_file} mots chacun...")
    print(f"Répertoire: {output_dir}")
    
    for i in range(num_files):
        filepath = os.path.join(output_dir, f"test_file_{i:04d}.txt")
        
        # Générer le texte
        text = generate_random_text(words_per_file)
        
        # Formater en lignes de ~80 caractères
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            word_len = len(word) + 1  # +1 pour l'espace
            if current_length + word_len > 80 and current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
                current_length = word_len
            else:
                current_line.append(word)
                current_length += word_len
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Écrire le fichier
        content = '\n'.join(lines) + '\n'
        with open(filepath, 'w') as f:
            f.write(content)
        
        file_size = len(content)
        total_size += file_size
        
        if (i + 1) % 10 == 0:
            print(f"  Créé {i + 1}/{num_files} fichiers...")
    
    avg_size_kb = (total_size / num_files) / 1024
    total_size_mb = total_size / (1024 * 1024)
    
    print(f"\n✓ Terminé!")
    print(f"  Total: {num_files} fichiers")
    print(f"  Taille moyenne: {avg_size_kb:.2f} KB")
    print(f"  Taille totale: {total_size_mb:.2f} MB")
    
    return num_files, avg_size_kb

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Génère des fichiers de test pour le traitement parallèle")
    parser.add_argument("--output", "-o", default="test_files", help="Répertoire de sortie (défaut: test_files)")
    parser.add_argument("--num-files", "-n", type=int, default=100, help="Nombre de fichiers (défaut: 100)")
    parser.add_argument("--words", "-w", type=int, default=10000, help="Mots par fichier (défaut: 10000)")
    
    args = parser.parse_args()
    
    create_test_files(args.output, args.num_files, args.words)
