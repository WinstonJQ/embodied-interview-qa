from pathlib import Path
import re, numpy as np
ROOT=Path(__file__).resolve().parents[1] / 'docs/interviews'
count=0
for slug in ['06_legged_control','07_perception_nav']:
 for b in re.findall(r'<details\b[\s\S]*?</details>',(ROOT/f'{slug}.md').read_text()):
  q=re.search(r'<b>(.*?)</b>',b)[1]
  codes=re.findall(r'```python\n([\s\S]*?)\n```',b)
  if not codes or any('import torch' in c for c in codes):continue
  ns={};exec(compile(codes[0],q,'exec'),ns)
  if 'CH01' in q or (slug.startswith('06') and q=='✍ H01'):
   p=ns['PID'](1,0,0,.1);assert p.position(2,0)==2
  elif 'CH02' in q or (slug.startswith('06') and q=='✍ H02'):
   p=ns['PIDAW'](1,1,0,.1,-1,1);assert p.step_clamp(10,0)==1 and p.integral==0
   p=ns['PIDAW'](1,1,0,.1,5,10);p.step_clamp(1,0);assert p.integral>0
  elif 'CH03' in q or (slug.startswith('06') and q=='✍ H03'):
   p=ns['KF'](np.eye(1),np.ones((1,1)),np.eye(1),np.zeros((1,1)),np.eye(1),np.zeros(1),np.eye(1));p.predict(np.zeros(1));p.update(np.array([2.]));assert np.allclose(p.x,[1.]) and np.allclose(p.P,[[.5]])
  elif 'CH04' in q or (slug.startswith('06') and q=='✍ H04'):
   x,P=ns['ekf_step'](np.zeros(1),np.eye(1),np.zeros(1),np.array([2.]),lambda x,u:x,lambda x:x,lambda x,u:np.eye(1),lambda x:np.eye(1),np.zeros((1,1)),np.eye(1));assert np.allclose(x,[1.]) and np.allclose(P,[[.5]])
  elif 'CH05' in q or (slug.startswith('06') and q=='✍ H05'):
   K,P=ns['dlqr'](*[np.ones((1,1)) for _ in range(4)]);assert np.allclose(K,[[.618033989]],atol=1e-6)
  elif 'CH06' in q or (slug.startswith('06') and q=='✍ H06'):
   for a in [np.array([1.,0,0,0]),np.array([0.,1,0,0]),np.array([0.,0,1,0]),np.array([.5,.5,.5,.5])]:
    R=ns['quat_to_rot'](a);a2=ns['rot_to_quat'](R);assert np.allclose(R,ns['quat_to_rot'](a2)) and np.allclose(R.T@R,np.eye(3))
  elif 'CH07' in q or (slug.startswith('06') and q=='✍ H07'):
   qn,ok=ns['ik_dls'](lambda q:q,lambda q:np.eye(3),np.zeros(3),np.array([1.,2.,3.]));assert ok and np.allclose(qn,[1,2,3],atol=1e-4)
  elif 'CH08' in q or (slug.startswith('06') and q=='✍ H08'):
   f=ns['CompFilter']();assert np.allclose(f.step([0,0,0],[0,0,9.81]),[0,0])
  elif 'CH09' in q or (slug.startswith('06') and q=='✍ H09'):
   T=ns['dh_link'](1,0,0,0);assert np.allclose(T[:3,3],[1,0,0])
  elif 'CH10' in q or (slug.startswith('06') and q=='✍ H10'):
   H,g,G,h=ns['build_mpc_qp'](*[np.ones((1,1)) for _ in range(5)],np.ones(1),3,-2,2);assert np.allclose(H,[[4,2,1],[2,3,1],[1,1,2]]) and np.allclose(g,[3,2,1]) and G.shape==(6,3) and np.allclose(h,2)
  elif 'H01' in q:
   assert np.isclose(ns['iou']([0,0,2,2],[1,1,3,3]),1/7,atol=1e-6)
  elif 'H02' in q:
   assert ns['nms'](np.array([[0.,0,2,2],[0,0,2,2],[3,3,4,4]]),np.array([.9,.8,.7]))==[0,2]
  elif 'H03' in q:
   assert ns['conv_out_dim'](32,3,1,1)==32 and ns['deconv_out_dim'](16,4,2,1)==32
  elif 'H04' in q:
   assert ns['bfs_shortest']([[0,1],[0,0]],(0,0),(1,1))==2
  elif 'H05' in q:
   assert ns['astar']([[0,1],[0,0]],(0,0),(1,1))==2 and ns['astar']([[1]],(0,0),(0,0))==-1
  elif 'H06' in q:
   cs,ls=ns['kmeans'](np.ones((4,2)),2);assert np.isfinite(cs).all() and ls.shape==(4,)
  count+=1
print('PASS:',count,'道NumPy控制、几何和导航代码用例')
