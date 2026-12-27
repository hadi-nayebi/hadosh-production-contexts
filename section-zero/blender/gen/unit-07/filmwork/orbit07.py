"""Monotone Hermite interpolation. Stop the tilt before the shared space turns."""
import bisect
orbitdata=B.spec(str(S),'orbit')
arc=orbitdata['arc']
def spline(rows,t,col):
 def slope(i):return (rows[i+1][col]-rows[i][col])/(rows[i+1][0]-rows[i][0])
 def tangent(i):
  if i in (0,len(rows)-1):return 0
  a,b=slope(i-1),slope(i)
  return 0 if a*b<=0 else 2*a*b/(a+b)
 if t<=rows[0][0]:return rows[0][col]
 if t>=rows[-1][0]:return rows[-1][col]
 i=bisect.bisect_right([r[0]for r in rows],t)-1
 d=rows[i+1][0]-rows[i][0];w=(t-rows[i][0])/d
 return interp(rows[i][col],rows[i+1][col],smooth(w))+d*w*(1-w)*((1-w)*tangent(i)-w*tangent(i+1))
QA=Q@rot('Z',22)@rot('X',72)
QB=Matrix(orbitdata['camera_end']).to_quaternion()
def pose(t):
 if t<=arc[0][0]:return initial(t)
 u,d,h,l,y=[spline(arc,t,i) for i in range(1,6)]
 q=QA.slerp(QB,u)
 if t<35.2:q=initial(29.25)[1].slerp(q,ease(t,29.25,35.2))
 return base+(house-base)*h+q@V((0,0,d)),q,l,(0.,y/1280)
