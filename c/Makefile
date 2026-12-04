# Makefile de la version C
#
# Tapez "make" dans le dossier c/ pour compiler le programme principal (main)
# et le lanceur de mesure de la mémoire.
# Tapez "make clean" pour supprimer les programmes compilés.

CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra

tout: main lanceur_memoire

main: main.c E1.c E1.h E2.c E2.h E3.c E3.h complement.c complement.h commun.c commun.h
	$(CC) $(CFLAGS) -o main main.c E1.c E2.c E3.c complement.c commun.c

# Lanceur utilisé par scripts/mesurer.py pour mesurer la mémoire
# (Linux, macOS et WSL uniquement, inutile sous Windows).
lanceur_memoire: lanceur_memoire.c
	$(CC) $(CFLAGS) -o lanceur_memoire lanceur_memoire.c

clean:
	rm -f main main.exe lanceur_memoire
