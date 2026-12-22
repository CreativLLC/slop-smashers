"""Run on the RetroPie, with its menu stopped: sudo python3 -I menu-retropie.py   Adds Ports to the menu (if it is not there) and the game in it."""
import os, pwd, shutil, re
H = '/home/pi/'; U = pwd.getpwnam('pi'); CFG = '/etc/emulationstation/es_systems.cfg'; R = H + 'RetroPie/roms/ports/'; L = '/opt/retropie/configs/all/emulationstation/gamelists/ports/'; I = '/opt/retropie/configs/all/emulationstation/downloaded_images/ports/'
def own(p): os.chown(p, U.pw_uid, U.pw_gid)
for d in (R, L, I): os.makedirs(d, exist_ok=True); own(d)
s = open(CFG).read()
if '<name>ports</name>' not in s:
    if not os.path.exists(CFG + '.before-slop-smashers'): shutil.copy2(CFG, CFG + '.before-slop-smashers')
    s = s.replace('</systemList>', '  <system>\n    <name>ports</name>\n    <fullname>Ports</fullname>\n    <path>' + R[:-1] + '</path>\n    <extension>.sh .SH</extension>\n    <command>bash %ROM%</command>\n    <platform>pc</platform>\n    <theme>ports</theme>\n  </system>\n</systemList>'); open(CFG, 'w').write(s); print('Ports added to the menu')
p = R + 'Slop Smashers.sh'; open(p, 'w').write('#!/bin/bash\nexec ' + H + 'slop-smashers/start.sh\n'); os.chmod(p, 0o755); own(p)
shutil.copy(H + 'slop-smashers/picture.png', I + 'Slop Smashers.png'); own(I + 'Slop Smashers.png')
g = L + 'gamelist.xml'; old = open(g).read() if os.path.exists(g) else '<?xml version="1.0"?>\n<gameList>\n</gameList>\n'
if 'Slop Smashers.sh' not in old:
    old = old.replace('</gameList>', '\t<game>\n\t\t<path>./Slop Smashers.sh</path>\n\t\t<name>Slop Smashers</name>\n\t\t<desc>Slop is all over the castle. Smash it with your hammer, wear the parts, and go to the anvil. Hire the blacksmith. Keep the sword. A = bounce, B = giant hammer.</desc>\n\t\t<image>~/.emulationstation/downloaded_images/ports/Slop Smashers.png</image>\n\t\t<releasedate>20261221T000000</releasedate>\n\t\t<developer>Keep the Sword</developer>\n\t\t<genre>Action</genre>\n\t\t<players>1-2</players>\n\t</game>\n</gameList>'); open(g, 'w').write(old); own(g)
print('game added')
