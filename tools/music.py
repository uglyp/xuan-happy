"""合成一首三拍子的生日八音盒曲，含生日快乐旋律和两段变奏。"""
from pathlib import Path
import random
import subprocess

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import soundfile as sf

rate = 44100
beat = .75
bars = 32
period = int(beat*3*bars*rate)
noise = np.random.default_rng(118)
rng = random.Random(108)
mix = np.zeros((period,2),dtype='f')

def voice(pitch,duration,level,kind):
    # 在中低音区用轻微失谐的弦组，上方配击打的金属音片。
    frequency = 440 * 2**((pitch+2-69)/12)
    sustain = duration*beat
    release = {'keys': .29,'bell': .48,'air': .54}[kind]
    t = np.arange(int(rate*(sustain+release*6)),dtype=np.float64)/rate
    phase = 2*np.pi*frequency*t
    if kind=='keys':
        s = np.zeros_like(t)
        harmonics = [1,.53,.23,.105,.076,.032,.011,.008]
        pedal = np.exp(-np.maximum(0,t-sustain)/release)
        for i,a in enumerate(harmonics,1):
            bent = i*np.sqrt(1+(i*i-1)*.00023)
            decay = (1.67+.46*i**1.11)*(frequency/480)**.43
            theta = phase*bent+rng.uniform(-.14,.14)
            wave = .54*np.sin(theta)+.28*np.sin(theta*1.0018+.35)+.18*np.sin(theta*.998)
            s += a*wave*np.exp(-t*decay)
        s *= pedal*(1-np.exp(-t*255))
        s += noise.normal(0,.065,len(t))*np.exp(-t*81)*(1-np.exp(-t*285))
    elif kind=='bell':
        s = (np.sin(phase)*.84+.16*np.sin(phase*1.0019+.17))*np.exp(-t*1.46)
        s += (.178*np.sin(phase*2.004)*np.exp(-t*2.27)+.089*np.sin(phase*3.958)*np.exp(-t*4.4)+
              .068*np.sin(phase*5.255)*np.exp(-t*6.9)+.047*np.sin(phase*6.28)*np.exp(-t*17))
        s *= (1-np.exp(-t*445))*np.exp(-np.maximum(0,t-sustain)/release)
    else:
        vibrato=.044*np.sin(2*np.pi*t*4.2)
        s= (.46*np.sin(phase*.997+vibrato)+.54*np.sin(phase*1.003-vibrato)+
            .22*np.sin(phase*2+.1)+.071*np.sin(phase*3.01-.17))
        s *= np.exp(-np.maximum(0,t-sustain)/release)*(1-np.exp(-t*3.07))**1.64*np.exp(-t*.25)
    return s*level

def play(start,pitch,length,level,kind='keys',pan=None):
    n = voice(pitch,length,level,kind)
    pan = rng.uniform(-.19,.19) if pan is None else pan
    stereo = n[:,None]*np.sqrt(np.array([1-pan,1+pan])[None,:]*.5)
    idx = int(start*beat*rate)%period
    k = min(period-idx,len(n))
    mix[idx:idx+k] += stereo[:k]
    if k<len(n):
        mix[:len(n)-k] += stereo[k:]

chords = {
    'C':(36,48,55,60,64,67), 'C/E':(40,48,55,60,64,67),
    'G':(43,50,55,59,62,67), 'G7':(43,50,53,59,62,65),
    'F':(41,48,53,57,60,65), 'Am':(45,52,57,60,64,69),
    'Em':(40,47,55,59,64,67), 'Dm':(38,45,53,57,62,65),
    'F6':(41,48,57,60,62,65), 'G/B':(35,47,55,59,62,67),
    'Cs':(43,48,55,60,64,67), 'E7':(40,47,56,59,62,64)
}
harmony = ('C G G7 C C/E F Cs C '
           'F G Em Am Dm G C C '
           'F6 G Em Am Dm G7 C G '
           'C G G7 C Am F Cs C').split()
