"""Render locally installed Omarchy QML with a small Vampiric presentation layer."""
from pathlib import Path
import json
import os
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
STOCK = Path(os.getenv('OMARCHY_PATH') or '/usr/share/omarchy') / 'shell/plugins'
PLUGINS = Path.home() / '.config/omarchy/plugins'

# Only override first-party widgets and matching standalone clones. A plugin
# with a live service must use its own registered entry to keep service access.
BUTTONS = {
    'audio': 'Skin.sound(root.hasOutput, root.outputMuted, root.outputVolume, !!root.sink && root.isHeadphones(root.sink))',
    'bluetooth': 'Skin.radio(!!root.adapter && root.adapter.enabled, root.connectedDevices.length > 0, !!root.adapter && root.adapter.discovering)',
    'mv7plus': 'Skin.microphone(root.micMuted, root.autoLevel, root.gainDb)',
    'microphone': 'root.muted ? "mic-muted" : root.inUse ? "dictation" : "mic"',
    'power': 'Skin.power(root.batteryFraction, root.charging, root.chargeThresholdActive, root.batteryFull)',
    'weather': 'Skin.sky(panelLoader.item ? panelLoader.item.current : null, button.text)',
    'elsewhen': '"globe"',
    'system-update': '"update"',
    'keyboard-layout': '"keyboard"',
    'camera': '"webcam"',
    'network': 'Skin.link(root.kind, root.signalStrength, Networking.wifiEnabled)',
    'monitor': 'Quickshell.screens.length > 1 ? "monitor" : "desktop"',
    'agents': 'root.alarming ? "agent-alert" : "agent"',
}
INDICATORS = {
    'StayAwake':'coffee', 'Dnd':'dnd', 'NightLight':'nightlight',
    'PasswordlessLogin':'unlock','PasswordlessSudo':'sudo', 'Reminder':'bell',
    'RemoteSession':'remote','ScreenRecording':'record',
}
WIDGETS = {'workspaces','tray','indicators','system-update','microphone','keyboard-layout'}
PROVIDERS = {'codex':'Codex', 'copilot':'Copilot','kimi':'Kimi','opencode':'OpenCode','cursor':'Cursor',
             'claude':'Anthropic', 'grok':'GrokBuild', 'agy':'Antigravity', 'qwen':'Qwen','local':'Server',
             'vibe':'MuseCode', 'ollama':'AI', 'openrouter':'Router'}


def once(src, point, replacement):
    if src.count(point) != 1:
        raise ValueError('Widget structure changed at ' + point[:32])
    return src.replace(point, replacement)


def image(expr, extra='', prefix='../art/'):
    return '''    iconComponent: Component { Item {} }
    Image {
      anchors.centerIn: parent
      width: 16
      height: 16
      mipmap: true
      scale: parent.pressScale
      source: Qt.resolvedUrl("''' + prefix + '''" + (''' + expr + ''') + ".svg")
      ''' + extra + '''
    }
'''


def tray(src):
    src = once(src, '{ id: id, pinned: pinned, hidden: hidden }',
               'Object.assign({}, root.settings, { id: id, pinned: pinned, hidden: hidden })')
    for axis, direction in [('x','"right" : "left"'),('y','"down" : "up"')]:
        match = f'          {axis}: root.fixedAtStart ? root.revealExtent : 0\n'
        src = once(src, match, match + image('root.fixedAtStart !== root.drawerOpen ? '+direction))
    for owner in ('trayItemRoot','rowRoot'):
        match = f'icon: {owner}.modelData.icon'
        src = once(src, match, f'itemData: {owner}.modelData\n      ' + match)
    src = once(src,'readonly property bool symbolic: root.iconIsSymbolic(icon)',
               '''required property var itemData
    readonly property string design: itemData ? Skin.tray(itemData.id,itemData.title,itemData.tooltipTitle) : ""
    readonly property bool symbolic: !design && root.iconIsSymbolic(icon)
    Image {
      z: 3
      anchors.right: parent.right
      anchors.top: parent.top
      width: 10; height: 10
      visible: !!trayIconRoot.design && !!trayIconRoot.itemData && trayIconRoot.itemData.status === Status.NeedsAttention
      source: Qt.resolvedUrl("../art/warning.svg")
    }''')
    return once(src,'source: root.trayIconSource(trayIconRoot.icon)',
                'source: trayIconRoot.design ? Qt.resolvedUrl("../art/" + trayIconRoot.design + ".svg") : root.trayIconSource(trayIconRoot.icon)')


