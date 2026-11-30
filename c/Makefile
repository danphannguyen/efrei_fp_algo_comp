# Makefile du kit
#
# Tapez "make" dans le dossier c/ pour compiler le programme d'exemple
# et le lanceur de mesure de la mémoire.
# Tapez "make clean" pour supprimer le programme compilé.
#
# Pour votre projet, copiez la règle "exemple" et remplacez
# "exemple" par le nom de votre fichier.

CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra

tout: exemple lanceur_memoire

exemple: exemple.c commun.c commun.h
	$(CC) $(CFLAGS) -o exemple exemple.c commun.c

# Lanceur utilisé par scripts/mesurer.py pour mesurer la mémoire
# (Linux, macOS et WSL uniquement, inutile sous Windows).
lanceur_memoire: lanceur_memoire.c
	$(CC) $(CFLAGS) -o lanceur_memoire lanceur_memoire.c

clean:
	rm -f exemple exemple.exe lanceur_memoire
