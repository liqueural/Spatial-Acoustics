"""
Common utilities for 3D RIR simulation demos using pyroomacoustics.
Uses a STARSS23-style 4-microphone tetrahedron array.
"""
import numpy as np
import pyroomacoustics as pra
from scipy.io import wavfile
from scipy import signal as scipy_signal
import os
import json


# ── Room config ──────────────────────────────────────────────────────────────
ROOM_DIM = [6.0, 5.0, 3.0]   # [x, y, z] in meters
FS = 16000                    # sampling rate
MAX_ORDER = 5                 # ISM reflection order
RT60_TGT = 0.3                # target RT60 in seconds (controls absorption)
DURATION = 3.0                # signal duration in seconds
AUDIO_DIR = "output"          # output subdirectory

# ── Microphone array: 4-mic tetrahedron (similar to STARSS23 4-mic) ──────────
# Placed at center of the room, mics spaced ~5cm apart
CENTER = np.array([ROOM_DIM[0] / 2, ROOM_DIM[1] / 2, 1.5])
D = 0.042  # half-edge of tetrahedron in meters (~4.2 cm → ~8.4 cm mic spacing)
MIC_POSITIONS_TETRA = np.array([
    [ D,  D,  D],
    [ D, -D, -D],
    [-D,  D, -D],
    [-D, -D,  D],
]).T  # shape (3, 4)


def make_tetra_mic_array(center=CENTER, d=D):
    """Return a 4-mic tetrahedron MicrophoneArray centered at `center`."""
    offsets = np.array([
        [ d,  d,  d],
        [ d, -d, -d],
        [-d,  d, -d],
        [-d, -d,  d],
    ]).T
    positions = center[:, np.newaxis] + offsets  # (3, 4)
    return pra.MicrophoneArray(positions, FS)


def make_room():
    """Create a ShoeBox room with sensible absorption so RT60 ≈ RT60_TGT."""
    # Sabine: RT60 = 0.161 * V / (A * S)  → choose absorption accordingly
    # Use a single material with average absorption
    V = ROOM_DIM[0] * ROOM_DIM[1] * ROOM_DIM[2]
    S = 2 * (ROOM_DIM[0]*ROOM_DIM[1] + ROOM_DIM[0]*ROOM_DIM[2] + ROOM_DIM[1]*ROOM_DIM[2])

    # Target absorption coefficient from Sabine: α = 0.161 * V / (RT60_tgt * S)
    absorption = max(0.1, min(0.9, 0.161 * V / (RT60_TGT * S)))

    mat = pra.Material(energy_absorption=absorption, scattering=0.1)

    room = pra.ShoeBox(
        ROOM_DIM,
        fs=FS,
        max_order=MAX_ORDER,
        materials=mat,
        air_absorption=True,
    )
    # Add tetra microphone array at room center
    mic_array = make_tetra_mic_array()
    room.add_microphone_array(mic_array)
    return room


# ── Synthetic source signals ─────────────────────────────────────────────────

def _rms_normalize(sig, target_rms=0.3):
    """Peak-normalize a signal to target_rms."""
    rms = np.sqrt(np.mean(sig ** 2))
    if rms > 1e-12:
        sig = sig / rms * target_rms
    return sig


def generate_speech_signal(fs=FS, duration=DURATION):
    """
    Synthetic speech-like signal: band-pass filtered noise (300–3400 Hz)
    modulated by a slow envelope to mimic speech rhythm.
    """
    n_samples = int(fs * duration)
    np.random.seed(42)

    # Broadband noise
    noise = np.random.randn(n_samples)

    # Band-pass 300–3400 Hz (speech range)
    sos = scipy_signal.butter(4, [300, 3400], btype='band', fs=fs, output='sos')
    filtered = scipy_signal.sosfilt(sos, noise)

    # Slow amplitude modulation to mimic syllables (~3–5 Hz)
    t = np.arange(n_samples) / fs
    envelope = 0.5 + 0.5 * np.sin(2 * np.pi * 4 * t + np.random.uniform(0, np.pi))
    envelope *= (np.random.rand(n_samples) > 0.4).astype(float)  # gaps

    signal = filtered * envelope
    return _rms_normalize(signal)


def generate_keyboard_signal(fs=FS, duration=DURATION):
    """
    Synthetic keyboard typing: short broadband impulses at irregular intervals
    (~5–8 keystrokes per second).
    """
    n_samples = int(fs * duration)
    np.random.seed(123)

    signal = np.zeros(n_samples)
    # Generate ~6 clicks/sec
    n_clicks = int(duration * 6)
    click_times = np.sort(np.random.uniform(0.05, duration - 0.05, n_clicks))

    click_len = int(0.005 * fs)  # 5 ms click
    t_click = np.arange(click_len) / fs
    for ct in click_times:
        idx = int(ct * fs)
        # High-frequency click with exponential decay
        click = np.sin(2 * np.pi * 2000 * t_click) * np.exp(-t_click / 0.001)
        click *= np.random.uniform(0.5, 1.0)
        end = min(idx + click_len, n_samples)
        signal[idx:end] += click[:end - idx]

    return _rms_normalize(signal)


