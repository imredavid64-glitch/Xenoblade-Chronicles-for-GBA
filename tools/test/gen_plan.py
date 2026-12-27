import sys
# usage: gen_plan.py total_frames shot_every a_every [start_frame]
total=int(sys.argv[1]); shot=int(sys.argv[2]); ae=int(sys.argv[3]); st=int(sys.argv[4]) if len(sys.argv)>4 else 150
ev=[f"{st-30}:KEY:START:4", f"{st}:KEY:START:4"]
f=st+60
while f<total:
    ev.append(f"{f}:KEY:A:3"); f+=ae
f=st
while f<total:
    ev.append(f"{f}:SHOT:s{f:05d}"); f+=shot
ev.sort(key=lambda e:int(e.split(':')[0]))
print(";".join(ev))
