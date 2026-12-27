import sys; sys.path.insert(0,'.'); import hub_height as H
hub=(0.1,-0.58,0.1442); tails={b:hub for b in 'abc'}
print('grid on tray 0.086 ->', bool(H.check_one_hub((0.1,-0.58,0.086),tails)))
print('trace 0.148 tails vs grid 0.1442 ->', bool(H.check_one_hub(hub,{'a':(0.1,-0.58,0.148)})))
print('per-arrow 0.134/0.148 ->', bool(H.check_one_hub(hub,{'a':(0.1,-0.58,0.134),'b':(0.1,-0.58,0.148)})))
print('tol 1e-3 refused ->', H.check_one_hub(hub,tails,tol=1e-3))
print('correct passes ->', H.check_one_hub(hub,tails)==[])
# history axis rides grid plane: head r for measured rod 0.028
import arrow_seat as S
r=S.expected_head(0.028,0.852,None,'hist')[1]/2; print('history r',r,'needed hub',0.083+r,'vs 0.1442 -> sinks',round(0.083+r-0.1442,4))
r2=S.expected_head(0.018,0.852,None,'hist')[1]/2; print('history at boat thickness 0.018 r',r2,'fits 0.1442:',0.083+r2<=0.1442+1e-9)
