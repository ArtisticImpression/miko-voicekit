"""
Visual demonstration of Miko VoiceKit processing.
Shows waveforms, spectrograms, and plays audio.
"""

import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf
import json
from miko_voicekit import VoiceKitPipeline
from miko_voicekit.core import load_audio
import os

# Set up matplotlib for better visuals
plt.style.use('seaborn-v0_8-darkgrid')

print("="*70)
print(" "*20 + "MIKO VOICEKIT DEMO")
print("="*70)

# Process an audio file
audio_file = "examples/sample_audio/sample1.wav"
print(f"\n📁 Processing: {audio_file}")

# Load and process
pipeline = VoiceKitPipeline()
result = pipeline.process(audio_file)

# Load audio for visualization
audio, sr = load_audio(audio_file)

# Create visualization
fig, axes = plt.subplots(3, 2, figsize=(15, 10))
fig.suptitle('Miko VoiceKit - Audio Processing Visualization', fontsize=16, fontweight='bold')

# 1. Original Waveform
ax1 = axes[0, 0]
time = np.arange(len(audio)) / sr
ax1.plot(time, audio, color='#2E86AB', linewidth=0.5)
ax1.set_title('Original Audio Waveform', fontweight='bold')
ax1.set_xlabel('Time (seconds)')
ax1.set_ylabel('Amplitude')
ax1.grid(True, alpha=0.3)
ax1.set_xlim([0, max(time)])

# 2. Spectrogram
ax2 = axes[0, 1]
from scipy import signal
f, t, Sxx = signal.spectrogram(audio, sr, nperseg=1024)
im = ax2.pcolormesh(t, f, 10 * np.log10(Sxx + 1e-10), shading='gouraud', cmap='viridis')
ax2.set_title('Spectrogram', fontweight='bold')
ax2.set_xlabel('Time (seconds)')
ax2.set_ylabel('Frequency (Hz)')
ax2.set_ylim([0, 2000])  # Focus on speech range
plt.colorbar(im, ax=ax2, label='Power (dB)')

# 3. Energy over time
ax3 = axes[1, 0]
frame_length = 2048
hop_length = 512
energy = []
for i in range(0, len(audio) - frame_length, hop_length):
    frame = audio[i:i + frame_length]
    energy.append(np.sqrt(np.mean(frame ** 2)))
energy_time = np.arange(len(energy)) * hop_length / sr
ax3.plot(energy_time, energy, color='#A23B72', linewidth=2)
ax3.set_title('Energy (RMS) Over Time', fontweight='bold')
ax3.set_xlabel('Time (seconds)')
ax3.set_ylabel('RMS Energy')
ax3.grid(True, alpha=0.3)
ax3.axhline(y=0.05, color='r', linestyle='--', label='Silence Threshold', alpha=0.5)
ax3.legend()

# 4. Processing Results - Speaker Count
ax4 = axes[1, 1]
speaker_data = result['analysis']['speaker_count']
ax4.bar(['Estimated\nSpeakers'], [speaker_data['estimate']], color='#F18F01', width=0.4)
ax4.set_title('Speaker Count Estimation', fontweight='bold')
ax4.set_ylabel('Number of Speakers')
ax4.set_ylim([0, 5])
ax4.text(0, speaker_data['estimate'] + 0.2, 
         f"{speaker_data['estimate']} speakers\n(confidence: {speaker_data['confidence']:.2f})",
         ha='center', fontweight='bold')
ax4.grid(True, alpha=0.3, axis='y')

# 5. Emotion Scores
ax5 = axes[2, 0]
if result['analysis']['emotion']:
    emotions = result['analysis']['emotion']['scores']
    emotion_names = list(emotions.keys())
    emotion_scores = list(emotions.values())
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']
    bars = ax5.barh(emotion_names, emotion_scores, color=colors[:len(emotion_names)])
    ax5.set_title('Emotion Detection Scores', fontweight='bold')
    ax5.set_xlabel('Confidence Score')
    ax5.set_xlim([0, 1])
    ax5.grid(True, alpha=0.3, axis='x')
    
    # Highlight dominant emotion
    dominant = result['analysis']['emotion']['dominant']
    for i, name in enumerate(emotion_names):
        if name == dominant:
            bars[i].set_edgecolor('gold')
            bars[i].set_linewidth(3)

# 6. Processing Summary
ax6 = axes[2, 1]
ax6.axis('off')
summary_text = f"""
PROCESSING SUMMARY

File: {result['file_info']['filename']}

Duration:
  Original: {result['file_info']['original_duration_sec']:.2f}s
  Processed: {result['file_info']['processed_duration_sec']:.2f}s
  Silence Removed: {result['preprocessing']['silence_removed_sec']:.2f}s

Analysis:
  Speakers: {result['analysis']['speaker_count']['estimate']}
  Confidence: {result['analysis']['speaker_count']['confidence']:.2f}
  Dominant Emotion: {result['analysis']['emotion']['dominant']}

Performance:
  Processing Time: {result['metadata']['processing_time_sec']:.2f}s
  Real-time Factor: {result['metadata']['processing_time_sec'] / result['file_info']['processed_duration_sec']:.2f}x

VoiceKit Version: {result['metadata']['voicekit_version']}
"""
ax6.text(0.1, 0.5, summary_text, fontsize=10, family='monospace',
         verticalalignment='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

plt.tight_layout()

# Save visualization
output_path = 'visualization_demo.png'
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"\n✓ Visualization saved: {output_path}")

# Show plot
plt.show()

# Play audio
print("\n" + "="*70)
print("🔊 AUDIO PLAYBACK")
print("="*70)

try:
    import sounddevice as sd
    print(f"\nPlaying: {audio_file}")
    print(f"Duration: {len(audio)/sr:.2f}s")
    print("\n▶️  Playing audio...")
    sd.play(audio, sr)
    sd.wait()
    print("✓ Playback complete!")
except ImportError:
    print("\n⚠️  sounddevice not installed")
    print("To enable audio playback:")
    print("  pip install sounddevice")
    print("\nAlternatively, open the file manually:")
    print(f"  {os.path.abspath(audio_file)}")

print("\n" + "="*70)
print("Demo Complete!")
print("="*70)
