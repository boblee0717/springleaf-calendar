"""Prepare a fresh, offline Microsoft evaluation installation for one CI run."""
from pathlib import Path
import os, sys, subprocess, re
import xml.etree.ElementTree as ET

arch = {'32':'x86','64':'amd64'}[os.environ['bits']]
media = Path('images')
template = media/'DS/Templates/IBW/Application Compatibility.xml'
files = [p for p in (media/'DS/Packages').rglob('*') if p.suffix.lower()=='.cab']
manifest = {str(p.relative_to(media)).replace('/','\\').lower():p for p in files}
print('Distribution share:',len(files),'CABs')
print('Additional languages:', [str(p) for p in files if p.name.lower()=='lp.cab'])
print('Language and driver options:',[p.name for p in files if re.search('ports|serial|keyboard|msmouse|display-basic|videoprt|vga|pnpisa|machine|cpu|chinese|font-zh|lp.cab',p.name,re.I)][:55])
ns='urn:schemas-microsoft-com:unattend'
import copy
wcm='http://schemas.microsoft.com/WMIConfig/2002/State'
ET.register_namespace('',ns)
ET.register_namespace('wcm',wcm)
def tag(name): return '{'+ns+'}'+name
doc=ET.parse(template)
root=doc.getroot()
serv=root.find(tag('servicing'))
assert len(serv)>100
extra=serv[0].find('{*}packageInfo')
assert extra is not None
ew=extra.tag[1:].split('}')[0]
ET.register_namespace('ew',ew)
print('Microsoft embedded namespace',ew)
dest=ET.Element(tag('unattend'))
out=ET.SubElement(dest,tag('servicing'))
names=set()
def include(identity, loc):
    name=identity.get('name')
    if name in names: return
    assert identity.get('processorArchitecture') in [arch,'neutral'],identity.attrib
    pkg=ET.SubElement(out,tag('package'),{'action':'install'})
    identity.attrib.setdefault('versionScope','nonSxS')
    ET.SubElement(pkg,tag('assemblyIdentity'),{k:identity.attrib[k] for k in ('name','version','processorArchitecture','publicKeyToken','language','versionScope') if k in identity.attrib})
    location='D:\\'+str(loc.relative_to(media)).replace('/','\\')
    ET.SubElement(pkg,tag('source'),{'location':location})
    info=copy.deepcopy(extra)
    if 'LanguagePack' in name:
        info.set('releaseType','Language Pack')
    if 'WinEmb-INF' in name:
        info.set('releaseType','Driver')
    pkg.append(info)
    names.add(name)
for pkg in serv:
    identity=pkg.find(tag('assemblyIdentity'))
    src=pkg.find(tag('source'))
    if src is None:
        print('No source:',identity.get('name'),pkg.get('action'))
        continue
    loc=src.get('location').lower().replace('%distributionshareroot%','ds')
    include(identity,manifest[loc])
print('Template:',len(names),'packages',sorted(n for n in names if 'font' in n.lower() or 'language' in n.lower() or 'shell' in n.lower()))
for p in files:
    stem = p.stem.lower()
    path=str(p).lower()
    if not ((stem=='lp' and 'en-us' in path) or re.search(r'font.*(chinese|zh-cn|chs)|(?:^|[-_])(msports|serial|keyboard|msmouse|machine|monitor|basicdisplay|vgapnp|legacyports|cpu|processr|acpi|input|intelppm|pciide)(?:[-_]|$)',stem)):
        continue
    result = subprocess.run(['cabextract','-q','-p','-F','update.mum',str(p)],capture_output=True)
    if not result.stdout: continue
    m=ET.fromstring(result.stdout)
    ident=m.find('{*}assemblyIdentity')
    if ident is None or ident.get('name') in names: continue
    print('Adding',p.name,ident.attrib)
    include(ident,p)
for pkg in serv:
    if pkg.get('action')=='configure':
        out.append(copy.deepcopy(pkg))
assert 'Microsoft-Windows-Embedded-LanguagePack-Package' in names
print('Total',len(names),'packages')
for pkg in out:
    if 'LanguagePack' in pkg[0].get('name'): print(ET.tostring(pkg,encoding='unicode')[:700])
def phase(name):
    return ET.SubElement(dest,tag('settings'),{'pass':name})
def component(phase, name, settings):
    text='<component xmlns="'+ns+'" xmlns:wcm="'+wcm+'" name="Microsoft-Windows-'+name+'" processorArchitecture="'+arch+'" publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">'+settings+'</component>'
    phase.append(ET.fromstring(text))
pe=phase('windowsPE')
locale="""<InputLocale>0409:00000409</InputLocale><SystemLocale>en-US</SystemLocale><UILanguage>en-US</UILanguage><UserLocale>en-US</UserLocale>"""
component(pe,'International-Core-WinPE','<UILanguage>en-US</UILanguage>')
component(pe,'Setup',r"""
 <DiskConfiguration>
  <Disk wcm:action="add">
   <DiskID>0</DiskID><WillWipeDisk>true</WillWipeDisk>
   <CreatePartitions><CreatePartition wcm:action="add"><Order>1</Order><Type>Primary</Type><Extend>true</Extend></CreatePartition></CreatePartitions>
   <ModifyPartitions><ModifyPartition wcm:action="add"><Order>1</Order><PartitionID>1</PartitionID><Active>true</Active><Format>NTFS</Format><Label>LeafTest</Label><Letter>C</Letter></ModifyPartition></ModifyPartitions>
  </Disk><WillShowUI>OnError</WillShowUI>
 </DiskConfiguration>
 <ImageInstall><OSImage>

  <InstallTo><DiskID>0</DiskID><PartitionID>1</PartitionID></InstallTo>
  <WillShowUI>OnError</WillShowUI>
 </OSImage></ImageInstall>
 <UserData><AcceptEula>true</AcceptEula></UserData>
""")
sp=phase('specialize')
component(sp,'International-Core',locale)
component(sp,'Shell-Setup','<ComputerName>LEAF-TEST</ComputerName><TimeZone>China Standard Time</TimeZone>')
component(phase('oobeSystem'),'Deployment','<Reseal><Mode>Audit</Mode></Reseal>')
component(phase('auditUser'),'Deployment',r"""
 <RunAsynchronous>
 <RunAsynchronousCommand wcm:action="add"><Order>1</Order><Description>Calendar release test</Description>
 <Path>cmd.exe /d /c for %L in (D E F G H I) do if exist %L:\Leaf\run.cmd call %L:\Leaf\run.cmd</Path>
 </RunAsynchronousCommand></RunAsynchronous>
""")
dest.append(copy.deepcopy(root.find('{*}answerFileInfo')))
ET.ElementTree(dest).write('Autounattend.xml',encoding='utf-8',xml_declaration=True)

# For a direct Microsoft DISM deployment keep the package list separate.
dest.remove(pe)
dest.remove(out)
dest.remove(dest.find('{*}answerFileInfo'))
packages=ET.Element(tag('unattend'))
for pkg in list(out):
    if pkg.get('action')=='configure':
        out.remove(pkg)
    else:
        pkg.remove(pkg.find('{*}packageInfo'))
packages.append(out)
for command in dest.iter(tag('Path')):
    command.text=r'C:\Leaf\probe.exe'
ET.ElementTree(packages).write('payload/packages.xml',encoding='utf-8',xml_declaration=True)
ET.ElementTree(dest).write('payload/runtime.xml',encoding='utf-8',xml_declaration=True)
