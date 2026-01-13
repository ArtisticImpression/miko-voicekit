"""Generate multiple test audio files with different characteristics."""

import numpy as np
import soundfile as sf
import os

output_dir = 'examples/sample_audio'
os.makedirs(output_dir, exist_ok=True)

print("Generating test audio files...")
print("="*60)

# Sample 1: Single tone (already created, but recreate for consistency)
print("\n1. Creating sample1.wav - Single tone (440Hz)")
sr = 16000
duration = 5
t = np.linspace(0, duration, int(sr * duration))
audio1 = 0.3 * np.sin(2 * np.pi * 440 * t)
audio1 += 0.1 * np.sin(2 * np.pi * 880 * t)
silence = np.zeros(int(sr * 0.5))
audio1 = np.concatenate([silence, audio1, silence])
sf.write(f'{output_dir}/sample1.wav', audio1, sr)
print(f"   ✓ Duration: {len(audio1)/sr:.2f}s, Frequency: 440Hz")

# Sample 2: Higher pitch (simulating different speaker/emotion)
print("\n2. Creating sample2.wav - Higher pitch (660Hz)")
audio2 = 0.3 * np.sin(2 * np.pi * 660 * t)
audio2 += 0.1 * np.sin(2 * np.pi * 1320 * t)
# Add some amplitude variation (simulating emotion)
envelope = 1 + 0.3 * np.sin(2 * np.pi * 2 * t)
audio2 = audio2 * envelope
silence_short = np.zeros(int(sr * 0.3))
audio2 = np.concatenate([silence_short, audio2, silence_short])
sf.write(f'{output_dir}/sample2.wav', audio2, sr)
print(f"   ✓ Duration: {len(audio2)/sr:.2f}s, Frequency: 660Hz (higher pitch)")

# Sample 3: Lower pitch with noise (simulating sad/calm emotion)
print("\n3. Creating sample3.wav - Lower pitch with variation (220Hz)")
audio3 = 0.25 * np.sin(2 * np.pi * 220 * t)
audio3 += 0.08 * np.sin(2 * np.pi * 440 * t)
# Add slight noise
noise = np.random.normal(0, 0.02, len(audio3))
audio3 = audio3 + noise
silence_long = np.zeros(int(sr * 0.8))
audio3 = np.concatenate([silence_long, audio3, silence_long])
sf.write(f'{output_dir}/sample3.wav', audio3, sr)
print(f"   ✓ Duration: {len(audio3)/sr:.2f}s, Frequency: 220Hz (lower pitch)")

# Sample 4: Multiple tones (simulating multiple speakers)
print("\n4. Creating sample4.wav - Multiple alternating tones")
t_short = np.linspace(0, 2, int(sr * 2))
# Speaker 1: 440Hz
speaker1 = 0.3 * np.sin(2 * np.pi * 440 * t_short)
# Speaker 2: 550Hz
speaker2 = 0.3 * np.sin(2 * np.pi * 550 * t_short)
# Alternate between speakers
audio4 = np.concatenate([speaker1, speaker2, speaker1])
silence_med = np.zeros(int(sr * 0.4))
audio4 = np.concatenate([silence_med, audio4, silence_med])
sf.write(f'{output_dir}/sample4.wav', audio4, sr)
print(f"   ✓ Duration: {len(audio4)/sr:.2f}s, Multiple tones (simulating 2 speakers)")

# Sample 5: Rapid frequency changes (simulating excited/happy emotion)
print("\n5. Creating sample5.wav - Varying pitch (excited)")
freq_variation = 440 + 100 * np.sin(2 * np.pi * 3 * t)
phase = np.cumsum(2 * np.pi * freq_variation / sr)
audio5 = 0.35 * np.sin(phase)
# Add energy variation
energy_var = 1 + 0.5 * np.abs(np.sin(2 * np.pi * 4 * t))
audio5 = audio5 * energy_var
silence_tiny = np.zeros(int(sr * 0.2))
audio5 = np.concatenate([silence_tiny, audio5, silence_tiny])
sf.write(f'{output_dir}/sample5.wav', audio5, sr)
print(f"   ✓ Duration: {len(audio5)/sr:.2f}s, Varying pitch (excited)")

# Sample 6: Very short audio
print("\n6. Creating sample6.wav - Very short audio (edge case)")
t_tiny = np.linspace(0, 1, int(sr * 1))
audio6 = 0.3 * np.sin(2 * np.pi * 440 * t_tiny)
sf.write(f'{output_dir}/sample6.wav', audio6, sr)
print(f"   ✓ Duration: {len(audio6)/sr:.2f}s, Short audio test")

print("\n" + "="*60)
print(f"✓ Created 6 test audio files in {output_dir}/")
print("\nFile characteristics:")
print("  sample1.wav - Neutral tone, moderate silence")
print("  sample2.wav - Higher pitch, amplitude variation")
print("  sample3.wav - Lower pitch, with noise")
print("  sample4.wav - Multiple alternating tones")
print("  sample5.wav - Rapid pitch changes")
print("  sample6.wav - Very short duration")
print("\nReady for batch processing!")
