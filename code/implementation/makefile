CXX = g++
CXXFLAGS = -std=c++17 -O2

NS := 3 5 8 20 40 80 100 150 200
IS := 1 2 3

all:
	$(CXX) $(CXXFLAGS) general.cpp -o general

clean:
	rm -f general

run_all: all
	@for n in $(NS); do \
		for i in $(IS); do \
			input="data/inputs/testcases_$${n}_$${i}.txt"; \
			echo "ejecutando $$input..."; \
			./general "$$input"; \
		done; \
	done
	@echo "Todos los archivos ejecutados"
