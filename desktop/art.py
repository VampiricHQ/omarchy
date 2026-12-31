"""Vampiric desktop icon originals. All coordinates use a 24-unit grid."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
INK, NIGHT, PANEL = '#181926', '#282A36', '#44475A'
WHITE, LILAC, PINK, CYAN = '#F8F8F2', '#BD93F9', '#FF79C6', '#8BE9FD'
MINT, YELLOW, CORAL = '#50FA7B', '#F1FA8C', '#FF616E'


def line(d, colour=LILAC, w=2.25):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def shape(d, colour):
    return f'<path d="{d}" fill="{colour}" fill-rule="evenodd"/>'


def dot(x, y, r=1.5, c=PINK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def box(x, y, w, h, r, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def ring(x, y, r, c=LILAC, width=2.1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="{width}"/>'


def layer(s, transform):
    return f'<g transform="{transform}">{s}</g>'


def svg(s):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 24 24">' + s + '</svg>\n'


# Reuse the menu artwork without a second crest around the T3 Code icon.
TECH_MARK = (HERE.parent/'logo/mark.svg').read_text()
TECH = layer(TECH_MARK.split('</title>', 1)[1].split('</svg>', 1)[0], 'scale(.1875)')

# The Web asset already uses a 24-unit view box.
V = (HERE.parent/'logo/marks/vampiric-web.svg').read_text().split('</title>', 1)[1].split('</svg>', 1)[0]
DROP = 'M12 1C11 5 4 10 4 15a8 8 0 1 0 16 0C20 10 13 5 12 1Z'
MOON = shape('M16 2C9 10 14 17 22 15A10.4 10.4 0 1 1 16 2', LILAC) + line('M18 5v6M15 8h6', PINK, 1.8)
SLASH = line('M3 3L21 21', INK, 5) + line('M3 3L21 21', CORAL, 2.5)
MONITOR = line('M3 4H21V17H3ZM12 17V21M8 21H16', LILAC) + line('M7 13L11 8 14 11 17 8', CYAN, 2)
GLOBE = ring(12,12,9,LILAC) + line('M3 12H21M12 3Q4 12 12 21Q20 12 12 3', CYAN, 1.9)
KEYS = line('M2 5H22V19H2Z',LILAC) + line('M8 15.5H16', PINK, 1.7) + ''.join(dot(x,y,1,CYAN) for x in (6,10,14,18) for y in (8.5,12))
MIC = box(8,2,8,13,4,LILAC) + line('M5 11A7 7 0 0 0 19 11M12 18V22M9 22H15',PINK)
HEADSET = line('M3 15V12A9 9 0 1 1 21 12V15',LILAC,2.7) + box(1,12,6.8,9,2.5,PINK) + box(16.2,12,6.8,9,2.5,PINK)
WIFI = ['M2 8Q12 0 22 8','M5 12Q12 6 19 12','M8 16Q12 12 16 16']
AGENT = shape('M1 5L7 8Q12 5 17 8L23 5L21 15Q20 20 12 20Q4 20 3 15Z',LILAC) + box(5,10,14,7,3,INK) + dot(9,13.5,1.6,CYAN) + dot(15,13.5,1.6,PINK) + shape('M8 19H11L10 22ZM13 19H16L14 22Z',WHITE)
WARNING = shape('M12 1L23 22H1Z',YELLOW) + line('M12 8V14', INK, 2.5) + dot(12,18,1.4,INK)
BELL = line('M4 17Q6 15 6 10A6 6 0 0 1 18 10Q18 15 20 17ZM12 4V2',LILAC) + line('M10 21H14',PINK,2.5)
LOCK = box(4,10,16,12,3,LILAC) + line('M12 14V17',INK,3)
CAM = line('M2 7H6L8 4H16L18 7H22V20H2Z',LILAC) + ring(12,13,4,PINK)
SUN = dot(12,12,5,YELLOW) + ''.join(layer(line('M12 2V4',YELLOW),'rotate(%s 12 12)'%n) for n in range(0,360,45))
CLOUD = shape('M6 16A4.5 4.5 0 0 1 5.4 7A7 7 0 0 1 18.8 8A4 4 0 0 1 18 16Z',LILAC) + line('M8 7Q10 3 14 5',WHITE,1.8)


def statuses():
    a = {
        'night': MOON, 'clear': SUN, 'nightlight': MOON + dot(19,19,2.8,YELLOW),
        'cloudy': layer(CLOUD,'translate(0 3)'),
        'partly': layer(SUN,'translate(7 -1) scale(.72)') + layer(CLOUD,'translate(0 8) scale(.84)'),
        'partly-night': layer(MOON,'translate(7 -1) scale(.75)') + layer(CLOUD,'translate(0 8) scale(.84)'),
        'rain': CLOUD + line('M7 19L5 22M13 19L11 22M19 19L17 22',CYAN),
        'drizzle': CLOUD + dot(7,20,1.4,CYAN) + dot(12,21,1.4,CYAN) + dot(17,20,1.4,CYAN),
        'fog': CLOUD + line('M2 19H16M9 22H21',CYAN,1.7),
        'sleet': CLOUD + line('M6 19L4 22M18 19L16 22',CYAN) + dot(11,20,1.7,WHITE),
        'snow': CLOUD + ''.join(dot(x,20,1.9,WHITE) for x in (6,12,18)),
        'storm': CLOUD + shape('M12 10H17L13 15H17L9 24L11 18H8Z',INK) + shape('M13 11H15L12 16H15L10 22L12 17H9Z',YELLOW),
        'unknown': ring(12,12,9) + line('M9 9A3 3 0 1 1 12 12V13',CYAN) + dot(12,17),
        'agent': AGENT, 'agent-alert': AGENT + dot(19,5,4,CORAL) + dot(19,5,1.5,WHITE),
        'keyboard': KEYS, 'globe': GLOBE, 'mic': MIC, 'mic-muted': MIC + SLASH,
        'mic-high': MIC + line('M18 5H22M20 3V7',MINT,2), 'mic-low': MIC + line('M18 5H22',YELLOW,2),
        'dictation': MIC + dot(19,5,2.8,MINT), 'headphones': HEADSET, 'headphones-muted': HEADSET + SLASH,
        'monitor': layer(MONITOR,'translate(6 1) scale(.8)') + box(0,8,16,14,1,NIGHT)+layer(MONITOR,'translate(0 7) scale(.7)'), 'desktop': MONITOR, 'webcam': CAM + dot(20,5,3,MINT),
        'warning': WARNING, 'bell': BELL, 'dnd': BELL + SLASH,
        'sudo': LOCK + line('M7 10V7A5 5 0 0 1 17 7V10',CORAL),
        'unlock': LOCK + line('M7 10V7A5 5 0 0 1 17 7',YELLOW),
        'record': ring(12,12,9,CORAL) + dot(12,12,5,PINK),
        'timer': ring(12,13,8.5) + line('M10 1.5H14M12 13L16 9',CYAN),
        'remote': MONITOR + dot(19,6,4,PINK) + line('M19 4V8',INK,1.7),
        'coffee': line('M3 9H17V15Q17 20 10 20Q3 20 3 15ZM17 9H19A3 3 0 0 1 19 15H17',LILAC)
                  + line('M7 5L8 2M12 5L13 2',PINK),
        'update': line('M3 10A9 9 0 0 1 19 6L21 9M21 4V9H16',CYAN) + line('M21 14A9 9 0 0 1 5 18L3 15M3 20V15H8',PINK),
        'ethernet': line('M4 18V5H20V18H16V21H8V18ZM8 5V10M12 5V10M16 5V10',LILAC) + line('M10 15H14',MINT),
        'vpn': shape('M12 1L22 5Q22 18 12 23Q2 18 2 5Z',MINT) + line('M7 11L11 15L17 8',INK,3),
        'tile': box(2,4,9,16,2,LILAC) + box(13,4,9,7,2,PINK) + box(13,13,9,7,2,CYAN),
        'floating': box(2,3,15,13,2,LILAC)+box(7,8,16,14,3,INK)+box(9,10,13,10,2,PINK),
        'scrolling': box(1,5,4,14,1,CYAN)+box(7,3,10,18,2,LILAC)+box(19,5,4,14,1,PINK),
    }
    for ix,name in enumerate(('up','right','down','left')):
        a[name] = layer(line('M6 15L12 8L18 15',LILAC,3),'rotate(%d 12 12)'%(90*ix))
    for v,name in enumerate(('wifi-weak','wifi1','wifi2','wifi3','wifi4')):
        a[name] = ''.join(line(path,CYAN if 3-i <= v else '#676885',2.8) for i,path in enumerate(WIFI)) + dot(12,20,2.2,MINT if v==4 else PINK)
    a['wifi0'] = ''.join(line(p,'#777991',2.8) for p in WIFI) + line('M10 17L14 21M14 17L10 21',PINK)
    a['network-off'] = a['wifi0'] + SLASH
    a['bluetooth'] = line('M5 6L17 17L10 22V2L17 7L5 18',LILAC,2.6)
    a['bluetooth-off'] = a['bluetooth'] + SLASH
    a['bluetooth-connected'] = a['bluetooth'] + dot(20,12,2.1,MINT) + dot(3,12,1.6,MINT)
    a['bluetooth-search'] = a['bluetooth'] + line('M20 9Q23 12 20 15',CYAN)
    horn = shape('M1 9H6L12 4V20L6 15H1Z',LILAC)
    a['volume0'] = horn + line('M15 9L21 15M15 15L21 9',CORAL)
    a['silent'] = horn + line('M16 12H21',PINK)
    for n in range(1,5):
        c = YELLOW if n==4 else CYAN
        a['volume-boost' if n==4 else 'volume'+str(n)] = horn + ''.join(line(path,c,1.8) for path in ('M14.5 10Q16 12 14.5 14','M17 7Q21 12 17 17','M20 4Q26 12 20 20')[:n])
        a['phones'+str(n)] = HEADSET + ''.join(dot(11.8,18-j*3,1.2,c) for j in range(n))
    for n in range(11):
        base = box(1,5,20,14,3,LILAC) + box(21,9,2,6,1,LILAC) + box(3,7,16,10,1,INK)
        c = CORAL if n<2 else YELLOW if n<4 else MINT
        a['battery'+str(n)] = base + box(4,8,1.4*n,8,1,c)
        a['hold'+str(n)] = base + box(4,13,1.4*n,3,1,c) + line('M9 7V10M13 7V10',YELLOW)
        a['charge'+str(n)] = base + box(4,13,1.4*n,3,1,c) + shape('M11 0H18L14 5H19L8 13L10 8H5Z',INK) + shape('M12 1H16L12 6H16L9 12L12 7H7Z',PINK)
    return a

# Compact line lettering, used only for apps people recognise by initials.
ABC = {
 'A':'M0 10L3 0L6 10M1 7H5','B':'M0 0V10H3C7 10 7 5 3 5H0H3C7 5 7 0 3 0Z','C':'M6 1C-1-3-2 13 6 9',
 'D':'M0 0V10Q6 10 6 5T0 0Z','E':'M6 0H0V10H6M0 5H5','F':'M6 0H0V10M0 5H5',
 'G':'M6 1C-2-4-2 14 6 9V5H4','H':'M0 0V10M6 0V10M0 5H6','I':'M0 0H6M3 0V10M0 10H6',
 'J':'M0 0H6V7Q5 12 0 9','K':'M0 0V10M6 0L0 5L6 10','L':'M0 0V10H6','M':'M0 10V0L3 5L6 0V10',
 'N':'M0 10V0L6 10V0','O':'M3 0C-1 0-1 10 3 10C7 10 7 0 3 0Z','P':'M0 10V0H3C7 0 7 6 3 6H0',
 'Q':'M3 0C-1 0-1 10 3 10C7 10 7 0 3 0ZM4 7L7 10','R':'M0 10V0H3C7 0 7 6 3 6H0M3 6L6 10',
 'S':'M6 1C1-3-2 4 3 5C9 6 5 13 0 9','T':'M0 0H6M3 0V10','U':'M0 0V7A3 3 0 0 0 6 7V0',
 'V':'M0 0L3 10L6 0','W':'M0 0L1 10L3 5L5 10L6 0','X':'M0 0L6 10M0 10L6 0','Y':'M0 0L3 5L6 0M3 5V10',
 'Z':'M0 0H6L0 10H6','3':'M0 0H6L2 4C9 4 6 13 0 9','1':'M0 2L3 0V10M0 10H6'
}


def monogram(text):
    if len(text)==1:
        return layer(line(ABC[text], WHITE,2.2),'translate(6.6 3) scale(1.8)')
    return layer(line(ABC[text[0]],WHITE,2),'translate(1.5 5) scale(1.4)') + layer(line(ABC[text[1]],PINK,2),'translate(14 5) scale(1.4)')


def glyphs():
    heart = shape('M12 22C9 19 2 15 2 9Q4-2 12 6Q20-2 22 9C22 15 15 19 12 22Z',PINK)
    mail = line('M2 5H22V19H2Z',LILAC) + line('M3 6L12 13L21 6',PINK,2.7)
    check = line('M3 12L9 18L21 5',MINT,3)
    speaker = shape('M2 8H6L13 3V21L6 16H2Z',LILAC) + line('M17 7Q24 12 17 17',CYAN)
    book = line('M3 3H20V21H3ZM7 3V21',LILAC)+line('M12 8H16M12 12H16',CYAN)
    chat = shape('M6 3H18Q22 3 22 7V13Q22 17 18 17H12L5 22V17Q2 17 2 13V7Q2 3 6 3',LILAC)+line('M7 8H17M7 12H13',INK)
    cal = line('M3 5H21V21H3ZM3 10H21',CYAN)+line('M8 2V7M16 2V7',PINK,3)+dot(12,15,2.7)
    music = line('M8 18V6L20 3V15M8 10L20 7',LILAC)+dot(5,18,4)+dot(17,15,4,CYAN)
    dots = ''.join(dot(x,y,1.25,CYAN) for x in (6,12,18) for y in (7,12,17))
    key = ring(8,8,5,LILAC,3)+line('M12 12L21 21M17 17L20 14',PINK,3)
    settings = ''.join(layer(line('M12 2V5',LILAC,3),'rotate(%s 12 12)'%n) for n in range(0,360,45))+ring(12,12,6,LILAC,3)+dot(12,12,2,CYAN)
    browser = ring(12,12,8.5,LILAC,3)+shape('M7 17L10 10L17 7L14 14Z',PINK)
    play = shape('M6 2L22 12L6 22Z',PINK)
    cloud = layer(CLOUD,'translate(0 3)')
    folder = shape('M1 4H9L12 7H23V20H1Z',LILAC)+line('M3 9H21',INK,1.75)
    file = line('M5 2H14L20 8V22H5ZM14 2V8H20',LILAC)
    image = line('M2 4H22V20H2Z',CYAN)+line('M3 18L10 11L15 16L18 13L22 17',LILAC)+dot(16,9,2)
    cubes = line('M12 1L22 6V18L12 23L2 18V6ZM2 6L12 12L22 6M12 12V23',CYAN,2)+line('M7 4L17 9',PINK)
    spark = shape('M12 0Q13 11 24 12Q13 13 12 24Q11 13 0 12Q11 11 12 0',CYAN)
    tasks = line('M2 5L4 7L8 3M2 13L4 15L8 11',MINT)+line('M11 5H22M11 13H22M2 21H22',WHITE)
    code = line('M7 6L1 12L7 18M17 6L23 12L17 18',CYAN) + line('M14 3L10 21',PINK)
    terminal = line('M3 5L10 12L3 19',MINT,3)+line('M12 19H21',LILAC,3)
    stack = shape('M1 6L12 1L23 6L12 11Z',LILAC)+line('M2 12L12 17L22 12',CYAN)+line('M2 17L12 22L22 17',PINK)
    mic = MIC
    lock = LOCK+line('M7 10V7A5 5 0 0 1 17 7V10',PINK)
    trash = line('M3 5H21M9 2H15M5 5L6 21H18L19 5',LILAC)+line('M10 10V16M14 10V16',PINK)
    contact = dot(12,7,5,LILAC)+shape('M2 22Q2 13 12 13Q22 13 22 22Z',CYAN)
    film = box(1,4,22,16,4,PINK)+shape('M9 7L17 12L9 17Z',INK)
    database = line('M3 6V18C3 23 21 23 21 18V6M3 12C3 17 21 17 21 12',CYAN)+line('M3 6C3 1 21 1 21 6C21 11 3 11 3 6',LILAC)
    drive = line('M2 14L5 4H19L22 14V20H2ZM2 14H22',LILAC)+dot(17,17,1.5,MINT)
    disk = ring(12,12,9,LILAC,2.7)+ring(12,12,3,PINK)
    tool = line('M2 8H22V21H2ZM8 8V4H16V8M2 13H22',LILAC)+line('M12 12V15',PINK,3)
    game = line('M6 6H18Q22 6 23 17Q23 23 16 17H8Q1 23 1 17Q2 6 6 6Z',LILAC,1.9)+line('M5 12H9M7 10V14',CYAN)+dot(16,13)+dot(19,10)
    jet = shape('M3 2H21V22H3Z',PINK)+line('M6 7H15V12H9L14 17M6 7V17',INK,2)
    bolt = shape('M13 1H20L13 10H20L6 23L10 14H3Z',YELLOW)
    phone = line('M5 4L9 9L7 11Q9 16 14 17L16 14L21 18C17 27-3 9 5 4Z',MINT)
    pin = shape('M12 23Q3 12 4 8A8 8 0 0 1 20 8Q21 12 12 23',PINK)+dot(12,9,3.5,INK)
    pie = ring(12,12,9,LILAC,3)+line('M12 3V12H21',PINK,2)
    g = {
        'Vampiric':V, 'T3CodeBadge':TECH, 'Blood':shape(DROP,PINK)+line('M8 14Q7 17 11 19',WHITE),
        '1Password':ring(12,12,9,CYAN,2.8)+line('M12 8V16',WHITE,3),
        'AI':AGENT, 'Anthropic':line('M1 19L8 4L15 19M4 14H12',WHITE,3)+line('M15 4L22 19',PINK,3),
        'Antigravity':line('M2 17Q6 3 12 3Q18 3 22 17M2 17Q12 9 22 17',CYAN),
        'Backup':line('M3 10A9 9 0 1 1 5 18M2 5V11H8',LILAC) + line('M12 7V12L16 15',CYAN),
        'Bitcoin':monogram('B')+line('M10 1V3M14 1V3M10 21V23M14 21V23',YELLOW),
        'Blocks':cubes,'Books':book,'BrainFM':HEADSET+dot(12,12,3,CYAN),
        'Broadcast':speaker,'Calculator':box(3,1,18,22,2,LILAC) + box(5,3,14,5,1,INK) + layer(dots.replace(CYAN,INK),'translate(0 5) scale(1 .84)'),
        'Calendar':cal,'Camera':CAM,'Certificate':file+dot(17,17,5,YELLOW),'Chat':chat,
        'ChatGPT':''.join(layer(line('M12 6Q19-1 20 10L12 16',c,2),'rotate(%s 12 12)'%(60*i)) for i,c in enumerate([LILAC,CYAN]*3)),
        'Chrome':ring(12,12,9,LILAC,3)+dot(12,12,4,CYAN)+line('M4 7H19M4 8L10 20M20 9L13 21',PINK,2.1),
        'Chromium':ring(12,12,9,CYAN,3)+dot(12,12,4,LILAC),
        'Clapperboard':film+line('M6 2L8 5M12 2L14 5M18 2L20 5',WHITE),
        'Cloud':cloud,'Codex':line('M13 3Q3 0 2 11Q1 19 9 19L13 22V19Q23 19 22 10Q21 4 13 3',WHITE,2)+layer(terminal,'translate(6 5) scale(.55)'),
        'Compass':browser,'Copilot':AGENT.replace(LILAC,CYAN),'Crunchyroll':ring(12,12,9,PINK,2.7)+dot(15,14,5,YELLOW),
        'Cursor':shape('M3 2L22 13L14 15L10 22Z',WHITE)+shape('M3 2L14 15L10 22Z',LILAC),
        'DeskFolder':folder,'DeskHome':line('M2 11L12 2L22 11M5 9V21H19V9',LILAC)+line('M12 21V14',PINK,4),
        'Desktop':MONITOR,'Developer':code, 'Discord':shape('M5 5L8 4Q12 6 16 4L19 5Q22 11 22 17L17 20Q12 17 7 20L2 17Q2 11 5 5',LILAC)+dot(8,12,2,INK)+dot(16,12,2,INK),
        'Docker':shape('M1 12H18L23 9Q20 21 10 21Q4 21 1 12',CYAN)+''.join(box(3+x*4,8-y*4,3,3,.4,LILAC) for x in range(4) for y in range(3) if y<=x<=4-y),
        'Drive':drive,'Duolingo':AGENT.replace(LILAC,MINT), 'Figma':dot(9,5,3.4,PINK)+dot(16,5,3.4,CORAL)+dot(9,12,3.4,LILAC)+dot(16,12,3.4,CYAN)+dot(9,19,3.4,MINT),
        'FileManager':folder + line('M8 13L10 16L16 12',INK,2), 'Firefox':shape('M20 4Q26 15 18 21Q6 27 2 15Q0 7 8 4L7 9L14 6Q8 13 12 16Q21 16 15 8Q13 5 16 0Z',PINK)+dot(11,14,4,LILAC),
        'FlashDrive':box(6,8,12,15,2,LILAC)+box(8,1,8,7,1,WHITE), 'Floppy':line('M3 3H17L21 7V21H3ZM7 3V9H15V3M7 21V14H17V21',LILAC),
        'Gamepad':game,'Gemini':spark,'GitHub':shape('M4 8L4 2L9 4Q12 3 15 4L20 2V8Q25 17 15 18L16 23H8L9 18Q-1 16 4 8',WHITE)+line('M10 21Q5 23 2 18',LILAC),
        'Gmail':mail.replace(LILAC,CYAN),'Google':line('M18 5A9 9 0 1 0 21 12H13',CYAN,3)+line('M5 7Q11-1 18 5',PINK,3),
        'GoogleCalendar':cal+line('M8 15H16',WHITE),'GoogleContacts':contact,'GoogleDocs':book.replace(LILAC,CYAN),'GoogleDrive':line('M2 17L10 3H15L22 17L19 21H5Z',MINT)+line('M6 16H21',CYAN)+line('M12 4L18 16',YELLOW),
        'GoogleKeep':dot(12,9,8,YELLOW)+line('M9 18H15M10 22H14',WHITE),
        'GoogleMaps':pin,'GoogleMeet':box(1,5,15,14,3,MINT)+shape('M16 12L23 6V18Z',CYAN),
        'GoogleMessages':chat.replace(LILAC,CYAN),
        'GooglePhotos':''.join(layer(shape('M12 12H2Q2 2 12 2Z',c),'rotate(%s 12 12)'%(90*i)) for i,c in enumerate((CYAN,PINK,YELLOW,MINT))),
        'GooglePlay':play+shape('M6 2L16 13L6 22Z',CYAN),'GoogleSheets':line('M3 3H21V21H3ZM3 9H21M3 15H21M10 3V21',MINT),
        'GoogleSlides':MONITOR.replace(LILAC,YELLOW),'GoogleTasks':check,'Graph':pie,'Grok':ring(12,12,8,WHITE)+line('M2 22L22 2',PINK,3),
        'GrokBuild':cubes.replace(CYAN,WHITE),'Headphones':HEADSET,'Heart':heart,
        'Hex':line('M12 2L21 7V17L12 22L3 17V7ZM12 7L16 9V15L12 17L8 15V9Z',WHITE,2.2),
        'Idea':dot(12,9,7,LILAC)+line('M8 18H16M10 22H14',PINK),'JetBrainsToolbox':tool+dot(18,7,3,CYAN),
        'Kanban':line('M5 5V18M12 5V12M19 5V16',CYAN,4),'Keyboard':KEYS,'Keys':key,'Laptop':MONITOR+line('M1 20H23',WHITE,2),
        'Ledger':book.replace(CYAN,MINT),'LocalSend':shape('M1 9L23 1L15 23L11 13Z',CYAN)+line('M11 13L19 5',INK),'Lock':lock,
        'Mail':mail,'Microphone':mic,'Mixer':line('M4 3V21M12 3V21M20 3V21',LILAC)+dot(4,7,3)+dot(12,16,3,CYAN)+dot(20,10,3),
        'Monitoring':line('M1 12H6L10 3L14 21L18 12H23',MINT),'Mouse':box(5,1,14,22,7,LILAC)+line('M12 5V9',INK,3),
        'Neovim':line('M4 20V4L20 20V4',MINT,4)+line('M4 4L20 20',CYAN,4),'NetworkPlaces':GLOBE,'Notebook':book+line('M11 17H17',PINK),
        'Notes':shape('M3 3H21V15L15 21H3Z',YELLOW)+line('M7 8H17M7 12H13',INK),
        'OBSStudio':ring(12,12,10,WHITE)+''.join(layer(dot(12,7.5,4,LILAC),'rotate(%s 12 12)'%(120*i)) for i in range(3)),
        'Omarchy':line('M1 18L8 5L15 18M10 10L15 5L23 18',LILAC,3),
        'OpenCode':box(3,2,18,20,1,WHITE)+box(7,6,10,12,0,INK)+box(7,11,10,7,0,PANEL),
        'Palette':dot(12,12,10,LILAC)+dot(18,18,5,INK)+dot(7,9,2,CYAN)+dot(13,6,2,YELLOW)+dot(8,15,2,PINK),
        "Printer":line("M7 8V2H17V8M7 17H2V8H22V17H17M7 14H17V22H7Z",LILAC)+dot(18,11,1.2,CYAN),
        'Play':play,'Poker':heart+dot(19,18,4,CYAN),'Project':stack,'Quill':shape('M3 21L8 8Q13 0 23 2L19 10L14 12L18 13L10 18H6Z',LILAC)+line('M1 23L16 7',PINK),
        'Radio':speaker.replace(LILAC,PINK),'Router':box(2,12,20,9,2,LILAC)+line('M5 12V2M19 12V2',CYAN)+dot(7,16,2,INK),
        'RubyMine':jet,'Screenshot':CAM.replace(LILAC,CYAN),'Server':stack.replace(CYAN,MINT),'Settings':settings,
        'Signal':chat.replace(LILAC,WHITE),'Slack':''.join(layer(line('M9 3V9M3 9H4',c,4),'rotate(%s 12 12)'%(90*i)) for i,c in enumerate((CYAN,MINT,YELLOW,PINK))),
        'Spotify':dot(12,12,11,MINT)+line('M5 8Q12 5 19 9M6 12Q12 10 18 13M8 16Q12 15 16 17',INK,2),
        'Steam':line('M1 13L8 17L16 8',WHITE,3)+ring(16,8,5,CYAN,3)+dot(8,17,4,LILAC),
        'Superwhisper':line('M2 19L12 3L22 19Z',WHITE,2.6)+line('M8 19L15 8',LILAC,2.6),
        'TaskList':tasks,'Television':MONITOR+line('M9 1L12 4L15 1',PINK),'Terminal':terminal,
        'Thunderbird':mail.replace(PINK,CYAN)+dot(19,6,3.5,LILAC),'Todoist':line('M2 4L8 8L22 2M2 11L8 15L22 9M2 18L8 22L22 16',PINK,2.5),
        'Toolbox':tool,'Trash':trash,'TrashFull':trash+dot(18,6,4,CORAL),'Twitch':line('M3 2H22V15L17 19H12L8 23V19H3ZM11 7V13M16 7V13',LILAC,2.6),
        'Typewriter':KEYS+box(6,1,12,4,1,WHITE),'VSCode':line('M3 7L17 19L21 17V5L17 3L3 17M17 3V19',CYAN,3.2),'Vinyl':disk,
        'WebBrowser':browser.replace(PINK,CYAN),'WhatsApp':phone+line('M4 15L2 22L9 20',MINT),
        'Windscribe':line('M2 7L7 18L12 9L17 18L22 7',CYAN,3),'X':line('M2 3H7L22 21H17ZM3 21L21 3',WHITE,2.2),
        'Xbox':ring(12,12,10,MINT)+line('M6 5Q17 12 19 19M18 5Q7 12 5 19',WHITE,2.7),'YouTube':film,'YouTubeMusic':ring(12,12,10,PINK)+layer(play,'translate(5 5) scale(.58)'),
        'Zoom':box(1,5,15,14,3,CYAN)+shape('M16 12L23 6V18Z',WHITE)
    }
    for n,source in {'Archive':tool,'Blank':'','Code':code,'Database':database,'Draw':g['Quill'],'Font':monogram('T'),'Image':image,'Math':monogram('X'),'Music':music,'PDF':monogram('P'),'Settings':settings,'Sheet':g['GoogleSheets'],'Signed':check,'Slides':box(1,4,22,16,2,PINK),'Text':line('M1 6H23M1 12H23M1 18H15',WHITE,3),'Video':film}.items():
        g['File'+n] = file + layer(source,'translate(6.8 9) scale(.46)')
    for n,source in {'Code':code,'Documents':book,'Downloads':line('M12 2V21M3 12L12 21L21 12',WHITE,4),'Music':music,'Open':line('M2 21L6 4H23L19 21Z',INK,3),'Pictures':image,'Public':contact,'Remote':GLOBE,'Videos':film}.items():
        g['Folder'+n]=folder+layer(source.replace(WHITE,INK).replace(LILAC,INK).replace(CYAN,INK).replace(PINK,INK),'translate(7.2 10) scale(.40)')
    for word in 'BattleNet:BN Brain:BR Bug:BG Canva:C ChessCom:CH ChessKnight:KN DJI:DJ Dota:DT GoogleForms:GF GoogleTranslate:GT Herdr:HR IntelliJ:IJ JetBrains:JB JetBrainsAir:JA Kimi:K LinkedIn:IN MTG:MT MuseCode:MC Notion:N PiCode:PI PostgreSQL:PG Qwen:Q SublimeText:S Sushi:SU Telescope:TE Underlords:UL WPT:WP Webflow:W Worker:WK Zed:Z'.split():
        app, mark=word.split(':')
        g[app]=monogram(mark)
    return g


def seal(glyph):
    # Arched frame, cut inwards like the shoulders of the V. A single inset drop.
    contour = 'M2 2Q7 0 12 2Q17 0 22 2L23 15Q22 19 18 20L12 23L6 20Q2 19 1 15Z'
    return shape(contour,INK)+line(contour,LILAC,1.1)+layer(glyph,'translate(4.2 3.4) scale(.65)')+dot(12,20.5,1.25,PINK)


def drawings():
    applications = glyphs()
    missing = set(json.loads((HERE/'aliases.json').read_text())['desktop']) - set(applications)
    if missing:
        raise RuntimeError(f'Missing glyphs {missing}')
    # Small tray marks shed their device frame so the badge stays legible at 16 px.
    symbols=statuses()
    symbols.update({'app-'+name:g for name,g in applications.items()})
    apps = {name:svg(seal(g)) for name,g in applications.items()}
    bar = {name:svg(g) for name,g in symbols.items()}
    apps['T3CodeBadge'] = TECH_MARK
    return apps, bar


def preview():
    icons = glyphs()
    pieces=[]
    for i,name in enumerate('Vampiric Blood T3CodeBadge Terminal FileManager RubyMine ChatGPT Chrome GitHub Docker WhatsApp OpenCode Hex Spotify Discord Slack Gmail Kimi GoogleDrive FolderCode TaskList Keyboard X YouTube'.split()):
        pieces.append(layer(TECH if name == 'T3CodeBadge' else seal(icons[name]),'translate(%s %s) scale(2)'%(24+(i%12)*62,22+(i//12)*65)))
    for i,(name,path) in enumerate(statuses().items()):
        pieces.append(layer(path,'translate(%s %s)'%(29+(i%18)*41,166+(i//18)*34)))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 390" width="1560" height="780">' + box(0,0,780,390,14,NIGHT)+''.join(pieces)+'</svg>'


if __name__=='__main__':
    print(preview())
