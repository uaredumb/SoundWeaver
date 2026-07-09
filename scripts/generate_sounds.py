#!/usr/bin/env python3
"""
SoundWeaver -- built-in sound generator
Pre-renders clean, click-free UI sound effects to real .wav files.

These are PRE-RENDERED audio assets: once written they are ordinary audio
files played via HTMLAudioElement. There is NO runtime synthesis, no Tone.js,
and no Web Audio oscillators in the app -- fully consistent with SoundWeaver's
runtime rule ("only ever play real audio files"). Swap in recorded CC0 files
anytime by replacing the .wav and updating the manifest labels.

Design notes for QUALITY (why these don't sound buggy):
- Every sound gets a cosine fade-in (>=3ms) and fade-out (>=8ms) so there are
  never start/end clicks -- the #1 cause of "buggy" UI sound.
- Percussive envelopes use smooth exponential decay, not hard cutoffs.
- Tones use a few blended partials (never raw square/saw) to stay smooth.
- Everything is peak-normalized then gain-staged so no sound clips or startles.
"""
import numpy as np, wave, struct, os

SR = 44100

def _t(dur): return np.linspace(0, dur, int(SR*dur), endpoint=False)

def sine(freq, dur, phase=0.0):
    return np.sin(2*np.pi*freq*_t(dur) + phase)

def partials(freqs_amps, dur):
    """Sum of sine partials: [(freq, amp), ...]."""
    out = np.zeros(int(SR*dur))
    for f, a in freqs_amps:
        out += a*sine(f, dur)
    return out

def noise(dur):
    return np.random.uniform(-1, 1, int(SR*dur))

def exp_env(dur, decay=25.0, attack=0.003):
    n = int(SR*dur); t = _t(dur)
    env = np.exp(-decay*t)
    a = int(SR*attack)
    if a > 0:
        env[:a] *= np.linspace(0, 1, a)
    return env

def adsr(dur, a=0.005, d=0.05, s=0.6, r=0.08):
    n = int(SR*dur); env = np.ones(n)
    ai, di, ri = int(SR*a), int(SR*d), int(SR*r)
    ai = max(ai, 1)
    env[:ai] = np.linspace(0, 1, ai)
    if di > 0:
        env[ai:ai+di] = np.linspace(1, s, di)
    env[ai+di:n-ri] = s
    if ri > 0:
        env[n-ri:] = np.linspace(env[n-ri-1] if n-ri-1>=0 else s, 0, ri)
    return env

def onepole_lp(x, cutoff):
    """Simple one-pole low-pass, cutoff in Hz (scalar or array)."""
    y = np.empty_like(x)
    c = np.atleast_1d(cutoff)
    if c.size == 1: c = np.full(x.shape, c[0])
    a = np.clip(1 - np.exp(-2*np.pi*c/SR), 0, 1)
    prev = 0.0
    for i in range(len(x)):
        prev = prev + a[i]*(x[i]-prev)
        y[i] = prev
    return y

def onepole_hp(x, cutoff):
    return x - onepole_lp(x, cutoff)

def antidclick(sig, fin=0.004, fout=0.012):
    """Mandatory cosine fades -> no start/end clicks."""
    n = len(sig); fi = min(int(SR*fin), n//2); fo = min(int(SR*fout), n//2)
    if fi > 0:
        sig[:fi] *= (1-np.cos(np.linspace(0, np.pi, fi)))/2
    if fo > 0:
        sig[-fo:] *= (1+np.cos(np.linspace(0, np.pi, fo)))/2
    return sig

def normalize(sig, peak=0.85):
    m = np.max(np.abs(sig)) or 1.0
    return sig/m*peak

def finalize(sig, gain=1.0, peak=0.85):
    sig = antidclick(sig)
    sig = normalize(sig, peak)*gain
    return np.clip(sig, -1, 1)

def glide(f0, f1, dur, curve=1.0):
    t = _t(dur); k = (t/dur)**curve
    freq = f0 + (f1-f0)*k
    ph = 2*np.pi*np.cumsum(freq)/SR
    return np.sin(ph)

def write_wav(path, sig):
    data = (sig*32767).astype(np.int16)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())

# ---------------------------------------------------------------------------
# Sound recipes. Each returns a mono float array in [-1, 1].
# ---------------------------------------------------------------------------
def click_soft():
    d=0.055; body=partials([(1100,1.0),(2200,0.35)],d)*exp_env(d,42)
    tick=onepole_lp(noise(d),3500)*exp_env(d,120)*0.25
    return finalize(body+tick, 0.9)