def generate_footsteps_signal(fs=FS, duration=DURATION):
    """
    Synthetic footsteps: low-frequency thuds at ~1.5 Hz (walking pace).
    """
    n_samples = int(fs * duration)
    np.random.seed(456)

    signal = np.zeros(n_samples)
    # ~1.5 steps per second
    step_interval = 1.0 / 1.5
    step_times = np.arange(0.1, duration - 0.1, step_interval)

    step_len = int(0.04 * fs)  # 40 ms thud
    t_step = np.arange(step_len) / fs
    for i, st in enumerate(step_times):
        idx = int(st * fs)
        # Low-frequency thud
        freq = np.random.uniform(80, 150)
        thud = np.sin(2 * np.pi * freq * t_step) * np.exp(-t_step / 0.015)
        thud *= 0.7 + 0.3 * (i % 2)  # alternate feet
        end = min(idx + step_len, n_samples)
        signal[idx:end] += thud[:end - idx]

    # Low-pass filter
    sos = scipy_signal.butter(4, 200, btype='low', fs=fs, output='sos')
    signal = scipy_signal.sosfilt(sos, signal)
    return _rms_normalize(signal)


def generate_silence_signal(fs=FS, duration=DURATION):
    """Short silence / ambient signal."""
    n_samples = int(fs * duration)
    np.random.seed(789)
    return np.random.randn(n_samples) * 0.001


SIGNAL_GENERATORS = {
    "speech": generate_speech_signal,
    "keyboard": generate_keyboard_signal,
    "footsteps": generate_footsteps_signal,
}


# ── 3D Visualization ──────────────────────────────────────────────────────────

# Color / marker scheme for source types
SOURCE_STYLE = {
    "speech":    {"color": "#E74C3C", "marker": "o", "label_cn": "谈话声 (speech)"},
    "keyboard":  {"color": "#3498DB", "marker": "s", "label_cn": "键盘敲击声 (keyboard)"},
    "footsteps": {"color": "#2ECC71", "marker": "^", "label_cn": "脚步声 (footsteps)"},
}

# Extra markers for same-type second/third source
ALT_MARKERS = ["D", "P", "*", "h", "X"]


def _plot_room_wireframe(ax, dim):
    """Draw the shoebox room as a wireframe."""
    x, y, z = [0, dim[0]], [0, dim[1]], [0, dim[2]]
    corners = np.array([
        [x[0], y[0], z[0]], [x[1], y[0], z[0]], [x[1], y[1], z[0]], [x[0], y[1], z[0]],
        [x[0], y[0], z[1]], [x[1], y[0], z[1]], [x[1], y[1], z[1]], [x[0], y[1], z[1]],
    ])
    edges = [
        (0,1),(1,2),(2,3),(3,0),  # bottom
        (4,5),(5,6),(6,7),(7,4),  # top
        (0,4),(1,5),(2,6),(3,7),  # verticals
    ]
    for e in edges:
        ax.plot3D(*zip(corners[e[0]], corners[e[1]]), color='gray', linewidth=0.8, alpha=0.6)


