"""Export a status key as a silent four-second loop for the theme guide."""
from pathlib import Path
import subprocess
import tempfile

import art

HERE=Path(__file__).resolve().parent


def frame(progress):
    # This is a diagram of state transitions. The live bar reads the hardware.
    state = art.statuses()
    step = min(10,round(10*progress))
    level = min(4,step//2)
    names = [
        ('network-off','wifi0','wifi-weak','wifi1','wifi2','wifi3','wifi4')[min(6,round(6*progress))],
        ('bluetooth-off','bluetooth','bluetooth-search','bluetooth-search','bluetooth-connected')[level],
        ('volume0','volume1','volume2','volume3','volume-boost')[level],
        ('mic-muted','mic-low','mic','mic-high','dictation')[level],
        ('night','partly-night','cloudy','partly','clear')[level],
        'agent-alert' if step < 3 else 'agent',
        ('battery' if step==0 else 'hold' if step==10 else 'charge') + str(step),
    ]
    tiles = ''.join(art.layer(state[name],'translate(%d 14)' % (14+43*i)) for i, name in enumerate(names))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 310 52" width="930" height="156">' + art.box(0,0,310,52,0,art.NIGHT) + tiles + '</svg>'


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp:
        frames=[]
        for n in range(21):
            file=Path(temp)/f'{n}.png'
            subprocess.run(['rsvg-convert','-o',file], input=frame(n/20).encode(),check=True)
            frames.append(file)
        subprocess.run(['magick','-delay','10',*frames,*frames[-2:0:-1],'-loop','0','-layers','Optimize',HERE/'states.gif'],check=True)