def click_crisp():
    d=0.05; body=partials([(1700,1.0),(3400,0.5),(5200,0.2)],d)*exp_env(d,55)
    tick=onepole_hp(onepole_lp(noise(d),8000),1500)*exp_env(d,150)*0.3
    return finalize(body+tick, 1.0)

def click_deep():
    d=0.08; body=partials([(520,1.0),(1040,0.3)],d)*exp_env(d,30)
    return finalize(body, 0.95)

def tap_tick():
    d=0.03; body=partials([(2200,1.0),(4400,0.4)],d)*exp_env(d,90)
    return finalize(body, 0.8)

def tap_light():
    d=0.035; body=sine(1500,d)*exp_env(d,80)
    return finalize(body, 0.7)

def hover_soft():
    d=0.09; body=partials([(1400,1.0),(2100,0.3)],d)*adsr(d,0.02,0.02,0.5,0.05)
    return finalize(body, 0.5)

def hover_bright():
    d=0.1; body=glide(1800,2300,d)*adsr(d,0.02,0.02,0.5,0.06)
    shim=onepole_hp(noise(d),6000)*exp_env(d,20)*0.15
    return finalize(body+shim, 0.5)

def toggle_on():
    d=0.11; a=sine(700,0.05)*exp_env(0.05,40); b=sine(1100,0.06)*exp_env(0.06,35)
    sig=np.concatenate([a, b]); return finalize(sig, 0.9)

def toggle_off():
    d=0.11; a=sine(1000,0.05)*exp_env(0.05,40); b=sine(650,0.06)*exp_env(0.06,35)
    sig=np.concatenate([a, b]); return finalize(sig, 0.85)

def switch_hard_on():
    d=0.07; body=onepole_lp(noise(d),2500)*exp_env(d,80)*0.7
    tone=sine(900,d)*exp_env(d,60)*0.5
    return finalize(body+tone, 0.95)

def switch_hard_off():
    d=0.07; body=onepole_lp(noise(d),1800)*exp_env(d,90)*0.7
    tone=sine(600,d)*exp_env(d,70)*0.5
    return finalize(body+tone, 0.9)

def checkbox_check():
    d=0.09; a=sine(1300,0.04)*exp_env(0.04,60); b=sine(1900,0.05)*exp_env(0.05,45)
    return finalize(np.concatenate([a,b]), 0.8)

def checkbox_uncheck():
    d=0.08; a=sine(1600,0.04)*exp_env(0.04,60); b=sine(1100,0.05)*exp_env(0.05,50)
    return finalize(np.concatenate([a,b]), 0.75)

def select_1():
    d=0.06; body=partials([(1500,1.0),(3000,0.4)],d)*exp_env(d,50)
    return finalize(body, 0.85)

def nav_forward():
    d=0.12; body=glide(900,1500,d,0.8)*adsr(d,0.005,0.04,0.5,0.05)
    return finalize(body, 0.8)

def nav_back():
    d=0.12; body=glide(1500,900,d,0.8)*adsr(d,0.005,0.04,0.5,0.05)
    return finalize(body, 0.8)

def tab_switch():
    d=0.07; body=partials([(1200,1.0),(1800,0.5)],d)*exp_env(d,45)
    return finalize(body, 0.75)

def _arp(notes, note_dur=0.11, decay=14, harm=0.35):
    segs=[]
    for f in notes:
        seg=(sine(f,note_dur)+harm*sine(2*f,note_dur))*exp_env(note_dur,decay)
        segs.append(seg)
    return np.concatenate(segs)

def success_ping():
    d=0.22; body=(sine(1319,d)+0.3*sine(2638,d))*exp_env(d,12)
    return finalize(body, 0.85)

def success_chime():
    return finalize(_arp([1047,1319,1568], 0.12, 12), 0.9)   # C6 E6 G6

def success_celebrate():
    return finalize(_arp([784,1047,1319,1568], 0.11, 10), 0.95) # G5 C6 E6 G6

def complete_chord():
    d=0.5; body=(sine(523,d)+0.7*sine(659,d)+0.5*sine(784,d))*adsr(d,0.01,0.1,0.5,0.25)
    return finalize(body, 0.85)

def error_soft():
    a=sine(400,0.13)*exp_env(0.13,14); b=sine(300,0.14)*exp_env(0.14,12)
    return finalize(np.concatenate([a,b]), 0.85)