def plot_scene(room, source_configs, demo_name, output_dir):
    """
    Generate a 3D visualization of the room, microphone array, sound sources,
    and direct ray paths.  Also plots RIRs in a separate figure.
    """
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from mpl_toolkits.mplot3d import Axes3D

    # Use Chinese-capable font
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    # ── Figure 1: 3D room overview ─────────────────────────────────────────
    fig = plt.figure(figsize=(13, 5.5))

    # Left: 3D scene
    ax3d = fig.add_subplot(1, 2, 1, projection='3d')
    _plot_room_wireframe(ax3d, ROOM_DIM)

    # Draw microphones
    mic_R = room.mic_array.R  # (3, n_mics)
    ax3d.scatter(mic_R[0], mic_R[1], mic_R[2],
                 c='black', marker='x', s=80, linewidths=2, label='麦克风 (4-Mic Array)')
    for i in range(mic_R.shape[1]):
        ax3d.text(mic_R[0, i], mic_R[1, i], mic_R[2, i] + 0.12,
                  f'Mic{i+1}', fontsize=8, color='black', ha='center')

    # Draw sources
    legend_entries = []
    type_counters = {}
    for i, cfg in enumerate(source_configs):
        stype = cfg["type"]
        pos = cfg["position"]
        style = SOURCE_STYLE[stype]

        # Track same-type count for alt markers
        cnt = type_counters.get(stype, 0)
        type_counters[stype] = cnt + 1
        marker = style["marker"] if cnt == 0 else ALT_MARKERS[min(cnt - 1, len(ALT_MARKERS) - 1)]

        label = f'S{i+1}: {style["label_cn"]}'
        ax3d.scatter(*pos, c=style["color"], marker=marker, s=120,
                     edgecolors='black', linewidths=0.5, label=label, zorder=5)

        # Draw direct-path lines from this source to all mics (faded)
        for m in range(mic_R.shape[1]):
            ax3d.plot3D([pos[0], mic_R[0, m]],
                        [pos[1], mic_R[1, m]],
                        [pos[2], mic_R[2, m]],
                        color=style["color"], linewidth=0.4, alpha=0.25, linestyle='dotted')

        # Build legend entry (deduplicate by type)
        key = style["label_cn"]
        if key not in legend_entries:
            legend_entries.append(key)

    ax3d.set_xlabel('X (m)')
    ax3d.set_ylabel('Y (m)')
    ax3d.set_zlabel('Z (m)')
    ax3d.set_title(f'{demo_name} — 3D 空间声源与麦克风布局', fontsize=11)
    ax3d.set_xlim(0, ROOM_DIM[0])
    ax3d.set_ylim(0, ROOM_DIM[1])
    ax3d.set_zlim(0, ROOM_DIM[2])
    ax3d.view_init(elev=22, azim=-55)
    ax3d.legend(loc='upper left', fontsize=7, markerscale=0.7).get_frame().set_alpha(0.85)

    # Right: legend panel + info
    ax_info = fig.add_subplot(1, 2, 2)
    ax_info.axis('off')
    info_lines = [
        f"Demo: {demo_name}",
        f"房间尺寸: {ROOM_DIM[0]} × {ROOM_DIM[1]} × {ROOM_DIM[2]} m",
        f"麦克风阵列: 4-Mic 正四面体, 中心 ({CENTER[0]}, {CENTER[1]}, {CENTER[2]})",
        "",
        "━━ 声源图例 ━━",
    ]
    for stype, style in SOURCE_STYLE.items():
        info_lines.append(f"  ● {style['label_cn']}  —  {style['color']}")

    info_lines += [
        "",
        "━━ 声源详情 ━━",
    ]
    for i, cfg in enumerate(source_configs):
        pos = cfg["position"]
        stype = cfg["type"]
        style = SOURCE_STYLE[stype]
        info_lines.append(f"  S{i+1} [{style['label_cn']}]: ({pos[0]}, {pos[1]}, {pos[2]})")

    # Distances
    positions = [np.array(c["position"]) for c in source_configs]
    if len(positions) > 1:
        info_lines.append("")
        info_lines.append("━━ 声源间距 ━━")
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                d = np.linalg.norm(positions[i] - positions[j])
                info_lines.append(f"  S{i+1} <-> S{j+1}: {d:.2f} m")

    info_text = "\n".join(info_lines)
    ax_info.text(0.05, 0.95, info_text, transform=ax_info.transAxes,
                 fontsize=9, verticalalignment='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

    fig.tight_layout()
    fig.savefig(os.path.join(output_dir, f"{demo_name}_3d_scene.png"), dpi=150,
                bbox_inches='tight', facecolor='white')
    plt.close(fig)

    # ── Figure 2: RIR plots ────────────────────────────────────────────
    n_sources = len(room.sources)
    n_mics = mic_R.shape[1]
    fig_rir, axes = plt.subplots(n_sources, n_mics, figsize=(2.8 * n_mics, 2.2 * n_sources),
                                  squeeze=False)
    fig_rir.suptitle(f'{demo_name} — 房间脉冲响应 (RIR)', fontsize=13, y=1.01)

    t_max = 0.08  # show first 80 ms (direct path + early reflections)
    for si in range(n_sources):
        for mi in range(n_mics):
            ax = axes[si][mi]
            rir = room.rir[mi][si]
            t = np.arange(len(rir)) / FS
            mask = t <= t_max
            ax.plot(t[mask] * 1000, rir[mask], linewidth=0.5,
                    color=SOURCE_STYLE[source_configs[si]["type"]]["color"])
            ax.set_xlabel('ms' if si == n_sources - 1 else '')
            ax.set_ylabel('' if mi == 0 else '')
            if si == 0:
                ax.set_title(f'Mic{mi+1}', fontsize=9)
            if mi == 0:
                ax.set_ylabel(f'S{si+1}', fontsize=9, rotation=0, labelpad=15)
            ax.tick_params(labelsize=7)
            ax.grid(True, alpha=0.3)

    fig_rir.tight_layout()
    fig_rir.savefig(os.path.join(output_dir, f"{demo_name}_rirs.png"), dpi=150,
                    bbox_inches='tight', facecolor='white')
    plt.close(fig_rir)

    print(f"  Plots saved: 3D scene + RIR figure")


# ── Demo runner ──────────────────────────────────────────────────────────────

def run_demo(demo_name, source_configs, output_dir=None):
    """
    Run a single RIR simulation demo.

    Parameters
    ----------
    demo_name : str
        Name of the demo (e.g. "demo1").
    source_configs : list of dict
        Each dict has:
            - "type": "speech" | "keyboard" | "footsteps"
            - "position": [x, y, z] in meters
    output_dir : str or None
        Where to save outputs. Defaults to <demo_name>/output/.
    """
    if output_dir is None:
        # Resolve relative to the calling script, not CWD
        import inspect
        caller_frame = inspect.currentframe().f_back
        caller_file = caller_frame.f_globals.get('__file__', None)
        if caller_file:
            script_dir = os.path.dirname(os.path.abspath(caller_file))
            output_dir = os.path.join(script_dir, AUDIO_DIR)
        else:
            output_dir = AUDIO_DIR
    os.makedirs(output_dir, exist_ok=True)

    # Validate minimum distance between sources
    positions = [np.array(c["position"]) for c in source_configs]
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            dist = np.linalg.norm(positions[i] - positions[j])
            if dist < 2.0:
                print(f"  WARNING: sources {i} and {j} are {dist:.2f}m apart (< 2m minimum)")

    # Create room
    room = make_room()

    # Add sources with signals
    source_info = []
    for i, cfg in enumerate(source_configs):
        gen = SIGNAL_GENERATORS[cfg["type"]]
        signal = gen(FS, DURATION)
        room.add_source(cfg["position"], signal=signal)
        source_info.append({
            "id": f"S{i+1}",
            "type": cfg["type"],
            "position": list(cfg["position"]),
        })

    # Run simulation (ISM)
    print(f"  Simulating {demo_name} ({len(source_configs)} source(s))...")
    room.simulate()

    # Generate 3D visualization + RIR plots
    print(f"  Generating 3D visualization...")
    plot_scene(room, source_configs, demo_name, output_dir)

    # Extract signals: shape (n_mics, n_samples)
    mic_signals = room.mic_array.signals

    # Save individual microphone channels
    for mic_idx in range(mic_signals.shape[0]):
        wav_path = os.path.join(output_dir, f"{demo_name}_mic{mic_idx+1}.wav")
        wavfile.write(wav_path, FS, mic_signals[mic_idx, :])

    # Save a stereo mixdown (mics 1+2 → left, mics 3+4 → right)
    stereo_left = mic_signals[0, :] + mic_signals[1, :]
    stereo_right = mic_signals[2, :] + mic_signals[3, :]
    stereo = np.column_stack([stereo_left, stereo_right])
    # Normalize stereo
    stereo_max = np.max(np.abs(stereo))
    if stereo_max > 0:
        stereo = stereo / stereo_max * 0.95
    stereo_path = os.path.join(output_dir, f"{demo_name}_stereo.wav")
    wavfile.write(stereo_path, FS, stereo.astype(np.float32))

    # Save spatial mix (4-channel interleaved)
    spatial = mic_signals.T  # (n_samples, 4)
    spatial_max = np.max(np.abs(spatial))
    if spatial_max > 0:
        spatial = spatial / spatial_max * 0.95
    spatial_path = os.path.join(output_dir, f"{demo_name}_4ch.wav")
    wavfile.write(spatial_path, FS, spatial.astype(np.float32))

    # Save metadata
    meta = {
        "demo_name": demo_name,
        "room_dim": ROOM_DIM,
        "fs": FS,
        "max_order": MAX_ORDER,
        "rt60_target": RT60_TGT,
        "duration": DURATION,
        "mic_positions": (CENTER[:, np.newaxis] + np.array([
            [ D,  D,  D],
            [ D, -D, -D],
            [-D,  D, -D],
            [-D, -D,  D],
        ]).T).T.tolist(),
        "sources": source_info,
        "source_distances": {
            f"{i}-{j}": round(np.linalg.norm(positions[i] - positions[j]), 3)
            for i in range(len(positions))
            for j in range(i + 1, len(positions))
        },
    }
    meta_path = os.path.join(output_dir, f"{demo_name}_metadata.json")
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"  Done → {output_dir}")
    print(f"    Files: 4× mono mic channels, stereo mix, 4ch spatial, metadata.json")
    return mic_signals, meta
