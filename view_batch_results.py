"""
Interactive demo - Process and visualize batch results.
"""

import json
import os
from pathlib import Path

print("="*70)
print(" "*15 + "MIKO VOICEKIT - BATCH RESULTS VIEWER")
print("="*70)

# Load batch summary
batch_file = "batch_results/batch_summary.json"

if os.path.exists(batch_file):
    with open(batch_file, 'r') as f:
        batch_data = json.load(f)
    
    print(f"\n📊 Batch Processing Summary")
    print("-"*70)
    print(f"Total files processed: {batch_data['summary']['total_files']}")
    print(f"Total duration: {batch_data['summary']['total_duration_sec']:.2f}s")
    print(f"Timestamp: {batch_data['summary']['timestamp']}")
    
    print("\n" + "="*70)
    print("Individual File Results")
    print("="*70)
    
    # Analyze results
    for i, result in enumerate(batch_data['batch_results'], 1):
        print(f"\n{i}. {result['file_info']['filename']}")
        print(f"   {'─'*66}")
        print(f"   Duration: {result['file_info']['original_duration_sec']:.2f}s → "
              f"{result['file_info']['processed_duration_sec']:.2f}s")
        print(f"   Silence removed: {result['preprocessing']['silence_removed_sec']:.2f}s")
        print(f"   Speakers: {result['analysis']['speaker_count']['estimate']} "
              f"(confidence: {result['analysis']['speaker_count']['confidence']:.2f})")
        
        if result['analysis']['emotion']:
            emotion = result['analysis']['emotion']
            print(f"   Emotion: {emotion['dominant']} ({emotion['scores'][emotion['dominant']]:.3f})")
            
            # Show top 3 emotions
            sorted_emotions = sorted(emotion['scores'].items(), 
                                    key=lambda x: x[1], reverse=True)[:3]
            print(f"   Top emotions: ", end="")
            print(", ".join([f"{e[0]}({e[1]:.2f})" for e in sorted_emotions]))
        
        print(f"   Processing time: {result['metadata']['processing_time_sec']:.2f}s")
    
    # Statistics
    print("\n" + "="*70)
    print("Statistics Across All Files")
    print("="*70)
    
    # Speaker count distribution
    speaker_counts = [r['analysis']['speaker_count']['estimate'] 
                     for r in batch_data['batch_results']]
    print(f"\nSpeaker Count Distribution:")
    for count in set(speaker_counts):
        num_files = speaker_counts.count(count)
        bar = "█" * (num_files * 5)
        print(f"  {count} speaker(s): {num_files} files {bar}")
    
    # Emotion distribution
    emotions = [r['analysis']['emotion']['dominant'] 
               for r in batch_data['batch_results'] 
               if r['analysis']['emotion']]
    
    if emotions:
        print(f"\nDominant Emotion Distribution:")
        for emotion in set(emotions):
            count = emotions.count(emotion)
            percentage = (count / len(emotions)) * 100
            bar = "█" * int(percentage / 5)
            print(f"  {emotion:12s}: {count} files ({percentage:5.1f}%) {bar}")
    
    # Processing performance
    processing_times = [r['metadata']['processing_time_sec'] 
                       for r in batch_data['batch_results']]
    avg_time = sum(processing_times) / len(processing_times)
    
    print(f"\nProcessing Performance:")
    print(f"  Average time: {avg_time:.2f}s per file")
    print(f"  Total time: {sum(processing_times):.2f}s")
    print(f"  Throughput: {60/avg_time:.1f} files/minute")
    
else:
    print(f"\n✗ Batch results not found: {batch_file}")
    print("Run batch processing first:")
    print("  python -m miko_voicekit.cli.main batch examples/sample_audio --output-dir batch_results")

print("\n" + "="*70)
print("Demo Complete!")
print("="*70)
