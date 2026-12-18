# robot.py "N N N" "N N" … — каждую группу собирает отдельная машина GitHub
import sys,base64,subprocess
t=open('/home/claude/w/robot_sborka.sh').read()
for g in sys.argv[1:]:
    c=base64.b64encode(t.replace('__N__',g).encode()).decode()
    print(g,subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+c],capture_output=True,text=True).stderr or 'ушло')
