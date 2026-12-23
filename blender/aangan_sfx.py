"""Sound for aangan_test.py, synthesised with numpy (no samples, no licences). python aangan_sfx.py out.wav"""
import sys, wave, numpy as np
SR = 44100; N = SR*10; mix = np.zeros(N+SR*4); rng = np.random.default_rng(1)
T = lambda d: np.arange(int(d*SR))/SR
def add(t, s, g=1.0): i = int(t*SR); mix[i:i+len(s)] += (s*g)[:len(mix)-i]
def sweep(f0, f1, d, dec=4, shape=1.0, vib=0):
    t = T(d); f = f0*(f1/f0)**((t/d)**shape)*(1+vib*np.sin(2*np.pi*22*t)); p = 2*np.pi*np.cumsum(f)/SR
    return (np.sin(p)+.25*np.sin(2*p))*np.exp(-dec*t)*np.minimum(1, t/.004)*np.minimum(1, (d-t)/.01)
def bell(f, d, dec): t = T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-dec*(1+.5*i)*t) for i, (r, a) in enumerate([(1, 1), (2.0, .6), (2.76, .5), (4.1, .3), (5.4, .2)]))*np.minimum(1, t/.002)
def noise(d, dec, k): x = rng.normal(size=int(d*SR)); x = np.convolve(x, np.ones(k)/k, "same")*k**.5; return x*np.exp(-dec*T(d))
def pluck(f, d=.5, dec=7): t = T(d); return sum(np.sin(2*np.pi*f*n*t)/n*np.exp(-dec*n**.6*t) for n in (1, 2, 3, 4))*np.minimum(1, t/.002)
def tabla(f, d=.22): t = T(d); return np.sin(2*np.pi*(f*t+f*.02*(1-np.exp(-40*t))))*np.exp(-16*t)
hz = lambda m: 440*2**((m-69)/12)
HOP = .46
for i in range(3): add(i*HOP, sweep(260+40*i, 620+60*i, .22, 7), .22); add((i+1)*HOP, tabla(120), .35)
# playful pizzicato walk (raag Bhupali notes: Sa Re Ga Pa Dha)
for i, m in enumerate([60, 64, 67, 72, 69, 67]): add(i*HOP/2, pluck(hz(m)), .16)
add(1.66, sweep(400, 200, .14, 6), .2); add(1.86, sweep(300, 1500, .30, 4, .7), .30); add(1.92, bell(1400, .9, 5), .10)   # the "take"
for i, m in enumerate([48, 0, 51, 0, 48, 0, 53, 51]):                                                                       # sneaking
    if m: add(2.45+i*.145, pluck(hz(m), .3, 12), .26)
    else: add(2.45+i*.145, noise(.03, 120, 2), .05)
add(3.6, sweep(330, 150, .45, 2, 1, .05), .14)                                    # crouch creak
add(4.08, sweep(220, 1100, .38, 3), .26); w = noise(.4, 3, 12); add(4.10, w*np.sin(np.linspace(0, np.pi, len(w))), .10)
add(4.50, noise(.25, 22, 40), .30); add(4.50, tabla(70, .4), .7); add(4.50, bell(820, 1.0, 5), .16); add(4.66, bell(860, .5, 9), .10); add(4.80, bell(900, .4, 12), .07)
add(4.54, sweep(500, 2600, .55, 3), .15); add(4.56, bell(392, 4, 1.0), .12)       # laddoo flies, temple bell answers
for t in (5.72, 6.08): add(t, noise(.02, 200, 1), .10); add(t, pluck(1500, .08, 40), .10)   # blinks in silence = the joke
add(6.02, sweep(2400, 700, .43, 1), .09)                                          # falling whistle
add(6.45, tabla(170, .3), .8); add(6.45, sweep(700, 240, .35, 6, 1, .12), .35); add(6.46, bell(1046, 1.6, 3), .20)
add(6.60, sweep(300, 900, .3, 4), .16); add(6.98, sweep(900, 180, .10, 5), .45); add(7.04, tabla(100, .2), .4)
for i in range(8): add(7.50+i/6.4, noise(.07, 45, 5), .10); add(7.50+i/6.4, tabla(95 if i % 2 else 140), .22)
for i, m in enumerate([72, 76, 79, 81, 84]): add(7.5+i*.3125, pluck(hz(m-12), .6), .15)
for i, m in enumerate([72, 76, 79, 84]): add(8.9+i*.09, pluck(hz(m), 1.2, 3), .18)
add(9.17, bell(523, 3, 1.4), .14); add(9.30, bell(2600, .5, 8), .08)
x = mix[:N]; d = int(.043*SR); y = x.copy()
for k in range(1, 5): y[d*k:] += x[:-d*k]*.22*.6**k                                # small courtyard echo
y = np.tanh(y*1.5); y /= abs(y).max()/.85; y[-SR//4:] *= np.linspace(1, 0, SR//4)
with wave.open(sys.argv[1], "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype(np.int16).tobytes())
