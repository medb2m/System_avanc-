# Makefile pour compiler les calculatrices C
CC = gcc
CFLAGS = -Wall -Wextra -O3 -march=native -funroll-loops -pthread -lm -ffast-math -flto -fomit-frame-pointer
TARGET_MONO = calculator_mono
TARGET_MULTI = calculator_multi
TARGET_HYBRID = calculator_hybrid
TARGET_MONTE_MONO = monte_carlo_mono
TARGET_MONTE_MULTI = monte_carlo_multi
TARGET_MONTE_HYBRID = monte_carlo_hybrid
TARGET_STATS_MONO = statistics_mono
TARGET_STATS_MULTI = statistics_multi
TARGET_STATS_HYBRID = statistics_hybrid
TARGET_FILE_MONO = file_processing_mono
TARGET_FILE_MULTI = file_processing_multi

ALL_TARGETS = $(TARGET_MONO) $(TARGET_MULTI) $(TARGET_HYBRID) \
              $(TARGET_MONTE_MONO) $(TARGET_MONTE_MULTI) $(TARGET_MONTE_HYBRID) \
              $(TARGET_STATS_MONO) $(TARGET_STATS_MULTI) $(TARGET_STATS_HYBRID) \
              $(TARGET_FILE_MONO) $(TARGET_FILE_MULTI)

.PHONY: all clean

all: $(ALL_TARGETS)

$(TARGET_MONO): calculator_mono.c
	$(CC) $(CFLAGS) -o $(TARGET_MONO) calculator_mono.c
	@echo "✓ $(TARGET_MONO) compilé"

$(TARGET_MULTI): calculator_multi.c
	$(CC) $(CFLAGS) -o $(TARGET_MULTI) calculator_multi.c
	@echo "✓ $(TARGET_MULTI) compilé"

$(TARGET_HYBRID): calculator_hybrid.c
	$(CC) $(CFLAGS) -o $(TARGET_HYBRID) calculator_hybrid.c
	@echo "✓ $(TARGET_HYBRID) compilé"

$(TARGET_MONTE_MONO): monte_carlo_mono.c
	$(CC) $(CFLAGS) -o $(TARGET_MONTE_MONO) monte_carlo_mono.c
	@echo "✓ $(TARGET_MONTE_MONO) compilé"

$(TARGET_MONTE_MULTI): monte_carlo_multi.c
	$(CC) $(CFLAGS) -o $(TARGET_MONTE_MULTI) monte_carlo_multi.c
	@echo "✓ $(TARGET_MONTE_MULTI) compilé"

$(TARGET_STATS_MONO): statistics_mono.c
	$(CC) $(CFLAGS) -o $(TARGET_STATS_MONO) statistics_mono.c -lm
	@echo "✓ $(TARGET_STATS_MONO) compilé"

$(TARGET_STATS_MULTI): statistics_multi.c
	$(CC) $(CFLAGS) -o $(TARGET_STATS_MULTI) statistics_multi.c -lm
	@echo "✓ $(TARGET_STATS_MULTI) compilé"

$(TARGET_MONTE_HYBRID): monte_carlo_hybrid.c
	$(CC) $(CFLAGS) -o $(TARGET_MONTE_HYBRID) monte_carlo_hybrid.c
	@echo "✓ $(TARGET_MONTE_HYBRID) compilé"

$(TARGET_STATS_HYBRID): statistics_hybrid.c
	$(CC) $(CFLAGS) -o $(TARGET_STATS_HYBRID) statistics_hybrid.c -lm
	@echo "✓ $(TARGET_STATS_HYBRID) compilé"

$(TARGET_FILE_MONO): file_processing_mono.c
	$(CC) $(CFLAGS) -o $(TARGET_FILE_MONO) file_processing_mono.c
	@echo "✓ $(TARGET_FILE_MONO) compilé"

$(TARGET_FILE_MULTI): file_processing_multi.c
	$(CC) $(CFLAGS) -o $(TARGET_FILE_MULTI) file_processing_multi.c
	@echo "✓ $(TARGET_FILE_MULTI) compilé"

clean:
	rm -f $(ALL_TARGETS)
	@echo "✓ Nettoyage terminé"

install: all
	@mkdir -p ../bin
	@cp $(ALL_TARGETS) ../bin/
	@echo "✓ Binaires installés dans ../bin/"
