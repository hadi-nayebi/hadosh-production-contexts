"""Monotone scales turn example values into three independent coordinates."""
import math
def transform(raw,knots):
 if raw<=knots[0][0]:return knots[0][1]
 for (a,y),(b,z) in zip(knots,knots[1:]):
  if raw<=b:return y+(z-y)*math.log(raw/a)/math.log(b/a)
 return knots[-1][1]

def derive(table,origin):
 rows=table['boats']
 values={k:[transform(x,ruler)*unit for x,ruler,unit in zip(row,table['scale_knots'],table['display_units'])] for k,row in rows.items()}
 mean=[sum(column)/len(rows) for column in zip(*values.values())]
 return {k:[c+x-m for c,x,m in zip(origin,row,mean)] for k,row in values.items()}
