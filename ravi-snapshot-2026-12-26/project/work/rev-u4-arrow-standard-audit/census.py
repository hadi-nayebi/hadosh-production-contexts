import importlib.util, re
spec=importlib.util.spec_from_file_location('audit','audit.py'); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
meta,geom,objs,mw,pres=A.load(); keys=meta['keys']
syn=re.compile(r'cone|pointer|tip|needle|indicator|dart|wedge|barb',re.I)
outside=[k for k in keys if syn.search(k) and not A.BROAD.search(k)]
print('synonym_outside_broad',len(outside),outside)
print('count_outside',len(outside))
