#!/usr/bin/env python3
"""Generate original, lightweight character voices and animatronic/mechanical SFX."""
from pathlib import Path
import math
import random
import struct
import sys
import wave

RATE = 22050
TAU = math.tau
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT = ROOT / "audio"
OUT.mkdir(parents=True, exist_ok=True)

MASCOTS = {
    "bublik": (238.0, 0.30, 0.24, 0.08),
    "miss_murr": (174.0, 0.22, 0.31, 0.12),
    "madam_saldo": (318.0, 0.24, 0.20, 0.18),
    "ping": (112.0, 0.42, 0.16, 0.06),
    "hopper": (68.0, 0.62, 0.34, 0.20),
}
HUMANS = {
    "ivan": (118.0, 0.12, 0.08),
    "asya": (186.0, 0.10, 0.06),
    "boris": (92.0, 0.14, 0.10),
    "cafe_owner": (154.0, 0.09, 0.05),
    "arkady": (58.0, 0.22, 0.18),
}

def write(name, duration, fn):
    rng = random.Random(901 + sum(map(ord, name)))
    samples = bytearray()
    for i in range(int(RATE * duration)):
        t = i / RATE
        value = math.tanh(fn(t, duration, rng) * 1.1) * 0.82
        samples.extend(struct.pack("<h", int(max(-1.0, min(1.0, value)) * 32767)))
    with wave.open(str(OUT / (name + ".wav")), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(samples)

def env(t, attack, decay):
    return min(1.0, t / max(attack, 0.0001)) * math.exp(-t / max(decay, 0.0001))

def noise(rng, level):
    return rng.uniform(-level, level)

def mascot_sound(kind, base, grit, metal, rasp):
    def generate(t, duration, rng):
        fade = env(t, 0.008, duration * (0.32 if kind == "jumpscare" else 0.58))
        wobble = math.sin(TAU * (2.0 + metal * 5.0) * t)
        if kind == "idle":
            pulse = max(0.0, math.sin(TAU * (1.4 + metal) * t)) ** 16
            servo = math.sin(TAU * (base * (1.0 + .025*wobble)) * t)
            tick = noise(rng, .20) * math.exp(-((t % .23) * 34.0)) if t % .23 < .05 else 0.0
            return fade * (.12 * servo + .10 * pulse * math.sin(TAU * base * 2.4 * t) + .08 * tick)
        if kind == "alert":
            sweep = base * (1.9 - .8 * min(1.0, t / duration))
            return fade * (.24 * math.sin(TAU * sweep * t) + .14 * math.sin(TAU * sweep * 2.7 * t) + noise(rng, .16) * grit)
        if kind == "chase":
            pulse = .5 + .5 * math.sin(TAU * (5.0 + metal * 3.0) * t)
            growl = math.sin(TAU * (base * .55 + 23.0 * math.sin(TAU * 3.1 * t)) * t)
            scrape = noise(rng, .24) * (0.35 + pulse * .65)
            return fade * (.34 * growl + .12 * math.sin(TAU * base * 2.1 * t) + scrape * grit)
        if kind == "search":
            phase = t % .22
            tap = math.sin(TAU * (base * 2.8) * phase) * math.exp(-phase * 28.0) if phase < .11 else 0.0
            spring = .12 * math.sin(TAU * (base * .8) * t) * math.exp(-t * 1.5)
            return fade * (tap * metal + spring + noise(rng, .08) * grit)
        if kind == "jumpscare":
            sweep = base * (3.4 - 2.0 * min(1.0, t / duration))
            hit = math.sin(TAU * (58.0 + 34.0 * math.sin(TAU * 7.0 * t)) * t)
            return fade * (.42 * hit + .22 * math.sin(TAU * sweep * t) + noise(rng, .46) * (grit + .25))
        if kind == "servo":
            sweep = base * (1.0 + .4 * math.sin(TAU * 2.3 * t))
            return fade * (.25 * math.sin(TAU * sweep * t) + .20 * math.sin(TAU * sweep * 2.3 * t) + noise(rng, .16) * metal)
        return 0.0
    return generate

def human_voice(base, grit, breath):
    def generate(t, duration, rng):
        pulse = max(0.0, math.sin(TAU * (base / 5.0) * t)) ** 3
        formant_a = math.sin(TAU * base * t)
        formant_b = math.sin(TAU * base * 2.7 * t + .3)
        formant_c = math.sin(TAU * base * 4.1 * t + .7)
        radio = noise(rng, grit) * (0.45 + .55 * math.sin(TAU * 8.0 * t) ** 2)
        return env(t, .018, .15) * (.10 * pulse * (formant_a + .35*formant_b + .16*formant_c) + radio + breath * .08 * math.sin(TAU * 62.0 * t))
    return generate

# Non-verbal mascot sounds: no words, no intelligible speech, and a distinct timbre per character.
for mascot, (base, grit, metal, rasp) in MASCOTS.items():
    for kind, duration in (("idle", .72), ("alert", .58), ("chase", .92),
                           ("search", .66), ("jumpscare", 1.22), ("servo", .44)):
        write(f"mascot_{mascot}_{kind}", duration, mascot_sound(kind, base, grit, metal, rasp))

# Short, subtle voice textures cue text dialogue without pretending to contain spoken words.
for person, (base, grit, breath) in HUMANS.items():
    write(f"voice_{person}", .24, human_voice(base, grit, breath))

# Additional physical foley for doors, handles, spring mechanisms and character movement.
foley = {
    "door_handle_turn": (.24, lambda t,d,r: .22*math.sin(TAU*680*t)*math.exp(-t*24)+.10*noise(r,.2)*math.exp(-t*16)),
    "door_hinge_creak": (.68, lambda t,d,r: .18*math.sin(TAU*(110+85*t)*t)*math.exp(-t*1.7)+.10*noise(r,.18)*math.exp(-t*2)),
    "door_latch_lock": (.34, lambda t,d,r: .32*math.sin(TAU*180*t)*math.exp(-t*18)+.16*math.sin(TAU*520*max(0,t-.08))*math.exp(-max(0,t-.08)*20)),
    "springlock_double_click": (.46, lambda t,d,r: sum(.32*math.sin(TAU*740*(t-s))*math.exp(-(t-s)*32) for s in (.035,.19) if t>=s)+.12*math.sin(TAU*88*t)*math.exp(-t*6)),
    "servo_motor_short": (.55, lambda t,d,r: .19*math.sin(TAU*(72+95*t)*t)*math.exp(-t*2)+.08*noise(r,.2)*math.exp(-t*3)),
    "metal_body_shift": (.42, lambda t,d,r: .26*math.sin(TAU*130*t)*math.exp(-t*9)+.14*noise(r,.25)*math.exp(-t*8)),
    "character_cloth_rustle": (.34, lambda t,d,r: noise(r,.22)*math.exp(-t*5)+.035*math.sin(TAU*210*t)*math.exp(-t*7)),
    "dialogue_tick": (.11, lambda t,d,r: .18*math.sin(TAU*980*t)*math.exp(-t*35)),
    # Object handling: tactile, short and distinct so repeated actions never sound generic.
    "paper_rustle": (.52, lambda t,d,r: noise(r,.26)*math.exp(-t*2.8)*(0.35+0.65*abs(math.sin(TAU*13*t)))),
    "key_jingle": (.62, lambda t,d,r: sum(.16*math.sin(TAU*f*(t-q))*math.exp(-(t-q)*11) for q,f in ((.01,1280),(.09,930),(.21,1540),(.34,1120)) if t>=q)),
    "tool_clank": (.38, lambda t,d,r: sum(.27*math.sin(TAU*f*(t-q))*math.exp(-(t-q)*24) for q,f in ((.005,210),(.07,780),(.16,460)) if t>=q)+.08*noise(r,.2)*math.exp(-t*10)),
    "drawer_open": (.64, lambda t,d,r: .12*math.sin(TAU*(72+35*t)*t)*math.exp(-t*1.6)+noise(r,.12)*math.exp(-t*2)),
    "drawer_close": (.42, lambda t,d,r: .30*math.sin(TAU*125*t)*math.exp(-t*17)+.18*math.sin(TAU*430*max(0,t-.06))*math.exp(-max(0,t-.06)*22)),
    "generator_switch": (.56, lambda t,d,r: .25*math.sin(TAU*180*t)*math.exp(-t*12)+(.12*math.sin(TAU*48*t)*min(1,t*8) if t>.08 else 0)+.07*noise(r,.18)*math.exp(-t*5)),
    "mechanical_whirr": (.92, lambda t,d,r: (.12+.08*math.sin(TAU*5*t))*math.sin(TAU*(58+18*t)*t)+.045*noise(r,.18)),
    "car_passby": (1.65, lambda t,d,r: (0.17*math.sin(TAU*(48+105*t)*t)+.12*noise(r,.25))*math.sin(math.pi*t/1.65)**1.4),
    "tire_roll": (.85, lambda t,d,r: (.10*math.sin(TAU*62*t)+.07*noise(r,.3))*math.sin(math.pi*t/.85)),
    "vending_dispense": (1.08, lambda t,d,r: .12*math.sin(TAU*54*t)*math.exp(-t*.8)+sum(.22*math.sin(TAU*160*(t-q))*math.exp(-(t-q)*18) for q in (.48,.82) if t>=q)),
    "chair_creak": (.58, lambda t,d,r: .15*math.sin(TAU*(92+75*t)*t)*math.exp(-t*2.1)+.05*noise(r,.2)*math.exp(-t*3)),
    "bench_creak": (.48, lambda t,d,r: .13*math.sin(TAU*(74+34*t)*t)*math.exp(-t*2.8)+.06*noise(r,.18)*math.exp(-t*3)),
    "crate_drag": (.76, lambda t,d,r: .16*noise(r,.32)*math.exp(-t*.8)+.07*math.sin(TAU*39*t)*math.exp(-t*1.4)),
    "glass_clink": (.34, lambda t,d,r: sum(.18*math.sin(TAU*f*(t-q))*math.exp(-(t-q)*19) for q,f in ((.01,1320),(.08,1780),(.15,990)) if t>=q)),
    "object_drop": (.46, lambda t,d,r: .31*math.sin(TAU*95*t)*math.exp(-t*16)+.13*noise(r,.2)*math.exp(-t*9)),
    "springlock_snap": (.72, lambda t,d,r: .38*math.sin(TAU*86*t)*math.exp(-t*17)+.24*math.sin(TAU*710*t)*math.exp(-t*23)+.12*noise(r,.2)*math.exp(-t*12)),
}
for name, (duration, fn) in foley.items():
    write(name, duration, fn)

print(f"Generated {len(MASCOTS)*6} non-verbal mascot sounds, {len(HUMANS)} dialogue voice cues and {len(foley)} mechanical, object and environmental effects.")
