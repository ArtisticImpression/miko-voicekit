"""Performance profiling and optimization test."""

import time
import numpy as np
from miko_voicekit import VoiceKitPipeline
from miko_voicekit.core import load_audio, resample_audio, trim_silence, suppress_noise
from miko_voicekit.analysis import estimate_speaker_count, estimate_emotion

print("="*60)
print("Performance Profiling")
print("="*60)

audio_file = "examples/sample_audio/sample1.wav"

# Profile individual components
print("\nProfiling individual components:")
print("-"*60)

# 1. Audio Loading
start = time.time()
audio, sr = load_audio(audio_file)
load_time = time.time() - start
print(f"1. Audio Loading:        {load_time:.4f}s")

# 2. Resampling (if needed)
start = time.time()
if sr != 16000:
    audio_resampled = resample_audio(audio, sr, 16000)
else:
    audio_resampled = audio
resample_time = time.time() - start
print(f"2. Resampling:           {resample_time:.4f}s")

# 3. Silence Trimming
start = time.time()
audio_trimmed, trim_meta = trim_silence(audio_resampled, 16000)
trim_time = time.time() - start
print(f"3. Silence Trimming:     {trim_time:.4f}s")

# 4. Noise Suppression
start = time.time()
audio_clean = suppress_noise(audio_trimmed, 16000)
noise_time = time.time() - start
print(f"4. Noise Suppression:    {noise_time:.4f}s")

# 5. Speaker Counting
start = time.time()
speaker_result = estimate_speaker_count(audio_clean, 16000)
speaker_time = time.time() - start
print(f"5. Speaker Counting:     {speaker_time:.4f}s")

# 6. Emotion Detection (simple)
start = time.time()
emotion_result = estimate_emotion(audio_clean, 16000, use_pretrained=False)
emotion_time = time.time() - start
print(f"6. Emotion Detection:    {emotion_time:.4f}s")

# Total component time
total_component_time = (load_time + resample_time + trim_time + 
                        noise_time + speaker_time + emotion_time)

print("-"*60)
print(f"Total Component Time:    {total_component_time:.4f}s")

# Profile full pipeline
print("\n" + "="*60)
print("Full Pipeline Performance")
print("="*60)

pipeline = VoiceKitPipeline()

# Warm-up run (to load libraries)
print("\nWarm-up run (loading libraries)...")
_ = pipeline.process(audio_file)

# Actual timed runs
num_runs = 3
times = []

print(f"\nRunning {num_runs} iterations...")
for i in range(num_runs):
    start = time.time()
    result = pipeline.process(audio_file)
    elapsed = time.time() - start
    times.append(elapsed)
    print(f"  Run {i+1}: {elapsed:.4f}s")

avg_time = np.mean(times)
std_time = np.std(times)

print("\n" + "="*60)
print("Performance Summary")
print("="*60)
print(f"\nAverage processing time: {avg_time:.4f}s ± {std_time:.4f}s")
print(f"Audio duration:          {result['file_info']['processed_duration_sec']:.2f}s")
print(f"Real-time factor:        {avg_time / result['file_info']['processed_duration_sec']:.2f}x")

# Breakdown
print("\nTime breakdown:")
total = avg_time
print(f"  Audio I/O:           {load_time/total*100:5.1f}%")
print(f"  Preprocessing:       {(trim_time + noise_time)/total*100:5.1f}%")
print(f"  Speaker Analysis:    {speaker_time/total*100:5.1f}%")
print(f"  Emotion Analysis:    {emotion_time/total*100:5.1f}%")

# Optimization suggestions
print("\n" + "="*60)
print("Optimization Opportunities")
print("="*60)

if speaker_time > 5:
    print("\n⚠️  Speaker counting is slow (>5s)")
    print("   Suggestions:")
    print("   - Reduce max_speakers parameter")
    print("   - Use fewer MFCC coefficients")
    print("   - Consider caching for repeated files")

if emotion_time > 5:
    print("\n⚠️  Emotion detection is slow (>5s)")
    print("   Suggestions:")
    print("   - Disable if not needed")
    print("   - Use pretrained model (may be faster after loading)")

if avg_time / result['file_info']['processed_duration_sec'] > 2:
    print("\n⚠️  Processing is slower than 2x real-time")
    print("   Suggestions:")
    print("   - Profile with cProfile for detailed analysis")
    print("   - Consider parallel processing for batch jobs")
else:
    print("\n✓ Performance is acceptable for most use cases")

print("\n" + "="*60)
print("Profiling Complete")
print("="*60)
