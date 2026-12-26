cd ~/workspace/projects/section-zero-blender
V6=unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend
G=work/rev-screen-floors-2/gate
echo "-- U2 GEN, skill order (GEN first, then library)"; time python3 unit3-build/census_screen_floors.py gate $G --dump unit2-build/dump gen --blend unit2-build/Picture-02-GEN.blend --blend unit2-build/assets/u2_props.blend; echo "rc=$?"
echo "-- U3 v6 whole"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6; echo "rc=$?"
echo "-- U3 v6 C2 843-1300"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --range 843-1300; echo "rc=$?"
echo "-- range bad spelling 842"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --range 842; echo "rc=$?"
echo "-- range reversed"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend $V6 --range 900-800; echo "rc=$?"
echo "-- wrong blend (U2 props for v6 dump)"; python3 unit3-build/census_screen_floors.py gate $G --dump unit3-build/dump v6 --blend unit2-build/assets/u2_props.blend; echo "rc=$?"
