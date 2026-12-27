"""Mechanical scan: every .py under kit/, unit3-build/ (+proof/), draft/ ; flag files that
compute what Blender would evaluate, in plain Python (no bpy import at top level)."""
import re, json, pathlib, sys
ROOT = pathlib.Path.home()/"workspace/projects/section-zero-blender"
DIRS = ["kit", "unit3-build", "unit3-build/proof", "draft"]
PAT = {
 "transform_compose": r"def (compose|basis|local_matrix|world_matrix|mat_from|euler_to|loc_rot_scale|matrix_from|_mat4|trs)\w*|matrix_parent_inverse|parent_inverse|delta_(location|rotation|scale)|parentinv|\bmpi\b|def world_matrices|composition_expected|def \w*expected\w*",
 "fcurve_eval": r"def \w*(bezier|eval_fcurve|interp|evaluate_curve|fcurve_value|keyframe_value|eval_key|hermite)\w*|handle_(left|right)",
 "camera_model": r"def \w*(project|world_to_cam|to_screen|ndc|focal|sensor|dolly|frustum|pixel_size|screen_size|px_per)\w*|dolly|camera_expected|def chk_camera|bezier_rail|rail_point",
 "visibility_model": r"def \w*(hide|visible|presence|opacity|drawn|alpha_at)\w*",
 "fake_bpy": r"class \w*(Fake|Stub|Mock)\w*|SimpleNamespace\(|fake_bpy|stand.?in",
 "asset_gen": r"\.blend['\"]|libraries\.write|save_as_mainfile",
}
def bpy_toplevel(src):
    return bool(re.search(r"^(import bpy|from bpy|import mathutils)", src, re.M))
rows=[]
for d in DIRS:
    for p in sorted((ROOT/d).glob("*.py")):
        s=p.read_text(errors="replace")
        hits={k:len(re.findall(v,s)) for k,v in PAT.items()}
        rows.append({"file":str(p.relative_to(ROOT)),"lines":s.count("\n"),"bpy":bpy_toplevel(s),
                     "hits":{k:v for k,v in hits.items() if v}})
KNOWN={"kit/spec_eval.py":"transform_compose","kit/selftest_checks.py":"camera_model",
       "kit/check_expect.py":"transform_compose","kit/dryrun_build.py":"fake_bpy","kit/grid_asset.py":"asset_gen"}
byf={r["file"]:r for r in rows}
missing=[f for f,k in KNOWN.items() if k not in byf.get(f,{}).get("hits",{})]
json.dump({"files":rows,"known_missing":missing},open(sys.argv[1] if len(sys.argv)>1 else "/dev/stdout","w"),indent=1)
print("files",len(rows),"flagged",sum(1 for r in rows if r["hits"]),"known_missing",missing,file=sys.stderr)
assert not missing, missing
