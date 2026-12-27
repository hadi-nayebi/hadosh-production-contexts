import os
HERE = os.path.dirname(os.path.abspath(__file__))
for name in ("probe-before.log", "probe-after.log", "plants-before.log",
             "plants-after.log", "test-evidence.log"):
    lines = open(os.path.join(HERE, name)).read().splitlines()
    print(name, "PASS", sum(l.startswith("PASS ") for l in lines),
          "FAIL", sum(l.startswith("FAIL ") for l in lines))
