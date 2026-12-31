import xml.etree.ElementTree as ET
import sys, collections, re
doc = ET.parse(sys.argv[1])
def short(s):
    return s.split('}')[-1]
def walk(node, depth=0):
    tag=short(node.tag)
    if tag=='servicing':
        print('Servicing:',collections.Counter(short(c.tag) for c in node))
        for c in list(node)[:2]+list(node)[-1:]:
            walk(c,depth+1)
        return
    if tag=='package' and len(node)>6: return
    print(' '*depth, tag, str({short(k):v for k,v in node.attrib.items() if short(k) not in ['language','publicKeyToken','versionScope']})[:170], (node.text or '').strip()[:140])
    for child in list(node)[:20]:
        walk(child,depth+1)
walk(doc.getroot())
