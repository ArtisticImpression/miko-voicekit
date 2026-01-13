"""Simple audio playback script."""

import soundfile as sf
import os

print("="*60)
print("🔊 MIKO VOICEKIT - AUDIO DEMO")
print("="*60)

# List available audio files
audio_dir = "examples/sample_audio"
audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

print(f"\nAvailable audio files in {audio_dir}:")
for i, file in enumerate(audio_files, 1):
    audio_path = os.path.join(audio_dir, file)
    info = sf.info(audio_path)
    print(f"  {i}. {file} ({info.duration:.2f}s, {info.samplerate}Hz)")

# Play first file
if audio_files:
    audio_file = os.path.join(audio_dir, audio_files[0])
    print(f"\n▶️  Playing: {audio_files[0]}")
    
    try:
        import sounddevice as sd
        audio, sr = sf.read(audio_file)
        print(f"   Duration: {len(audio)/sr:.2f}s")
        print(f"   Sample rate: {sr}Hz")
        print("\n   Playing...")
        sd.play(audio, sr)
        sd.wait()
        print("   ✓ Playback complete!")
    except ImportError:
        print("\n   ⚠️  sounddevice not installed")
        print("   Install with: pip install sounddevice")
        print(f"\n   File location: {os.path.abspath(audio_file)}")
        print("   You can open it manually in your media player")
    except Exception as e:
        print(f"\n   ✗ Error: {e}")
        print(f"   File location: {os.path.abspath(audio_file)}")

print("\n" + "="*60)
