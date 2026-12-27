"""Reusable global stage. The two teaching maps use the same origin and mesh library."""
from fleet import *
record=json.loads((P/'concept-space.json').read_text())
def install():
 assert list(spec['origin'])==record['boat_center'] and list(spec['direction'])==record['boat_axis']
 assert spec['distance']==record['radius']
 meshfile=P/'sources/Concepts.blend'
 assert hashlib.sha256(meshfile.read_bytes()).hexdigest()==record['meshes_sha256']
 with bpy.data.libraries.load(str(meshfile),link=True,relative=True) as (src,dst):
  dst.meshes=src.meshes
 profiles={mesh.name.split(' | ')[1]:mesh for mesh in dst.meshes}
 for k in names:
  for label in ('Shaft','Head','Pin'):ob(label+' | '+k).data=profiles['Boat '+label.lower()]
 for label in ('shaft','head'):
  ob('Mean • '+label).data=profiles['Shared '+label]
  if unit==6:ob('House mean • '+label).data=profiles['Shared '+label]
 ob('Distant | hearth').data=profiles['Origin']
 local=FF.hub('local',O);far=FF.hub('distant' if unit==5 else 'common',FAR)
 far['concept_space']='concept-space.json'
 far['shared_radius']=record['radius'];far['concept_order']=','.join(record['slots'])
 sc['current_concepts']='boat' if unit==5 else 'boat,house'
 return local,far
def wide():
 az,el,radius,h=record['wide']
 return orbit(az,el,1),radius,h
def origin_grid(hub,a,b):
 return G.occurrence(sc,hub,record['grid_scale']*spec['distance'],dict(name='common part',window=[a,b],open=49,exit=34,z_axis=True,reason='Return to the same common origin.'))
