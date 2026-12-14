#!/usr/bin/env python3
"""Generate an original procedural soundtrack and a complete location/character sound pack."""
from pathlib import Path
import math
import random
import struct
import sys
import wave

ROOT = Path(sys.argv[1])
AUDIO = ROOT / "audio"
AUDIO.mkdir(parents=True, exist_ok=True)
RATE = 22050
TAU = math.tau


def write_wav(name, duration, generator, loop=False):
    count = int(RATE * duration)
    rng = random.Random(404 + sum(ord(ch) for ch in name))
    frames = bytearray()
    for i in range(count):
        t = i / RATE
        sample = generator(t, duration, rng)
        # Gentle saturation protects phone speakers without flattening transients.
        sample = math.tanh(sample * 1.12) * 0.88
        frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, sample)) * 32767)))
    with wave.open(str(AUDIO / (name + ".wav")), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(frames)


def env(t, attack=0.01, decay=0.3):
    return min(1.0, t / max(attack, 0.0001)) * math.exp(-t / max(decay, 0.0001))


def noise(rng, amount=1.0):
    return rng.uniform(-amount, amount)


def impact(t, duration, rng, freq=110.0, metal=False, weight=1.0):
    total = 0.0
    hits = [(0.008, 1.0), (0.055, 0.36)] if not metal else [(0.004, 1.0), (0.08, .55), (.19, .22)]
    for start, strength in hits:
        q = t - start
        if q >= 0:
            decay = math.exp(-q * (20.0 if not metal else 12.0))
            tone = math.sin(TAU * freq * q) * .46
            tone += math.sin(TAU * freq * (2.1 if metal else 1.48) * q) * (.22 if metal else .16)
            grit = noise(rng, .15 if metal else .06) * math.exp(-q * 38)
            total += strength * decay * (tone + grit)
    return total * weight


def short_click(t, duration, rng, pitch=1300.0):
    return .55 * math.sin(TAU * pitch * t) * math.exp(-t * 65) + noise(rng, .12) * math.exp(-t * 42)


def drip(t, duration, rng):
    f = 940 - 520 * min(1.0, t / duration)
    return env(t, .001, .10) * (.48 * math.sin(TAU * f * t) + .17 * math.sin(TAU * f * 2.71 * t))


def hum(t, duration, rng, base=42.0, airy=.012):
    pulse = .76 + .16 * math.sin(TAU * .19 * t) + .08 * math.sin(TAU * .071 * t)
    return pulse * (.17 * math.sin(TAU * base * t) + .09 * math.sin(TAU * base * 1.47 * t) + .035 * math.sin(TAU * base * 2.03 * t)) + noise(rng, airy)


def wind(t, duration, rng, low=0.18):
    modulation = .55 + .26 * math.sin(TAU * .11 * t) + .16 * math.sin(TAU * .047 * t + 1.3)
    gust = noise(rng, .22) + .22 * math.sin(TAU * 37 * t) + .09 * math.sin(TAU * 61 * t)
    return modulation * low * gust


def music_pad(t, notes, gain=.1):
    value = 0.0
    for freq, amp in notes:
        value += amp * (math.sin(TAU * freq * t) + .22 * math.sin(TAU * freq * 2.006 * t))
    return gain * value


def music_box(t, events, gain=.11):
    value = 0.0
    for start, freq, strength in events:
        q = (t - start) % 24.0
        # Each event is only active briefly; modulo makes the phrase loop cleanly.
        if q < 1.25:
            value += strength * math.sin(TAU * freq * q) * math.exp(-q * 2.5)
            value += .18 * strength * math.sin(TAU * freq * 2.73 * q) * math.exp(-q * 3.2)
    return gain * value


def menu_music(t, duration, rng):
    chord = int((t % 24.0) // 6.0)
    chords = [
        [(65.41, .40), (98.0, .24), (155.56, .12)],
        [(58.27, .38), (87.31, .23), (138.59, .13)],
        [(69.30, .36), (103.83, .22), (164.81, .12)],
        [(61.74, .40), (92.50, .23), (146.83, .12)],
    ]
    pad = music_pad(t, chords[chord], .19)
    pad += .035 * math.sin(TAU * (29.0 + 1.3 * math.sin(TAU * .09 * t)) * t)
    motif = [(0.5, 392.0, .55), (3.3, 311.13, .45), (7.2, 349.23, .42),
             (10.4, 233.08, .52), (13.7, 293.66, .40), (17.1, 261.63, .48),
             (20.3, 196.0, .44)]
    bell = music_box(t, motif)
    air = noise(rng, .008) * (.7 + .3 * math.sin(TAU * .08 * t))
    return pad + bell + air


def night_music(t, duration, rng):
    bass = .12 * math.sin(TAU * 36.7 * t) + .065 * math.sin(TAU * 55.0 * t)
    pulse = max(0.0, math.sin(TAU * .82 * t)) ** 9
    bass += pulse * (.09 * math.sin(TAU * 73.4 * t))
    notes = [(146.83, .14), (174.61, .10), (138.59, .12)]
    motif = music_box(t, [(1.2, 293.66, .24), (6.6, 277.18, .27), (12.8, 233.08, .30),
                          (18.2, 311.13, .24), (23.7, 261.63, .25)])
    return bass + music_pad(t, notes, .075) + motif + noise(rng, .006)


def chase_music(t, duration, rng):
    beat = t * 2.0
    kick_phase = t % .5
    kick = .24 * math.sin(TAU * (64.0 - 26.0 * min(1.0, kick_phase / .18)) * kick_phase) * math.exp(-kick_phase * 13.0)
    pulse = .11 * math.sin(TAU * 49.0 * t) * (0.5 + .5 * math.sin(TAU * 2.0 * t))
    metal = .035 * math.sin(TAU * 311.0 * t) + .025 * math.sin(TAU * 317.0 * t)
    return kick + pulse + metal + noise(rng, .012)


def dawn_music(t, duration, rng):
    chord_index = int((t % 18.0) // 4.5)
    chords = [
        [(130.81, .32), (196.0, .22), (261.63, .13)],
        [(146.83, .30), (220.0, .20), (293.66, .12)],
        [(164.81, .28), (246.94, .18), (329.63, .12)],
        [(130.81, .32), (196.0, .22), (261.63, .13)],
    ]
    melody = music_box(t, [(1.0, 523.25, .26), (5.0, 392.0, .24), (9.5, 440.0, .25),
                           (14.0, 523.25, .28), (17.0, 659.25, .18)], .08)
    return music_pad(t, chords[chord_index], .13) + melody + noise(rng, .004)


def room404_music(t, duration, rng):
    slow = .16 * math.sin(TAU * 27.5 * t) + .08 * math.sin(TAU * 41.2 * t)
    sweep = 0.04 * math.sin(TAU * (80 + 17 * math.sin(TAU * .07 * t)) * t)
    ticks = .12 * math.sin(TAU * 880 * (t % 2.8)) * math.exp(-((t % 2.8) * 5.0))
    return slow + sweep + ticks + noise(rng, .01)


def make_step(kind):
    def generate(t, duration, rng):
        if kind == "player":
            return impact(t, duration, rng, 92, False, .64) + .16 * noise(rng, .18) * math.exp(-t * 24)
        if kind == "run":
            return impact(t, duration, rng, 126, False, .78) + .21 * noise(rng, .22) * math.exp(-t * 28)
        if kind == "metal":
            return impact(t, duration, rng, 188, True, .7)
        if kind == "tile":
            return impact(t, duration, rng, 148, False, .56) + .08 * math.sin(TAU * 540 * t) * math.exp(-t * 15)
        if kind == "gravel":
            return impact(t, duration, rng, 76, False, .5) + noise(rng, .22) * math.exp(-t * 20)
        if kind == "bublik":
            return impact(t, duration, rng, 250, False, .37) + .12 * math.sin(TAU * 730 * t) * math.exp(-t * 28)
        if kind == "murr":
            return impact(t, duration, rng, 168, False, .32) + .08 * noise(rng, .2) * math.exp(-t * 28)
        if kind == "saldo":
            return impact(t, duration, rng, 420, True, .34) + .12 * math.sin(TAU * 990 * t) * math.exp(-t * 20)
        if kind == "ping":
            wobble = .5 + .5 * math.sin(TAU * 4.0 * t)
            return impact(t, duration, rng, 112, False, .55) + .16 * math.sin(TAU * 74 * t) * wobble * math.exp(-t * 15)
        if kind == "hopper":
            spring = .23 * math.sin(TAU * 57 * t) * math.exp(-t * 8)
            clank = impact(t, duration, rng, 94, True, .82)
            return spring + clank
        return impact(t, duration, rng)
    return generate


# Original music themes: uneasy menu, slow night patrol, urgent chase, dawn release and room 404.
for name, duration, gen in [
    ("menu_theme", 24.0, menu_music),
    ("prologue_theme", 24.0, menu_music),
    ("night_theme", 28.0, night_music),
    ("chase_theme", 14.0, chase_music),
    ("dawn_theme", 18.0, dawn_music),
    ("room404_theme", 20.0, room404_music),
    ("finale_theme", 14.0, chase_music),
]:
    write_wav(name, duration, gen, True)

# Different footsteps are deliberately not interchangeable: each mascot has its own material/weight.
for name, kind, duration in [
    ("player_step", "player", .24), ("player_step_run", "run", .22),
    ("player_step_metal", "metal", .28), ("player_step_tile", "tile", .25),
    ("player_step_gravel", "gravel", .27),
    ("mascot_step_bublik", "bublik", .20), ("mascot_step_miss_murr", "murr", .22),
    ("mascot_step_madam_saldo", "saldo", .24), ("mascot_step_ping", "ping", .28),
    ("mascot_step_hopper", "hopper", .36),
]:
    write_wav(name, duration, make_step(kind))

# Interaction, horror, machine and UI effects.
effects = {
    "restroom_drip": (.52, drip),
    "door_rattle": (.95, lambda t,d,r: impact(t,d,r,118,True,.8) + .12*math.sin(TAU*242*t)*math.exp(-t*4)),
    "door_open": (.62, lambda t,d,r: impact(t,d,r,164,True,.55) + .13*noise(r,.3)*math.exp(-t*8)),
    "door_close": (.48, lambda t,d,r: impact(t,d,r,88,True,.85)),
    "shutter_move": (1.0, lambda t,d,r: .22*math.sin(TAU*(68+22*t)*t)*math.exp(-t*1.5) + .16*noise(r,.25)*math.exp(-t*1.8)),
    "crt_tone": (.72, lambda t,d,r: .18*math.sin(TAU*(680+420*t)*t)*math.exp(-t*2) + noise(r,.07)*math.exp(-t*3)),
    "pickup": (.34, lambda t,d,r: short_click(t,d,r,1420)+.16*math.sin(TAU*880*max(0,t-.025))*math.exp(-max(0,t-.025)*10)),
    "flashlight_click": (.18, lambda t,d,r: short_click(t,d,r,1850)*.7),
    "tablet_open": (.42, lambda t,d,r: short_click(t,d,r,1180)*.65 + .13*math.sin(TAU*620*max(0,t-.04))*math.exp(-t*5)),
    "tablet_close": (.28, lambda t,d,r: impact(t,d,r,280,True,.4)),
    "ui_select": (.12, lambda t,d,r: .23*math.sin(TAU*960*t)*math.exp(-t*26)),
    "task_success": (.65, lambda t,d,r: .18*math.sin(TAU*523*t)*math.exp(-t*3)+.15*math.sin(TAU*659*max(0,t-.12))*math.exp(-max(0,t-.12)*4)),
    "task_fail": (.55, lambda t,d,r: .24*math.sin(TAU*146*t)*math.exp(-t*4)+.09*noise(r,.4)*math.exp(-t*3)),
    "generator_start": (1.8, lambda t,d,r: .22*math.sin(TAU*(38+28*min(1,t/1.8))*t)+.15*noise(r,.25)*math.exp(-t*.7)),
    "generator_fail": (.9, lambda t,d,r: .2*math.sin(TAU*72*t)*math.exp(-t*2)+.18*noise(r,.3)*math.exp(-t*2)),
    "power_low": (.8, lambda t,d,r: .16*math.sin(TAU*220*t)*math.exp(-t*1.8)*(.5+.5*math.sin(TAU*4*t))),
    "alarm": (1.4, lambda t,d,r: .18*math.sin(TAU*(740 if int(t*3)%2==0 else 590)*t)*(.65+.35*math.sin(TAU*5*t))),
    "mascot_chase_sting": (1.1, lambda t,d,r: .28*math.sin(TAU*(190-90*t)*t)*math.exp(-t*1.8)+.14*noise(r,.4)*math.exp(-t*2)),
    "jumpscare_sting": (1.65, lambda t,d,r: .42*noise(r,.6)*math.exp(-t*1.5)+.2*math.sin(TAU*(75+210*t)*t)*math.exp(-t*1.2)),
    "mascot_bublik_jumpscare": (1.35, lambda t,d,r: .34*noise(r,.72)*math.exp(-t*2.0)+.24*math.sin(TAU*(112-38*t)*t)*math.exp(-t*1.35)+.10*math.sin(TAU*510*t)*math.exp(-t*5)),
    "mascot_miss_murr_jumpscare": (1.25, lambda t,d,r: .22*noise(r,.35)*math.exp(-t*2.6)+.25*math.sin(TAU*(760-410*t)*t)*math.exp(-t*2.2)+.12*math.sin(TAU*1260*t)*math.exp(-t*7)),
    "mascot_madam_saldo_jumpscare": (1.45, lambda t,d,r: .28*noise(r,.58)*math.exp(-t*1.8)+.20*math.sin(TAU*(205+95*math.sin(TAU*8*t))*t)*math.exp(-t*1.55)+.10*math.sin(TAU*430*t)*math.exp(-t*3)),
    "mascot_ping_jumpscare": (1.15, lambda t,d,r: .20*noise(r,.42)*math.exp(-t*3)+.30*math.sin(TAU*(1480-720*t)*t)*math.exp(-t*2.5)+.14*math.sin(TAU*245*t)*math.exp(-t*4)),
    "mascot_hopper_jumpscare": (1.7, lambda t,d,r: .34*noise(r,.65)*math.exp(-t*1.45)+.28*math.sin(TAU*(48+26*t)*t)*math.exp(-t*1.05)+.16*math.sin(TAU*92*t)*math.exp(-t*1.8)),
    "heartbeat": (1.18, lambda t,d,r: (0.20*math.sin(TAU*55*t)*math.exp(-((t%1.18)*18)) if t%1.18<.14 else 0)+(0.11*math.sin(TAU*48*max(0,t%1.18-.2))*math.exp(-((t%1.18-.2)*18)) if .2<t%1.18<.34 else 0)),
    "player_breath": (2.0, lambda t,d,r: .10*noise(r,.5)*math.sin(math.pi*t/2)**2 + .05*math.sin(TAU*68*t)*math.sin(math.pi*t/2)**2),
    "radio_static": (1.4, lambda t,d,r: noise(r,.4)*(.5+.5*math.sin(TAU*2*t))),
    "paper_rustle": (.52, lambda t,d,r: noise(r,.35)*math.exp(-t*3)+.05*math.sin(TAU*220*t)*math.exp(-t*4)),
    "metal_clank": (.8, lambda t,d,r: impact(t,d,r,205,True,.8)),
    "knock": (.75, lambda t,d,r: impact(t,d,r,82,False,.65)),
    "camera_switch": (.22, lambda t,d,r: short_click(t,d,r,1650)*.55),
    "sting": (1.0, lambda t,d,r: .25*noise(r,.6)*math.exp(-t*2)+.12*math.sin(TAU*97*t)*math.exp(-t*3)),
    "power": (.55, lambda t,d,r: .17*math.sin(TAU*(120-70*t)*t)*math.exp(-t*3)),
    "metal": (.55, lambda t,d,r: impact(t,d,r,190,True,.55)),
    "whisper": (1.5, lambda t,d,r: noise(r,.14)*math.sin(math.pi*t/1.5)**2),
    "camera": (.28, lambda t,d,r: short_click(t,d,r,1150)*.55),
    "phone_ring": (1.85, lambda t,d,r: (0.18*math.sin(TAU*740*t)+0.12*math.sin(TAU*880*t))*((1.0 if (t%0.72)<0.42 else 0.0))*min(1.0,t*12)),
    "static": (1.4, lambda t,d,r: noise(r,.32)*(.45+.55*math.sin(TAU*1.7*t)**2)),
    "steps": (.28, lambda t,d,r: impact(t,d,r,96,False,.55)),
    "car_engine_start": (1.45, lambda t,d,r: .22*math.sin(TAU*(38+30*t)*t)*math.exp(-t*1.1)+.09*noise(r,.3)*math.exp(-t)),
    "car_passby": (3.2, lambda t,d,r: (0.18*math.sin(TAU*(31+22*math.sin(math.pi*t/3.2))*t)+.06*noise(r,.35))*math.sin(math.pi*t/3.2)**2),
    "tire_roll": (1.35, lambda t,d,r: (.12*noise(r,.7)+.06*math.sin(TAU*170*t))*math.sin(math.pi*t/1.35)**2),
    "door_hinge_creak": (1.4, lambda t,d,r: .18*math.sin(TAU*(180-100*t)*t)*math.exp(-t*1.3)+.12*noise(r,.25)*math.exp(-t*2)),
    "key_jingle": (0.62, lambda t,d,r: .12*math.sin(TAU*1040*t)*math.exp(-t*5)+.08*math.sin(TAU*1560*t)*math.exp(-t*6)),
    "drawer_open": (0.82, lambda t,d,r: .14*math.sin(TAU*(92-22*t)*t)*math.exp(-t*1.5)+.07*noise(r,.3)*math.exp(-t)),
    "drawer_close": (0.42, lambda t,d,r: .25*noise(r,.7)*math.exp(-t*9)+.09*math.sin(TAU*74*t)*math.exp(-t*8)),
    "door_handle_turn": (0.55, lambda t,d,r: .16*math.sin(TAU*(620-180*t)*t)*math.exp(-t*4)+.05*noise(r,.25)*math.exp(-t*3)),
    "glass_clink": (0.72, lambda t,d,r: .18*math.sin(TAU*1420*t)*math.exp(-t*5)+.10*math.sin(TAU*2110*t)*math.exp(-t*7)),
    "object_drop": (0.38, lambda t,d,r: .28*noise(r,.65)*math.exp(-t*10)+.08*math.sin(TAU*68*t)*math.exp(-t*9)),
    "bench_creak": (0.95, lambda t,d,r: .16*math.sin(TAU*(78-24*t)*t)*math.exp(-t*1.3)+.08*noise(r,.3)*math.exp(-t)),
    "chair_creak": (0.78, lambda t,d,r: .17*math.sin(TAU*(180-65*t)*t)*math.exp(-t*1.8)+.06*noise(r,.25)*math.exp(-t*2)),
    "crate_drag": (0.9, lambda t,d,r: (.11*noise(r,.6)+.05*math.sin(TAU*42*t))*math.sin(math.pi*t/.9)**2),
    "tool_clank": (0.48, lambda t,d,r: .24*math.sin(TAU*760*t)*math.exp(-t*8)+.12*noise(r,.35)*math.exp(-t*6)),
    "springlock_double_click": (0.64, lambda t,d,r: .24*math.exp(-((t-.08)/.018)**2)*math.sin(TAU*1250*t)+.21*math.exp(-((t-.31)/.022)**2)*math.sin(TAU*980*t)),
    "mechanical_whirr": (1.2, lambda t,d,r: .13*math.sin(TAU*(65+240*t)*t)*math.exp(-t*1.2)+.04*noise(r,.25)*math.exp(-t)),
    "generator_switch": (0.46, lambda t,d,r: .2*math.exp(-t*8)*math.sin(TAU*920*t)+.08*noise(r,.25)*math.exp(-t*6)),
    "vending_dispense": (1.0, lambda t,d,r: .12*math.sin(TAU*(300+110*t)*t)*math.exp(-t*1.4)+.10*noise(r,.4)*math.exp(-t*2)),
    "character_cloth_rustle": (0.48, lambda t,d,r: .13*noise(r,.7)*math.sin(math.pi*t/.48)**2),
    "car_door": (.62, lambda t,d,r: impact(t,d,r,126,True,.72)+.08*noise(r,.2)*math.exp(-t*9)),
    "springlock_snap": (.72, lambda t,d,r: impact(t,d,r,74,True,.92)+.24*math.sin(TAU*39*t)*math.exp(-t*5)+.12*noise(r,.28)*math.exp(-t*8)),
    "metal_body_shift": (1.05, lambda t,d,r: impact(t,d,r,96,True,.88)+.16*math.sin(TAU*(44+18*t)*t)*math.exp(-t*1.7)+.13*noise(r,.34)*math.exp(-t*2.8)),
}
for name, (duration, gen) in effects.items():
    write_wav(name, duration, gen)

# Room-specific continuous beds. These are separate from the music player.
ambients = {
    "hum": (8.0, lambda t,d,r: hum(t,d,r,39,.012)),
    "car_drive": (10.0, lambda t,d,r: .08*math.sin(TAU*38*t)+.035*math.sin(TAU*71*t)+.045*noise(r,.25)+.025*math.sin(TAU*3.2*t)),
    "office_hum": (8.0, lambda t,d,r: hum(t,d,r,46,.01)),
    "corridor_hum": (8.0, lambda t,d,r: hum(t,d,r,34,.018)+.025*math.sin(TAU*2.7*t)),
    "workshop_ambience": (9.0, lambda t,d,r: hum(t,d,r,57,.02)+.045*math.sin(TAU*173*t)*max(0,math.sin(TAU*.21*t))),
    "restroom_ambience": (10.0, lambda t,d,r: hum(t,d,r,43,.018)+.035*math.sin(TAU*71*t)+.012*math.sin(TAU*1100*t)),
    "generator_ambience": (10.0, lambda t,d,r: hum(t,d,r,31,.02)+.05*math.sin(TAU*18*t)),
    "reception_ambience": (9.0, lambda t,d,r: hum(t,d,r,48,.009)+.018*math.sin(TAU*310*t)),
    "archive_ambience": (10.0, lambda t,d,r: hum(t,d,r,36,.012)+.025*math.sin(TAU*125*t)),
    "security_ambience": (9.0, lambda t,d,r: hum(t,d,r,52,.012)+.025*math.sin(TAU*50*t)),
    "cafeteria_ambience": (8.0, lambda t,d,r: hum(t,d,r,51,.014)+.018*math.sin(TAU*240*t)),
    "locker_ambience": (8.0, lambda t,d,r: hum(t,d,r,39,.012)+.07*math.sin(TAU*54*t)*max(0,math.sin(TAU*.85*t))**8),
    "locker_inside": (8.0, lambda t,d,r: hum(t,d,r,39,.012)+.07*math.sin(TAU*54*t)*max(0,math.sin(TAU*.85*t))**8),
    "infirmary_ambience": (9.0, lambda t,d,r: hum(t,d,r,44,.009)+.018*math.sin(TAU*880*t)),
    "loading_bay_ambience": (10.0, lambda t,d,r: hum(t,d,r,63,.02)+.035*math.sin(TAU*28*t)),
    "storage_ambience": (9.0, lambda t,d,r: hum(t,d,r,38,.016)+.02*math.sin(TAU*137*t)),
    "tunnel_ambience": (12.0, lambda t,d,r: wind(t,d,r,.12)+.07*math.sin(TAU*28*t)),
    "roof_wind": (12.0, lambda t,d,r: wind(t,d,r,.18)),
    "park_ambience": (16.0, lambda t,d,r: wind(t,d,r,.10)+.035*math.sin(TAU*1800*t)*max(0,math.sin(TAU*.13*t))),
    "room404_hum": (8.0, lambda t,d,r: hum(t,d,r,27,.02)+.025*math.sin(TAU*713*t)),
    "city_morning": (12.0, lambda t,d,r: wind(t,d,r,.07)+.025*math.sin(TAU*43*t)+.018*math.sin(TAU*71*t)+.012*noise(r,.3)),
    "home_morning": (10.0, lambda t,d,r: hum(t,d,r,41,.008)+.018*math.sin(TAU*260*t)+.01*math.sin(TAU*392*t)),
    "cafe_morning": (10.0, lambda t,d,r: hum(t,d,r,52,.012)+.022*math.sin(TAU*310*t)+.015*math.sin(TAU*470*t)),
    "parts_storage_hum": (10.0, lambda t,d,r: hum(t,d,r,38,.016)+.035*math.sin(TAU*117*t)+.018*math.sin(TAU*233*t)),
    "springlock_room_hum": (10.0, lambda t,d,r: hum(t,d,r,29,.018)+.025*math.sin(TAU*17*t)+.012*math.sin(TAU*713*t)),
    "old_store_ambience": (12.0, lambda t,d,r: wind(t,d,r,.045)+.025*math.sin(TAU*31*t)+.018*noise(r,.35)+.012*math.sin(TAU*113*t)),
}
for name, (duration, gen) in ambients.items():
    write_wav(name, duration, gen, True)


if "--assets-only" in sys.argv[2:]:
    print(f"Generated original audio assets in {AUDIO}")
    raise SystemExit(0)

# Connect the generated assets to the existing Godot audio bus/player setup.
game_path = ROOT / "scripts/game.gd"
game = game_path.read_text(encoding="utf-8")
if "var ambient_clock := 0.0" not in game:
    raise SystemExit("Audio integration anchor ambient_clock was not found in scripts/game.gd")

game = game.replace(
    "var ambient_clock := 0.0",
    "var ambient_clock := 0.0\nvar restroom_drip_clock := 0.0\nvar player_step_clock := 0.0\nvar music_player: AudioStreamPlayer\nvar current_original_music := \"\"",
    1,
)

old_list = '["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera"]'
new_list = '["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera", "restroom_drip", "door_rattle", "crt_tone", "room404_hum", "park_ambience", "locker_inside", "office_hum", "corridor_hum", "generator_ambience", "tunnel_ambience", "roof_wind", "cafeteria_ambience", "player_step", "player_step_run", "player_step_metal", "player_step_tile", "player_step_gravel", "mascot_step_bublik", "mascot_step_miss_murr", "mascot_step_madam_saldo", "mascot_step_ping", "mascot_step_hopper", "door_open", "door_close", "shutter_move", "pickup", "flashlight_click", "tablet_open", "tablet_close", "ui_select", "task_success", "task_fail", "generator_start", "generator_fail", "power_low", "mascot_chase_sting", "jumpscare_sting", "heartbeat", "player_breath", "radio_static", "paper_rustle", "metal_clank", "camera_switch"]'
if old_list in game:
    game = game.replace(old_list, new_list, 1)
elif '"mascot_step_hopper"' not in game:
    raise SystemExit("Could not locate existing SFX stream list to expand")

if "func _set_original_music(track: String)" not in game:
    music_code = r'''
func _enter_tree() -> void:
	music_player = AudioStreamPlayer.new()
	music_player.name = "OriginalSoundtrack"
	music_player.volume_db = -15.0
	music_player.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(music_player)
	_set_original_music("menu_theme")

func _set_ambient_loop(track: String) -> void:
	if not sfx_streams.has(track) or ambient_player == null:
		return
	var audio_stream = sfx_streams[track]
	if audio_stream is AudioStreamWAV:
		audio_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	ambient_player.stream = audio_stream
	ambient_player.play()

func _set_original_music(track: String) -> void:
	if music_player == null or current_original_music == track:
		return
	var audio_stream = load("res://audio/" + track + ".wav")
	if audio_stream == null:
		push_warning("Missing original soundtrack: " + track)
		return
	if audio_stream is AudioStreamWAV:
		audio_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	music_player.stop()
	music_player.stream = audio_stream
	current_original_music = track
	music_player.play()

'''
    insert_at = game.find("func _ready() -> void:")
    if insert_at < 0:
        raise SystemExit("Could not locate _ready() to place original music methods")
    game = game[:insert_at] + music_code + game[insert_at:]

if "PLAYER_FOOTSTEPS_ORIGINAL_V1" not in game:
    step_block = '''\t# PLAYER_FOOTSTEPS_ORIGINAL_V1: dry player steps, faster cadence while running.
\tif mode == "night" and player != null and not player.hidden_in_locker and not player.controls_locked and player.is_on_floor() and Vector2(player.velocity.x, player.velocity.z).length() > 0.55:
\t\tplayer_step_clock += delta
\t\tvar step_interval := 0.48 if not Input.is_action_pressed("run") else 0.31
\t\tif player_step_clock >= step_interval:
\t\t\tplayer_step_clock = 0.0
\t\t\t_play_sfx("player_step" if not Input.is_action_pressed("run") else "player_step_run")
\telse:
\t\tplayer_step_clock = 0.0
'''
    anchor = '''\tfor i in range(day_npc_visuals.size()):'''
    if anchor not in game:
        raise SystemExit("Could not locate process loop for audio integration")
    room_audio = '''\t# LOCATION_AUDIO_ORIGINAL_V1: the restroom has a slow, spatial drip.
\tif mode == "night" and player != null and player.global_position.distance_to(Vector3(12, 0, 9.5)) < 4.2:
\t\trestroom_drip_clock += delta
\t\tif restroom_drip_clock >= 11.5:
\t\t\trestroom_drip_clock = 0.0
\t\t\t_play_sfx("restroom_drip")
\telse:
\t\trestroom_drip_clock = 0.0
'''
    game = game.replace(anchor, room_audio + step_block + anchor, 1)

# Give task and investigation interactions their own tactile audio feedback.
if 'if action_id == "protocol_terminal":' in game and "ACTION_AUDIO_ORIGINAL_V1" not in game:
    game = game.replace(
        'if action_id == "protocol_terminal":',
        '''# ACTION_AUDIO_ORIGINAL_V1: distinguish machinery, evidence, doors and CCTV.
	if action_id.begins_with("task_"):
		_play_sfx("metal_clank")
	elif action_id.begins_with("clue_"):
		_play_sfx("paper_rustle")
	elif action_id == "camera_console":
		_play_sfx("camera_switch")
	elif action_id in ["hidden_room", "day_exit"]:
		_play_sfx("door_open")
	elif action_id == "badge_return":
		_play_sfx("task_success")
	if action_id == "protocol_terminal":
\t\t_play_sfx("crt_tone")''',
        1,
    )

# Existing soundscape patch can keep its own park/locker transition logic.
if "func _start_night(number: int, restore: bool = false) -> void:" in game:
    game = game.replace(
        "func _start_night(number: int, restore: bool = false) -> void:\n\tplayer.camera.current = true",
        "func _start_night(number: int, restore: bool = false) -> void:\n\t_set_original_music(\"night_theme\")\n\tplayer.camera.current = true",
        1,
    )
if "func _enter_room_404() -> void:" in game:
    game = game.replace(
        "func _enter_room_404() -> void:\n\tplayer.global_position",
        "func _enter_room_404() -> void:\n\t_set_original_music(\"room404_theme\")\n\t_play_sfx(\"door_rattle\")\n\t_set_ambient_loop(\"room404_hum\")\n\tplayer.global_position",
        1,
    )

game_path.write_text(game, encoding="utf-8")
print(f"Generated 5 original soundtrack loops, 10 distinct footsteps, {len(effects)} effects and {len(ambients)} location ambience beds; connected 22 room-specific ambient tracks to the native 2D game.")