def render(name, src, original, dest):
    if name == 'tray':
        return 'import "../State.js" as Skin\n' + tray(src)
    if name == 'workspaces':
        match = '        text: shown ? root.modeGlyph(root.activeMode)'
        return once(src,match,'''        labelVisible: !shown
        Image {
          anchors.centerIn: parent
          visible: parent.shown
          width: 16
          height: 16
          scale: parent.pressScale
          source: Qt.resolvedUrl("../art/" +
            (root.activeMode === "scrolling" ? "scrolling" : root.activeMode === "floating" ? "floating" : "tile") + ".svg")
        }
''' + match)
    if name == 'indicators':
        for key,icon in INDICATORS.items():
            old = original.parent / 'indicators' / (key + '.qml')
            new = dest / 'indicators' / old.name
            new.parent.mkdir(exist_ok=True)
            mark = 'BarIndicator {\n  id: root\n'
            new.write_text(once(old.read_text(), mark, mark + image('"'+icon+'"', prefix='../../art/')))
        return once(src,'Qt.resolvedUrl("../indicators/"','Qt.resolvedUrl("indicators/"')
    if name == 'keyboard-layout':
        src = once(src,'  WidgetButton {\n    id: button','  BarIconButton {\n    id: button')
        src = once(src,'    text: root.inputLabel','    labelText: root.vertical ? "" : root.inputLabel')
    if name == 'audio':
        src = src.replace('onSinkChanged: resolveVolumeSink()', 'onSinkChanged: Qt.callLater(root.resolveVolumeSink)')
    if name == 'network':
        if 'property bool vpnShieldVisible:' in src:
            # The local network clone predates the current colour names. Its
            # panel also reads bar properties before Quickshell attaches it.
            src = 'import qs.Commons as Tint\n' + src.replace('Color.accent','Tint.Color.accent')
            for attr, fallback in [('barForeground','Tint.Color.foreground'), ('foreground','Tint.Color.foreground'),
                                   ('urgent','Tint.Color.urgent'), ('fontFamily','Style.font.family')]:
                src = src.replace('root.bar.'+attr,'(root.bar ? root.bar.' + attr + ' : ' + fallback + ')')
        src = src.replace('  IpcHandler {\n    target: "omarchy.network"', '  ShellIpc {\n    target: "omarchy.network"')
    # Preserve the original panel, actions and bindings. Replace only the
    # displayed icon. In particular HID and network polling stay upstream.
    point = '  BarIconButton {\n    id: button\n'
    extra = ''
    badge = ''
    if name == 'keyboard-layout':
        extra = 'anchors.horizontalCenterOffset: parent.vertical ? 0 : parent.labelExtent / 2'
    if name=='network':
        if 'property bool vpnShieldVisible:' in src:
            extra = 'anchors.horizontalCenterOffset: root.vpnShieldVisible ? -2 : 0'
            badge = '''    Image {
      visible: root.vpnShieldVisible
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: 7
      anchors.verticalCenterOffset: 4
      width: 10; height: 10
      source: Qt.resolvedUrl("../art/" + (root.expressShield ? "warning" : "vpn") + ".svg")
    }
'''
        elif 'property bool restricted:' in src:
            badge = '''    Image {
      visible: root.restricted
      anchors.right: parent.right
      anchors.bottom: parent.bottom
      width: 10; height: 10
      source: Qt.resolvedUrl("../art/warning.svg")
    }
'''
    if name in ('bluetooth','agents'):
        # Animate only the transient attention states, never an idle icon.
        flag = 'root.alarming' if name=='agents' else '!!root.adapter && root.adapter.discovering'
        extra = '''SequentialAnimation on opacity {
        running: ''' + flag + '''
        loops: Animation.Infinite
        NumberAnimation { to: 0.62; duration: 600; easing.type: Easing.InOutSine }
        NumberAnimation { to: 1; duration: 600; easing.type: Easing.InOutSine }
        onStopped: parent.opacity = 1
      }'''
    sprite = image(BUTTONS[name],extra)
    if name in ('bluetooth','agents'):
        sprite = sprite.replace('    Image {','    Image {\n      id: vampiricMark').replace('parent.opacity = 1','vampiricMark.opacity = 1')
    src = once(src, point, point + sprite + badge)
    if name=='agents':
        for module in ('elsewhen/Model.js','tailscale/TailscaleIcon.qml'):
            if '../panels/' + module.split('/')[0] in src:
                output = dest.parent/'panels'/module
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(STOCK/'panels'/module, output)
        # Additional providers, including Grok Bot, use the installed panel assets.
        match = '  function iconCandidatesForProvider(p, surfaceColor) {\n    if (!p) return []\n'
        if src.count(match)==1:
            src = once(src, match, match + '    var brand = ' + json.dumps(PROVIDERS) +
                       '[p.providerId]\n    if (typeof brand === "string") return [Qt.resolvedUrl("../art/app-" + brand + ".svg")]\n')
    return ('import "../State.js" as Skin\n' if 'Skin.' in src else '') + src