def error_sharp():
    d=0.3; base=partials([(220,1.0),(330,0.5),(440,0.3)],d)
    trem=(1+0.5*np.sin(2*np.pi*30*_t(d)))
    body=base*trem*adsr(d,0.005,0.05,0.6,0.15)
    return finalize(body, 0.9)

def warning_buzz():
    d=0.25; base=partials([(320,1.0),(480,0.4)],d)
    trem=(1+0.6*np.sin(2*np.pi*18*_t(d)))
    return finalize(base*trem*adsr(d,0.01,0.05,0.6,0.12), 0.85)

def invalid_thunk():
    d=0.13; body=partials([(180,1.0),(270,0.3)],d)*exp_env(d,22)
    return finalize(body, 0.85)

def notify_bell():
    d=0.55; body=(sine(880,d)+0.6*sine(880*2.76,d)*np.exp(-3*_t(d))
                  +0.35*sine(880*5.4,d)*np.exp(-6*_t(d)))*exp_env(d,7)
    return finalize(body, 0.85)

def notify_ding():
    d=0.35; body=(sine(1568,d)+0.4*sine(3136,d))*exp_env(d,10)
    return finalize(body, 0.85)

def message_in():
    d=0.16; body=glide(700,1050,d,0.7)*exp_env(d,16)
    return finalize(body, 0.8)

def message_sent():
    d=0.18; body=onepole_hp(noise(d),1500)*np.hanning(int(SR*d))*0.6
    body+=glide(1200,1700,d,0.8)*exp_env(d,10)*0.5
    return finalize(body, 0.7)

def mention_pop():
    d=0.12; body=glide(500,900,d,0.6)*exp_env(d,20)
    return finalize(body, 0.8)

def modal_open():
    d=0.26; body=glide(500,760,d,0.7)*adsr(d,0.02,0.06,0.6,0.12)
    return finalize(body, 0.7)

def modal_close():
    d=0.24; body=glide(760,480,d,0.7)*adsr(d,0.02,0.06,0.6,0.12)
    return finalize(body, 0.7)

def drawer_open():
    d=0.3; body=onepole_lp(noise(d),1200)*np.hanning(int(SR*d))*0.6
    body+=glide(300,520,d,0.8)*adsr(d,0.03,0.06,0.6,0.15)*0.5
    return finalize(body, 0.6)

def drawer_close():
    d=0.3; body=onepole_lp(noise(d),900)*np.hanning(int(SR*d))*0.6
    body+=glide(520,300,d,0.8)*adsr(d,0.03,0.06,0.6,0.15)*0.5
    return finalize(body, 0.6)

def popover_pop():
    d=0.08; body=glide(700,1300,d,0.5)*exp_env(d,30)
    return finalize(body, 0.8)

def dropdown_open():
    d=0.1; body=glide(600,1000,d,0.7)*exp_env(d,26)
    return finalize(body, 0.7)

def whoosh_short():
    d=0.28; c=np.concatenate([np.linspace(400,4000,int(SR*d*0.5)),
                              np.linspace(4000,800,int(SR*d*0.5)+ (int(SR*d)-2*int(SR*d*0.5)))])
    body=onepole_lp(noise(d),c)*np.hanning(int(SR*d))
    return finalize(body, 0.6)

def whoosh_soft():
    d=0.35; c=np.concatenate([np.linspace(300,2500,int(SR*d*0.55)),
                              np.linspace(2500,600,int(SR*d)-int(SR*d*0.55))])
    body=onepole_lp(noise(d),c)*np.hanning(int(SR*d))
    return finalize(body, 0.5)

def swipe():
    d=0.18; c=np.linspace(3000,600,int(SR*d))
    body=onepole_lp(noise(d),c)*np.hanning(int(SR*d))
    return finalize(body, 0.6)

def transition():
    d=0.3; c=np.concatenate([np.linspace(500,3000,int(SR*d*0.5)),
                             np.linspace(3000,700,int(SR*d)-int(SR*d*0.5))])
    body=onepole_lp(noise(d),c)*np.hanning(int(SR*d))
    tone=glide(400,800,d,0.8)*adsr(d,0.03,0.06,0.5,0.15)*0.3
    return finalize(body+tone, 0.55)

def delete_swipe():
    d=0.2; c=np.linspace(2500,400,int(SR*d))
    body=onepole_lp(noise(d),c)*np.hanning(int(SR*d))
    tone=glide(600,250,d,0.8)*exp_env(d,14)*0.4
    return finalize(body+tone, 0.65)

