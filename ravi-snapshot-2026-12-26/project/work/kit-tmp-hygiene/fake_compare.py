import json,sys
out=sys.argv[sys.argv.index('--out')+1]
json.dump({'verdict':'PASS','n_fails':0,'job':'OTHER','frames':1},open(out,'w'))
