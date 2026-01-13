"""Test pretrained emotion model (optional - requires transformers)."""

import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("Testing Pretrained Emotion Model")
print("="*60)

# Check if transformers is available
try:
    import transformers
    import torch
    print("\n✓ transformers and torch are installed")
    print(f"  transformers version: {transformers.__version__}")
    print(f"  torch version: {torch.__version__}")
    has_transformers = True
except ImportError as e:
    print("\n✗ transformers or torch not installed")
    print("\nTo install:")
    print("  pip install transformers torch")
    print("\nSkipping pretrained model test...")
    has_transformers = False

if has_transformers:
    from miko_voicekit import VoiceKitPipeline
    
    print("\n" + "="*60)
    print("Testing with Pretrained Model")
    print("="*60)
    
    # Create pipeline with pretrained emotion model
    print("\nInitializing pipeline with pretrained model...")
    print("(This will download ~300MB model on first use)")
    
    pipeline = VoiceKitPipeline({
        'use_pretrained_emotion': True
    })
    
    print("✓ Pipeline created")
    
    # Test with sample audio
    audio_file = "examples/sample_audio/sample1.wav"
    print(f"\nProcessing: {audio_file}")
    
    result = pipeline.process(audio_file)
    
    print("\n" + "="*60)
    print("Pretrained Model Results")
    print("="*60)
    
    if result['analysis']['emotion']:
        print(f"\nDominant emotion: {result['analysis']['emotion']['dominant']}")
        print("\nEmotion scores:")
        for emotion, score in sorted(result['analysis']['emotion']['scores'].items(),
                                      key=lambda x: x[1], reverse=True):
            bar = "█" * int(score * 50)
            print(f"  {emotion:12s}: {score:.3f} {bar}")
    
    print(f"\nProcessing time: {result['metadata']['processing_time_sec']:.2f}s")
    
    print("\n" + "="*60)
    print("✓ Pretrained model test complete!")
    print("="*60)
else:
    print("\n" + "="*60)
    print("Skipped - Install transformers to test")
    print("="*60)
