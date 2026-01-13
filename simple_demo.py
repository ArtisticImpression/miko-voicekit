"""
Simple audio demo - Play audio and show basic info.
No heavy dependencies required.
"""

import os
import json

print("="*70)
print(" "*20 + "MIKO VOICEKIT DEMO")
print("="*70)

# Try to import soundfile
try:
    import soundfile as sf
    has_soundfile = True
except ImportError:
    has_soundfile = False
    print("\n⚠️  soundfile not installed")
    print("Install with: pip install soundfile")

# Show available audio files
audio_dir = "examples/sample_audio"
print(f"\n📁 Audio files in {audio_dir}:")
print("-"*70)

audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

for i, file in enumerate(audio_files, 1):
    audio_path = os.path.join(audio_dir, file)
    
    if has_soundfile:
        info = sf.info(audio_path)
        print(f"{i}. {file:20s} - {info.duration:5.2f}s, {info.samplerate}Hz, {info.channels}ch")
    else:
        size_mb = os.path.getsize(audio_path) / (1024 * 1024)
        print(f"{i}. {file:20s} - {size_mb:.2f}MB")

# Show processing results
print("\n" + "="*70)
print("📊 PROCESSING RESULTS")
print("="*70)

results_dir = "batch_results"
if os.path.exists(results_dir):
    result_files = [f for f in os.listdir(results_dir) if f.endswith('_result.json')]
    
    for result_file in sorted(result_files)[:3]:  # Show first 3
        result_path = os.path.join(results_dir, result_file)
        
        with open(result_path, 'r') as f:
            result = json.load(f)
        
        print(f"\n{result['file_info']['filename']}")
        print(f"  Duration: {result['file_info']['original_duration_sec']:.2f}s → "
              f"{result['file_info']['processed_duration_sec']:.2f}s")
        print(f"  Speakers: {result['analysis']['speaker_count']['estimate']} "
              f"(confidence: {result['analysis']['speaker_count']['confidence']:.2f})")
        
        if result['analysis']['emotion']:
            emotion = result['analysis']['emotion']
            print(f"  Emotion: {emotion['dominant']} ({emotion['scores'][emotion['dominant']]:.3f})")

# Try to play audio
print("\n" + "="*70)
print("🔊 AUDIO PLAYBACK")
print("="*70)

if has_soundfile and audio_files:
    audio_file = os.path.join(audio_dir, audio_files[0])
    
    try:
        import sounddevice as sd
        audio, sr = sf.read(audio_file)
        
        print(f"\n▶️  Playing: {audio_files[0]}")
        print(f"   Duration: {len(audio)/sr:.2f}s")
        print(f"   Sample rate: {sr}Hz")
        print("\n   🎵 Playing audio...")
        
        sd.play(audio, sr)
        sd.wait()
        
        print("   ✓ Playback complete!")
        
    except ImportError:
        print(f"\n⚠️  sounddevice not installed")
        print("Install with: pip install sounddevice")
        print(f"\nYou can play the file manually:")
        print(f"  {os.path.abspath(audio_file)}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print(f"File location: {os.path.abspath(audio_file)}")
else:
    print("\n⚠️  Cannot play audio - soundfile not available")

print("\n" + "="*70)
print("Demo Complete!")
print("="*70)