def trash_crumple():
    d=0.28; body=onepole_bp=onepole_hp(onepole_lp(noise(d),3000),600)
    env=np.hanning(int(SR*d))*(0.5+0.5*np.random.uniform(0,1,int(SR*d)))
    return finalize(body*env, 0.6)

def coin():
    a=sine(1319,0.06)*exp_env(0.06,25); b=(sine(1976,0.16)+0.3*sine(3952,0.16))*exp_env(0.16,12)
    return finalize(np.concatenate([a,b]), 0.85)

def coin_double():
    seg=coin(); return finalize(np.concatenate([seg, np.zeros(int(SR*0.02)), seg])*1.0, 0.85)

def xp_up():
    return finalize(_arp([1047,1319,1568,2093], 0.07, 16, 0.3), 0.8)

def unlock():
    a=onepole_lp(noise(0.05),2000)*exp_env(0.05,80)*0.6
    a+=sine(500,0.05)*exp_env(0.05,50)*0.5
    b=(sine(880,0.22)+0.4*sine(1320,0.22))*exp_env(0.22,10)
    return finalize(np.concatenate([a,b]), 0.85)

def achievement():
    return finalize(_arp([784,988,1319,1568,2093], 0.1, 9, 0.35), 0.95)

def level_up():
    return finalize(_arp([523,659,784,1047,1319], 0.09, 10, 0.35), 0.95)

def pop_bubble():
    d=0.07; body=glide(950,320,d,0.5)*exp_env(d,28)
    return finalize(body, 0.85)

def type_key():
    d=0.03; body=onepole_lp(noise(d),4000)*exp_env(d,140)*0.5
    body+=sine(1800,d)*exp_env(d,120)*0.4
    return finalize(body, 0.6)

def refresh():
    d=0.22; body=glide(800,1300,d,0.7)*adsr(d,0.01,0.05,0.5,0.12)
    return finalize(body, 0.7)

def disabled_blip():
    d=0.09; body=partials([(240,1.0),(240,0.0)],d)*exp_env(d,30)
    return finalize(body, 0.7)

RECIPES = {
 "click-soft-tap":click_soft, "click-crisp-primary":click_crisp, "click-deep":click_deep,
 "tap-ui-tick":tap_tick, "tap-light":tap_light,
 "hover-airy-brush":hover_bright, "hover-soft":hover_soft,
 "toggle-switch-on":toggle_on, "toggle-switch-off":toggle_off,
 "switch-hard-on":switch_hard_on, "switch-hard-off":switch_hard_off,
 "checkbox-check":checkbox_check, "checkbox-uncheck":checkbox_uncheck,
 "select-item":select_1, "nav-forward":nav_forward, "nav-back":nav_back, "tab-switch":tab_switch,
 "success-subtle-ping":success_ping, "success-warm-chime":success_chime,
 "success-celebrate":success_celebrate, "loading-complete-chord":complete_chord,
 "error-soft-thud":error_soft, "error-sharp-alert":error_sharp,
 "warning-buzz":warning_buzz, "invalid-thunk":invalid_thunk,
 "notification-gentle-bell":notify_bell, "notification-ding":notify_ding,
 "message-incoming-pop":message_in, "message-sent-swish":message_sent, "mention-pop":mention_pop,
 "modal-open-rise":modal_open, "modal-close-fall":modal_close,
 "drawer-open":drawer_open, "drawer-close":drawer_close,
 "popover-pop":popover_pop, "dropdown-open":dropdown_open,
 "transition-smooth-whoosh":whoosh_soft, "whoosh-short":whoosh_short,
 "swipe":swipe, "transition-glide":transition,
 "delete-soft-swipe":delete_swipe, "trash-crumple":trash_crumple,
 "coin-collect":coin, "coin-double":coin_double, "xp-up":xp_up,
 "confirm-unlock":unlock, "achievement":achievement, "level-up":level_up,
 "pop-bubble":pop_bubble, "type-key":type_key, "refresh":refresh, "disabled-blip":disabled_blip,
}

def main():
    np.random.seed(7)
    outdir=os.path.join(os.path.dirname(__file__), "..", "assets", "sounds")
    outdir=os.path.abspath(outdir); os.makedirs(outdir, exist_ok=True)
    for name, fn in RECIPES.items():
        sig=fn().astype(np.float32)
        write_wav(os.path.join(outdir, name+".wav"), sig)
    print(f"Generated {len(RECIPES)} sounds -> {outdir}")

if __name__=="__main__":
    main()
