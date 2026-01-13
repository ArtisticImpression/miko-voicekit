"""Test the Python API."""

from miko_voicekit import VoiceKitPipeline
import json

print("="*60)
print("Testing Miko VoiceKit Python API")
print("="*60)

# Create pipeline
pipeline = VoiceKitPipeline()
print("\n✓ Pipeline created successfully")

# Process audio
audio_file = "examples/sample_audio/sample1.wav"
print(f"\nProcessing: {audio_file}")

result = pipeline.process(audio_file)

# Display results
print("\n" + "="*60)
print("RESULTS")
print("="*60)

print(f"\nFile: {result['file_info']['filename']}")
print(f"Original duration: {result['file_info']['original_duration_sec']:.2f}s")
print(f"Processed duration: {result['file_info']['processed_duration_sec']:.2f}s")
print(f"Silence removed: {result['preprocessing']['silence_removed_sec']:.2f}s")

print(f"\nEstimated speakers: {result['analysis']['speaker_count']['estimate']}")
print(f"Speaker confidence: {result['analysis']['speaker_count']['confidence']:.2f}")

if result['analysis']['emotion']:
    print(f"\nDominant emotion: {result['analysis']['emotion']['dominant']}")
    print("Emotion scores:")
    for emotion, score in sorted(result['analysis']['emotion']['scores'].items(), 
                                  key=lambda x: x[1], reverse=True):
        print(f"  {emotion}: {score:.3f}")

print(f"\nProcessing time: {result['metadata']['processing_time_sec']:.2f}s")
print(f"VoiceKit version: {result['metadata']['voicekit_version']}")

print("\n" + "="*60)
print("✓ All tests passed!")
print("="*60)
