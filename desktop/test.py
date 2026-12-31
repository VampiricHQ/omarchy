"""Run the desktop installer with an isolated HOME and fake settings commands."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent

with tempfile.TemporaryDirectory(prefix='vampiric desktop ') as d:
    home = Path(d)
    settings = home/'.config/omarchy'
    current = home/'.local/state/omarchy/current'
    qt = home/'.config/qtengine/config.json'
    bin_dir = home/'bin'
    shell = settings/'shell.json'
    cache = current.parent/'vampiric-desktop/bar'
    apps = settings/'icons/vampiric'
    desktop = home/'.local/share/icons/Vampiric'
    for parent in (settings,current,qt.parent,bin_dir):
        parent.mkdir(parents=True)
    env = dict(os.environ, HOME=d, XDG_DATA_HOME=str(home/'.local/share'), PATH=str(bin_dir)+':'+os.environ['PATH'])
    for name in ('omarchy','gsettings','dconf'):
        path = bin_dir/name
        path.write_text("""#!/bin/bash
set -eu
cd "$HOME/.local/state/omarchy/current"
case "${0##*/} $1" in
  'omarchy icons')
    case "$2" in
      current) if [[ -f icons.name ]]; then cat icons.name; else echo papercraft; fi;;
      set) echo "$3" >icons.name;;
      *) exit 2;;
    esac;;
  'dconf read') if [[ -f gtk ]]; then cat gtk; fi;;
  'gsettings get') if [[ -f gtk ]]; then cat gtk; else echo "'Adwaita'"; fi;;
  'gsettings set') if [[ $4 == Vampiric ]]; then echo "'Vampiric'" >gtk; else echo "$4" >gtk; fi;;
  'gsettings reset') rm -f gtk;;
  *) exit 2;;
esac
""")
        path.chmod(0o755)

    def run(command, ok=True):
        result = subprocess.run([HERE/'manage', command], cwd=home, env=env, capture_output=True,text=True)
        assert (result.returncode==0)==ok, (command,result.stdout,result.stderr)
        if ok and result.stderr:
            raise AssertionError(result.stderr)

    def read():
        return json.loads(shell.read_text())

    original = {'bar':{'layout':{'left':['omarchy.workspaces','custom.home'],
              'right':[{'id':'omarchy.audio','custom':19},{'id':'omarchy.bluetooth','source':'user.qml'},
                       {'id':'omarchy.clock','format':'HH:mm'}, 'omarchy.tray']}},'idle':{'lock':420}}
    shell.write_text(json.dumps(original))
    qt.write_text('{"theme":{"iconTheme":"Adwaita","other":4}}')
    qt_original = qt.read_bytes()
    run('install')
    run('install')
    assert len(json.loads((cache/'sources.json').read_text()))==16
    assert len(list(apps.glob('*.svg')))==569
    assert len(list(desktop.rglob('*.svg')))==1400
    for root in (apps,desktop,cache/'art'):
        for p in root.rglob('*.svg'):
            ET.parse(p)
            assert all(k not in p.name.lower() for k in ('grok-bot','grokbot','obsidian'))
    mark = (HERE.parent/'logo/mark.svg').read_bytes()
    for icon in (apps/'t3-code.svg', apps/'t3code.svg', desktop/'scalable/apps/com.t3tools.T3Code.svg'):
        assert icon.read_bytes() == mark, icon
    assert mark.split(b"</title>")[1].split(b"</svg>")[0] in (cache/"art/app-T3CodeBadge.svg").read_bytes()
    assert not (apps/'grok-bot.svg').exists() and not (apps/'obsidian.svg').exists()
    if shutil.which('node'):
        subprocess.run(['node',HERE/'test-states.cjs',cache],check=True)
    run('on')
    run('on')
    bar = read()['bar']['layout']
    assert Path(bar['left'][0]['source']).is_file()
    assert bar['left'][1]=='custom.home'
    assert Path(bar['right'][0]['source']).is_file() and bar['right'][0]['custom']==19
    assert bar['right'][1]['source']=='user.qml'
    assert (current/'gtk').read_text().strip()=="'Vampiric'"
    assert (current/'icons.name').read_text().strip()=='vampiric'
    assert json.loads(qt.read_text())['theme']['iconTheme']=='Vampiric'
    run('off')
    run('off')
    assert qt_original==qt.read_bytes()
    assert not (current/'icons.name').exists() and not (current/'gtk').exists()
    assert read()==original
    (current/'icons.name').write_text('original\n')
    (current/'gtk').write_text("'Breeze'\n")
    run('on')
    modified=read()
    modified['bar']['layout']['right'][0].update(custom=20,source='later.qml')
    shell.write_text(json.dumps(modified))
    qt.write_text('{"theme":{"iconTheme":"User"}}')
    (current/'icons.name').write_text('manual\n')
    run('off')
    assert read()['bar']['layout']['right'][0]=={'id':'omarchy.audio','source':'later.qml','custom':20}
    assert json.loads(qt.read_text())['theme']['iconTheme']=='User'
    assert (current/'icons.name').read_text().strip()=='manual'
    assert (current/'gtk').read_text().strip()=="'Breeze'"
    (apps/'custom.svg').write_text('keep')
    run('install',False)
    run('uninstall',False)
    assert (apps/'custom.svg').read_text()=='keep'
    (apps/'custom.svg').unlink()
    run('uninstall')
    assert not any(p.exists() for p in (apps,desktop,cache))
    run('uninstall')
    print('Vampiric desktop lifecycle and alias checks passed.')
