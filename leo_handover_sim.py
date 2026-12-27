import math
import numpy as np
import matplotlib.pyplot as plt

EARTH_RADIUS_KM = 6371.0
SAT_ALTITUDE_KM = 550.0
FREQ_GHZ = 12.0
SPEED_OF_LIGHT = 299792.458
SAT_VELOCITY_KMS = 7.59
MIN_ELEVATION_DEG = 10.0

EIRP_DBM = 65.0
RX_GAIN_DB = 30.0
NOISE_FLOOR_DBM = -105.0

class Satellite:
    def __init__(self, name, elevation_deg, rising, step):
        self.name = name
        self.elevation_deg = elevation_deg
        self.rising = rising
        self.step = step
        self.slant_range_km = 0.0
        self.fspl_db = 0.0
        self.doppler_khz = 0.0
        self.snr_db = 0.0
        self.status = "LOS"

    def update(self):
        if self.rising:
            self.elevation_deg += self.step
            if self.elevation_deg >= 85.0:
                self.rising = False
        else:
            self.elevation_deg -= self.step
            if self.elevation_deg <= 0.0:
                self.elevation_deg = 0.0
                self.rising = True

        el_rad = math.radians(self.elevation_deg)
        r = EARTH_RADIUS_KM
        h = SAT_ALTITUDE_KM

        self.slant_range_km = math.sqrt((r * math.sin(el_rad)) ** 2 + 2 * r * h + h ** 2) - r * math.sin(el_rad)
        self.fspl_db = 92.45 + 20.0 * math.log10(self.slant_range_km) + 20.0 * math.log10(FREQ_GHZ)
        self.doppler_khz = -(SAT_VELOCITY_KMS * math.cos(el_rad) * (1.0 if self.rising else -1.0)) * (FREQ_GHZ * 1e6) / SPEED_OF_LIGHT
        self.snr_db = (EIRP_DBM - self.fspl_db + RX_GAIN_DB) - NOISE_FLOOR_DBM

        if self.elevation_deg < MIN_ELEVATION_DEG:
            self.status = "LOS"
        elif self.snr_db > 12.0:
            self.status = "LOCKED"
        else:
            self.status = "ACQ"

sats = [
    Satellite("SAT-1", 40.0, True, 1.5),
    Satellite("SAT-2", 5.0, True, 1.8)
]

active_idx = 0
steps = 120

time_hist = []
sat1_el, sat2_el = [], []
active_snr = []
handover_times = []

for t in range(steps):
    sats[0].update()
    sats[1].update()

    other_idx = 1 - active_idx
    if sats[active_idx].elevation_deg < MIN_ELEVATION_DEG and sats[other_idx].elevation_deg >= MIN_ELEVATION_DEG:
        print(f">>> HANDOVER TRIGGERED at t={t}: {sats[active_idx].name} -> {sats[other_idx].name} <<<")
        active_idx = other_idx
        handover_times.append(t)

    act = sats[active_idx]
    bak = sats[other_idx]

    print(
        f"t={t:03d} | ACTIVE:{act.name} | El:{act.elevation_deg:4.1f} | "
        f"Rng:{act.slant_range_km:4.0f}km | Dopp:{act.doppler_khz:+6.1f}kHz | "
        f"SNR:{act.snr_db:4.1f}dB | [{act.status}] | Backup {bak.name} El:{bak.elevation_deg:4.1f}"
    )

    time_hist.append(t)
    sat1_el.append(sats[0].elevation_deg)
    sat2_el.append(sats[1].elevation_deg)
    active_snr.append(act.snr_db)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)

ax1.plot(time_hist, sat1_el, label="SAT-1 Elevation", color="blue")
ax1.plot(time_hist, sat2_el, label="SAT-2 Elevation", color="orange")
ax1.axhline(MIN_ELEVATION_DEG, color="red", linestyle="--", label="10° Handover Threshold")
for ht in handover_times:
    ax1.axvline(ht, color="green", linestyle=":", alpha=0.8)
ax1.set_ylabel("Elevation (deg)")
ax1.set_title("LEO Two-Satellite Pass & Automatic Handover")
ax1.legend(loc="upper right")
ax1.grid(True)

ax2.plot(time_hist, active_snr, label="Active Link SNR (dB)", color="purple")
for ht in handover_times:
    ax2.axvline(ht, color="green", linestyle=":", label="Handover" if ht == handover_times[0] else "")
ax2.set_xlabel("Simulation Step")
ax2.set_ylabel("SNR (dB)")
ax2.legend(loc="lower right")
ax2.grid(True)

plt.tight_layout()
plt.show()