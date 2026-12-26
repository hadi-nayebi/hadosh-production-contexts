#!/bin/bash
cd ~/workspace/projects/section-zero-blender
V6=unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend
G=work/screen-floors-2/gate
echo "-- C1 on v6 dump, range 1-842"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --range 1-842; echo "rc=$?"
echo "-- whole v6"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6; echo "rc=$?"
echo "-- approved U2 GEN whole"; python3 unit3-build/census_screen_floors.py gate $G --dump unit2-build/dump gen --blend unit2-build/assets/u2_props.blend --blend unit2-build/Picture-02-GEN.blend; echo "rc=$?"
echo "-- no blend"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6; echo "rc=$?"
echo "-- missing dump dir"; python3 unit3-build/census_screen_floors.py gate $G --dump /nonexistent v6 --blend $V6; echo "rc=$?"
echo "-- --sample refused"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --sample 3; echo "rc=$?"
echo "-- range past dump"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --range 4000-5000; echo "rc=$?"
