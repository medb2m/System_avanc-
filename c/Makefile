# Makefile pour compiler les calculatrices C

CC = gcc
CFLAGS = -Wall -Wextra -O2 -pthread
TARGET_MONO = calculator_mono
TARGET_MULTI = calculator_multi

.PHONY: all clean

all: $(TARGET_MONO) $(TARGET_MULTI)

$(TARGET_MONO): calculator_mono.c
	$(CC) $(CFLAGS) -o $(TARGET_MONO) calculator_mono.c
	@echo "✓ $(TARGET_MONO) compilé"

$(TARGET_MULTI): calculator_multi.c
	$(CC) $(CFLAGS) -o $(TARGET_MULTI) calculator_multi.c
	@echo "✓ $(TARGET_MULTI) compilé"

clean:
	rm -f $(TARGET_MONO) $(TARGET_MULTI)
	@echo "✓ Nettoyage terminé"

install: all
	@mkdir -p ../bin
	@cp $(TARGET_MONO) ../bin/
	@cp $(TARGET_MULTI) ../bin/
	@echo "✓ Binaires installés dans ../bin/"
