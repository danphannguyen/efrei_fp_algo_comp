# Makefile de la version Go
#
# Tapez "make" dans le dossier go/ pour compiler le programme principal.
# Tapez "make clean" pour supprimer le programme compilé.
#
# Tous les fichiers .go du dossier sont compilés ensemble (package main) :
# un nouvel algorithme (ex. e3.go) est pris en compte sans modifier ce fichier.

GO = go
SOURCES = $(wildcard *.go)

tout: main

main: $(SOURCES)
	$(GO) build -o main $(SOURCES)

clean:
	rm -f main main.exe

.PHONY: tout clean
