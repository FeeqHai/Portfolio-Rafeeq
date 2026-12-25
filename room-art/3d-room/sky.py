from PIL import Image; import numpy as np
K=[(0,(70,78,142)),(.38,(140,112,170)),(.62,(236,150,140)),(.8,(255,200,140)),(1,(255,220,170))]; y=np.linspace(0,1,1100); a=np.stack([np.interp(y,[k[0] for k in K],[k[1][c] for k in K]) for c in range(3)],1)
Image.fromarray(np.repeat(a[:,None],8,1).round().astype('uint8')).save('sky.png')