def widgets():
    for name in sorted(WIDGETS | set(BUTTONS)):
        if name in WIDGETS:
            stem = ''.join(w.title() for w in name.split('-'))
            manifest = STOCK/'bar/widgets'/(stem + '.manifest.json')
        else:
            manifest = (STOCK if name=='agents' else STOCK/'panels')/name/'manifest.json'
        if manifest.is_file():
            yield 'omarchy.'+name, name, manifest
    # Keep existing personal clones such as shared workspace numbering.
    for manifest in sorted(PLUGINS.glob('*/manifest.json')):
        plugin = manifest.parent.name
        if not re.fullmatch(r'[a-zA-Z0-9_-]+\.[a-zA-Z0-9_.-]+',plugin) or plugin.startswith(('omarchy.','maplepreneur.','vampiric.')):
            continue
        try:
            data = json.loads(manifest.read_text())
            ident = data.get('omarchy',{}).get('clonedFrom','')
            if data.get('id') == plugin and data.get('kinds') == ['bar-widget'] and ident in ('omarchy.workspaces','omarchy.agents','omarchy.network','omarchy.monitor'):
                yield plugin, ident.split('.')[-1], manifest
        except (ValueError,OSError,TypeError,AttributeError):
            continue


def build(cache, art):
    (cache/'art').mkdir()
    for name, contents in art.items():
        (cache/'art'/(name+'.svg')).write_text(contents)
    shutil.copyfile(HERE/'State.js', cache/'State.js')
    index = {}
    for ident, name, manifest in widgets():
        try:
            data = json.loads(manifest.read_text())
            if data.get('id') != ident:
                raise ValueError('Mismatched ID')
            widget = data['entryPoints']['barWidget']
            if not re.fullmatch(r'[a-zA-Z0-9_-]+\.qml',widget):
                raise ValueError('Nonstandard entry')
            original = manifest.parent
            target = cache/ident
            target.mkdir()
            qml = render(name, (original/widget).read_text(), original, target)
            for helper in ('displayctl.py','vpn-bar-state.sh','windscribe-status.sh','windscribe-features.sh','windscribe-connect.sh'):
                qml = qml.replace('Qt.resolvedUrl("' + helper + '")', json.dumps((original/helper).as_uri()))
            (target/widget).write_text(qml)
            data['id'] = 'vampiric.' + name
            (target/'manifest.json').write_text(json.dumps(data, indent=2)+'\n')
            # Keep dependencies in the local cache. Omarchy validates plugin
            # trees as ordinary files and rejects links, including local ones.
            for child in original.iterdir():
                if child.name in (widget, 'manifest.json') or child.is_symlink():
                    continue
                if name in WIDGETS and child.name not in ('KeyboardLayoutModel.js','TrayModel.js'):
                    continue
                if child.name in ('assets','i18n') and child.is_dir():
                    shutil.copytree(child, target/child.name, symlinks=True)
                elif name=='agents' and child.name=='Main.qml':
                    contents = child.read_text().replace('Qt.resolvedUrl("update")', json.dumps((original/'update').as_uri()))
                    (target/child.name).write_text(contents)
                elif child.is_file() and child.suffix in ('.qml','.js','.json'):
                    shutil.copy2(child, target/child.name)
            index[ident] = ident + '/' + widget
        except (ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
            print(f'Vampiric kept the original {ident} widget ({exc})', file=sys.stderr)
    (cache/'sources.json').write_text(json.dumps(index,indent=2)+'\n')
