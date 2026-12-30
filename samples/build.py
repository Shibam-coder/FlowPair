"""Recreate the three synthetic run sets and embedded browser examples."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
header='pair,variant,setup,speed_m_s,density_kg_m3,gross_drag_n,tare_n'
S={}
for name in ['signal','trap','fault']:
 rows=[header]
 for i in range(8):
  base=0.013+(i%3)*.00008
  for design in ['base','change']:
   change=design=='change'; s=16+i*0.25; v=s*((.96 if name=='trap' else 1.005) if change else 1)
   fac=([.94,.95,.935,.952,.942,.93,.954,.947][i] if name!='trap' else [1.001,.998,1.003,1.002,1.001,1.002,.999,1.003][i]) if change else 1
   setup='rigA_zeroYaw';t=.040 if not change else .044;rho=1.20+(i%2)*.002
   if name=='fault' and change:
    if i==0:v*=.85
    if i==1:setup='rigA_yaw3'
    if i==2:continue
   g=.5*rho*v*v*base*fac+t
   if name=='fault' and change and i==3:g=t-.004
   rows.append(f'P{i+1:02},{design},{setup},{v:.5f},{rho:.4f},{g:.7f},{t:.4f}')
 S[name]='\n'.join(rows)+'\n'; (root/(name+'.csv')).write_text(S[name],encoding='utf-8')
(root.parent/'samples.js').write_text('window.FLOW_SAMPLES='+json.dumps(S)+';\n',encoding='utf-8')
