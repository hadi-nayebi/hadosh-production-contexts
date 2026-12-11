import sys,json,importlib.util
s=importlib.util.spec_from_file_location("gh","/home/hatch/workspace/custom-connectors/custom.github-pat/bin/gh.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
st,res=m.call("GET",sys.argv[1]);json.dump({"status":st,"body":res},open(sys.argv[2],"w"))
print(st)
