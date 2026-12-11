# sz_job.sync without the integration merge (merges API returns 204 = nothing to merge; gh.call crashes on the empty body)
import sys, json
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/pipeline/wt/tools'); sys.argv = ['x']
import sz_job as z
d = sys.argv_d = __import__('os').path.abspath(sys.stdin.readline().strip() or '.')
s = z.load_state(d); ch, gone = z.changes(d)
if ch or gone: sys.exit('local changes: ' + ', '.join(sorted(ch) + gone))
c = z.head(s['branch']); files = z.tree_of(c); n = z.materialize(d, files, s['files'])
z.state_path(d).write_text(json.dumps({'branch': s['branch'], 'base': c, 'files': files}))
print(json.dumps({'synced': c[:7], 'downloaded': n}))
