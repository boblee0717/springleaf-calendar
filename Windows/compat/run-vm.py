"""Launch an isolated disposable WES7 evaluation VM. Never upload its disk."""
from pathlib import Path
import os, sys, time, subprocess, socket, json, hashlib
from PIL import Image
bits = os.environ['bits']
out = Path(os.environ['GITHUB_WORKSPACE'])/'evidence'
out.mkdir(exist_ok=True)
monitor = Path('guest.qmp')
serial = Path('com1.txt')
started = time.monotonic()
kvm = os.access('/dev/kvm', os.R_OK|os.W_OK)
args = ['qemu-system-x86_64','-machine','pc','-accel','kvm' if kvm else 'tcg,thread=multi',
        '-cpu','host' if kvm else 'qemu64','-m','2600','-smp','2',
        '-vga','std','-display','none','-nic','none','-no-shutdown',
        '-rtc','base=utc','-boot','order=c,once=d,menu=off',
        '-drive','file=guest.img,format=raw,if=ide,index=0,cache=writeback',
        '-drive','file=setup.iso,media=cdrom,readonly=on,format=raw,if=ide,index=2',
        '-drive','file=payload.iso,media=cdrom,readonly=on,format=raw,if=ide,index=3',
        '-drive','file=answer.img,format=raw,if=floppy,index=0',
        '-serial','file:com1.txt','-qmp','unix:guest.qmp,server=on,wait=off']
print('Booting WES7 SP1 evaluation kit',bits,'KVM',kvm,flush=True)
proc = subprocess.Popen(args)
def elapsed(): return int(time.monotonic()-started)
def request(op, **kwargs):
    conn.sendall(json.dumps(dict(execute=op,arguments=kwargs)).encode()+b'\r\n')
    while True:
        line = reader.readline()
        if not line: raise RuntimeError('QEMU monitor closed')
        result = json.loads(line)
        if 'return' in result: return result['return']
        if 'error' in result: raise RuntimeError(result['error'])
        if result.get('event') in ('RESET','SHUTDOWN','STOP'):
            print(elapsed(),result['event'],flush=True)
def capture(name):
    path = Path('frame.ppm').absolute()
    request('screendump', filename=str(path))
    with Image.open(path) as img:
        img.save(out/(name+'.png'))
    return hashlib.sha256(path.read_bytes()).digest()
def key(q):
    request('human-monitor-command', **{'command-line': 'sendkey '+q+' 45'})
    time.sleep(0.095)
def enter(line):
    special={' ':'spc',':':'shift-semicolon','\\':'backslash','.':'dot','/':'slash'}
    for c in line: key(special.get(c,c))
    key('ret')
def setup_diagnostics():
    # Windows Setup provides Shift+F10 for deployment diagnostics.
    key('shift-f10')
    time.sleep(2)
    for src,dst in [('setuperr','err'),('setupact','act')]:
        enter('copy x:\\windows\\panther\\'+src+'.log a:\\'+dst+'.log')
        time.sleep(1)
    capture('diagnostics')
def end():
    try: request('quit')
    except Exception: proc.terminate()
    try: proc.wait(timeout=12)
    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
shots=set()
try:
    while not monitor.exists() and elapsed()<15:
        if proc.poll() is not None: raise SystemExit('VM failed to start')
        time.sleep(0.2)
    conn=socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    conn.settimeout(20)
    conn.connect(str(monitor))
    reader=conn.makefile('rb')
    reader.readline()
    request('qmp_capabilities')
    if os.getenv('DEPLOY_WIM'):
        time.sleep(2)
        key('spc')
        time.sleep(47 if kvm else 120)
        capture("deployment-start")
        key('shift-f10')
        time.sleep(3)
        enter('e:\\deploy.cmd')
        time.sleep(6)
        capture('deployment-command')
    nextsnap=9
    offset=0
    content=''
    last=None
    if os.getenv('DEPLOY_WIM'): print('Direct image deployment',flush=True)
    changed=0
    count=0
    finished=False
    while elapsed() < (1050 if kvm else 1700):
        if proc.poll() is not None: break
        if serial.exists():
            content=serial.read_bytes().decode('utf-8','replace').replace('\x00','')
            if len(content)>offset:
                print(elapsed(),content[offset:].strip(),flush=True)
                offset=len(content)
                (out/'result.txt').write_text(content)
            for name in ['first','theme','saver']:
                if 'SHOT '+name in content and name not in shots:
                    time.sleep(0.45)
                    capture(name)
                    shots.add(name)
            if 'RESULT FAIL' in content: break
            if 'RESULT PASS' in content:
                finished=True
                break
        if elapsed()>=nextsnap:
            d=capture('current')
            d=(d,Path('guest.img').stat().st_blocks//2048)
            if d!=last:
                last=d
                changed=elapsed()
                count+=1
                if count<=3 or count%4==0:
                    (out/('stage-%03d.png'%count)).write_bytes((out/'current.png').read_bytes())
            print('time', elapsed(),'s, screen last changed at',changed,'s; disk MiB',Path('guest.img').stat().st_blocks//2048,flush=True)
            nextsnap=elapsed()+15
            if elapsed()>53 and Path('guest.img').stat().st_blocks==0 and elapsed()-changed>=27:
                capture('installer')
                setup_diagnostics()
                break
            if elapsed()-changed > (185 if content else (125 if kvm else 255)): break
        time.sleep(0.35)
    if not finished:
        capture('last')
        raise SystemExit('No successful in-guest test yet')
    if len(shots)!=3: raise SystemExit('Incomplete screen captures')
    print('PASS Windows Embedded Standard 7 SP1,',bits,'bit, captured',sorted(shots))
finally:
    end()
