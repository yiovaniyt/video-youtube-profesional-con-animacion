from timing import _ALIGN, START, LEAD, N
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s-int(s))*1000):03d}"
out=[]; k=1
for i in range(N):
    off=START[i]+LEAD[i]; cur=[]; 
    for j,(w,(s,e)) in enumerate(_ALIGN[i]):
        cur.append((w,s,e))
        txt=' '.join(x[0] for x in cur)
        if len(txt)>38 and w[-1] in ',.:?!' or len(txt)>48 or j==len(_ALIGN[i])-1:
            out.append(f"{k}\n{ts(off+cur[0][1])} --> {ts(off+cur[-1][2]+0.15)}\n{txt}\n"); k+=1; cur=[]
open('agujero_negro.srt','w').write('\n'.join(out))
print(k-1,'captions')