theme = [
    (-1,67,.67),(-.33,67,.33),(0,69,1),(1,67,1),(2,72,1),(3,71,1.88),
    (5,67,.67),(5.67,67,.33),(6,69,1),(7,67,1),(8,74,1),(9,72,1.87),
    (11,67,.67),(11.67,67,.33),(12,79,1),(13,76,1),(14,72,1),(15,71,1),(16,69,1),
    (17,77,.67),(17.67,77,.33),(18,76,1),(19,72,1),(20,74,1),(21,72,2.75)
]
answer = [
    (0,69,1.5),(1.5,72,.5),(2,76,1),(3,74,1.5),(4.5,71,.52),(5,67,.5),(5.5,71,.5),
    (6,74,1),(7,71,1),(8,67,1),(9,72,2),(11,69,1),
    (12,65,.5),(12.5,69,.5),(13,72,1),(14,77,1),(15,76,1),(16,74,.75),(17,71,1),
    (18,72,1.7),(20,67,1),(21,64,1.45),(22.5,62,.5),(23,64,.59),(23.5,67,.55),
    (24,69,1.5),(25.5,72,.5),(26,76,.96),(27,79,1.52),(28.5,77,.52),(29,74,1),
    (30,76,.55),(30.5,74,.5),(31,71,1),(32,67,1),(33,69,2.35),(35.5,69,.5),
    (36,72,1),(37,74,.95),(38,77,1),(39,76,1.48),(40.5,74,.5),(41,71,1),
    (42,72,2.65),(45,67,1),(46,62,1)
]
for j,key in enumerate(harmony):
    t = 3*j+1.2
    bass,root,fifth,mid,high,top = chords[key]
    weight = .74 if j<3 or j>30 else 1
    if j==31:
        weight=.68
    play(t,bass,2.95,.174*weight,pan=-.17)
    play(t+.026,root,2.84,.108*weight,pan=-.21)
    if j in (6,30):
        play(t+1.91,43,1.35,.136,pan=-.18)
    if (j%2==0 or j>7) and j<31:
        for i,m in enumerate((fifth,mid,high)):
            play(t+.02*i,m,2.9,.047*weight,'air',[-.46,.45,.21][i])
    for k,p in enumerate([fifth,mid,high,mid,top]):
        if (k==4 and j%2==1) or (k==3 and j%4==0) or (j==31 and k>=2):
            continue
        if j in (6,30) and k>=3:
            p = (59,62)[k-3]
        tick = t + (k+1)*.5 + rng.uniform(-.012,.016)
        play(tick,p,1.71,weight*[.095,.102,.068,.072,.047][k],pan=-.29+.076*k)
    if j in [1,3,7,11,14,19,22,25,27,31]:
        for k,p in enumerate([mid,high,top]):
            play(t+1+.29*k,p+12,1.51,.048-.006*k,'bell',.49)
for turn,melody in [(1.2,theme),(25.2,answer),(73.2,theme)]:
    for delay,p,n in melody:
        t = turn+delay+rng.uniform(-.019,.012)
        level = min(1,.57+n*.43)*rng.uniform(.91,1.02)
        play(t,p,n+.8,.218*level,'keys',.071)
        play(t+.012,p,n+1.38,(.135 if turn<10 else .096)*level,'bell',.128)
        if turn>70 or (turn>10 and n>1.1):
            play(t+.018,p+12,n+.82,level*.043,'bell',-.41)
        if turn>70 and n>.6:
            play(t-.021,p-12,n+.15,.09,'keys',.32)
# 用短的早期反射和柔和的长尾混响表现小空间中的八音盒。
mix=sosfilt(butter(2,57,fs=rate,btype='highpass',output='sos'),mix,axis=0)
mix=sosfilt(butter(2,7510,fs=rate,btype='lowpass',output='sos'),mix,axis=0)
wet=np.zeros_like(mix)
for ch in range(2):
    t=np.arange(int(rate*3.4))/rate
    ir=noise.normal(size=len(t))*np.exp(-2.07*t)*(1-np.exp(-27*t))
    ir=sosfilt(butter(1,4200,fs=rate,btype='lowpass',output='sos'),ir)
    ir/=np.sqrt(np.sum(ir*ir))
    for tm,a in [(.023,.26),(.046,.23),(.081,.17),(.135,.099)]:
        ir[int(rate*tm*(1+.13*ch))]+=a
    v=fftconvolve(mix[:,ch]*.72+.28*mix[:,1-ch],ir)
    wet[:,ch]=v[:period]
    wet[:len(v)-period,ch] += v[period:]
song=mix+.329*wet
song=np.tanh(song*1.46)
song*=.79/np.max(np.abs(song))
out=Path('.work/serenade.wav')
sf.write(out,song,rate,subtype='PCM_24')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(out),'-codec:a','libmp3lame','-b:a','112k',
                '-metadata','title=给十八岁的你','-metadata','album=云朵生日会','assets/serenade.mp3'],check=True)
