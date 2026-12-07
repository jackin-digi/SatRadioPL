#!/usr/bin/python3
# SatRadioPL
# Version: 1.2.0
# Author: jackin
# Copyright (c) 2026 jackin
# Developed with assistance from ChatGPT (OpenAI)

import sys, os, time
r=sys.stdin.buffer; w=sys.stdout.buffer
buf=bytearray(); last_rt=""; t0=time.time(); nbytes=0

def save(path, text):
    try:
        with open(path,"w") as f: f.write(text)
    except: pass

def metadata(ext):
    global buf,last_rt
    if len(ext)<29: return
    ln=ext[22]
    plen=(ext[24]<<8)|ext[25]
    frag=bytes(ext[28:28+plen])
    if not frag: return
    buf.extend(frag)
    while True:
        try: a=buf.index(0xfe)
        except ValueError:
            if len(buf)>4096: buf.clear()
            return
        if a: del buf[:a]
        try: z=buf.index(0xff,1)
        except ValueError: return
        frame=bytes(buf[:z+1]); del buf[:z+1]
        if len(frame)<9: continue
        typ=frame[5]
        if typ==0x02 and len(frame)>=12:
            if frame[4] != 11 or len(frame) < 19:
                continue
            raw=frame[8:16]
            marker=bytes.fromhex("9e 9f 3a a0 a1")
            if marker in raw:
                raw=raw.replace(marker,time.strftime("%H:%M").encode("ascii"))
            elif raw == bytes(range(0x80,0x88)):
                continue
            text=raw.decode("latin-1","ignore").strip(" \x00")
            if text: save("/tmp/satradiopl-ps",text)
        elif typ==0x0a and len(frame)>=12:
            raw=frame[10:-3]
            while raw and (raw[0]==0 or raw[0]<0x20): raw=raw[1:]
            text=raw.decode("latin-1","ignore").rstrip(" \x00")
            if text and any(c.isalnum() for c in text):
                last_rt=text; save("/tmp/satradiopl-rds",text)

while True:
    h=r.read(3)
    if len(h)<3: break
    total=3+(((h[1]&0x0f)<<8)|h[2])
    rest=r.read(total-3)
    if len(rest)!=total-3: break
    s=h+rest
    # RTP extension: section payload begins at offset 40 in this contribution.
    if len(s)>56 and (s[40] & 0xf0)==0x90:
        words=(s[54]<<8)|s[55]
        elen=words*4
        if 56+elen<=len(s): metadata(s[56:56+elen])
    x=s.find(b"\xff\xf1")
    if x<0 or x+7>len(s): continue
    fl=((s[x+3]&3)<<11)|(s[x+4]<<3)|((s[x+5]&0xe0)>>5)
    if fl>7 and x+fl<=len(s)-4:
        frame=s[x:x+fl]; w.write(frame); w.flush(); nbytes += fl
        now=time.time()
        if now-t0>=2.0:
            save("/tmp/satradiopl-bitrate", str(int(round((nbytes*8.0/(now-t0))/1000.0))))
            nbytes=0; t0=now
