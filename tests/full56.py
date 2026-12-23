from verify import *
import hashlib
fixture=Path('/System/Library/Image Capture/Automatic Tasks/MakePDF.app/Contents/Resources/vert.jpg').read_bytes()
sc=dict(share=URL,desk=['gated','full56'],mob='gated',release={},status=404,sample=base64.b64encode(fixture).decode())
ph=Phone(plists['zh-TW'],sc)
try:
 ph.run()
 assert len(ph.photos)==3 and ph.photos[0].data==fixture and ph.photos[2].data[4:]==b'c.jpg'
 assert len(ph.alerts)==1 and ph.alerts[0].startswith('LOGIN') and ph.presented==1
 assert ph.events==[('check',3)] and ph.opened==1 and ph.polls and not ph.noise
 assert ph.got==['src56.mp4','a56.m4a'] and ph.kb==11255, (ph.got,ph.kb)
 fmt,details,duration=media(ph.photos[1])
 assert fmt==FULL and abs(duration-56)<0.12 and int(details['nb_frames'])==3360,(fmt,duration,details)
 print('PASS gated + login + mixed + default/return + saved all 3 before offline 404; login only')
 print('PASS original JPEG input and Photos handoff SHA-256',hashlib.sha256(fixture).hexdigest(),len(fixture),'bytes')
 print('PASS',fmt,duration,'s',details['nb_frames'],'frames',ph.kb,'kbps target',len(ph.photos[1].data),'bytes')
finally:shutil.rmtree(ph.box,ignore_errors=True)
