#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 -fopenmp -fPIC -ffast-math -shared emission09.cc -o emission-$$.so
mv emission-$$.so emission09.so
