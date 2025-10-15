"""
ローカルの音声ファイルを処理するスクリプト
"""
import os
import sys
import wave
import contextlib
from pathlib import Path
from typing import Optional, Dict, Any

def get_audio_duration(audio_path: str) -> float:
    """
    音声ファイルの長さ（秒）を取得
    
    Args:
        audio_path: 音声ファイルのパス
        
    Returns:
        float: 音声の長さ（秒）
    """
    try:
        with contextlib.closing(wave.open(audio_path, 'r')) as f:
            frames = f.getnframes()
            rate = f.getframerate()
            duration = frames / float(rate)
        return duration
    except Exception as e:
        print(f"   ⚠️ 音声の長さを取得できませんでした: {e}")
        return 0.0

def process_local_audio_file(audio_file_path: str):
    """
    ローカルの音声ファイルを処理して議事録を生成
    
    Args:
        audio_file_path: ローカルの音声ファイルのパス
    """
    try:
        print("=" * 70)
        print("Google Meet Recording to Minutes - Local File Processing")
        print("=" * 70)
        print(f"Processing file: {audio_file_path}")
        
        audio_path = Path(audio_file_path)
        if not audio_path.exists():
            print(f"❌ File not found: {audio_file_path}")
            return False
        
        file_name = audio_path.stem
        file_size_mb = audio_path.stat().st_size / 1024 / 1024
        
        # 音声の長さを取得
        audio_duration = get_audio_duration(str(audio_path))
        
        print(f"   File: {audio_path.name}")
        print(f"   Size: {file_size_mb:.2f} MB")
        print(f"   Duration: {audio_duration:.1f} seconds")
        
        # 1. Google Speech-to-Text APIで文字起こし
        print("\n1. Transcribing with Google Speech-to-Text API...")
        from src.audio.speech_to_text_transcriber import SpeechToTextTranscriber
        
        transcriber = SpeechToTextTranscriber()
        
        if audio_duration >= 60:  # 60秒以上は長時間処理
            print("   Using long audio processing (GCS + LongRunningRecognize)...")
            print(f"   Estimated processing time: {audio_duration/60:.1f} minutes")
            print("   Please wait...")
            try:
                transcript_result = transcriber.transcribe_long_audio(str(audio_path))
                print("   ✅ Long audio processing completed!")
            except Exception as e:
                print(f"   ❌ Long audio processing failed: {e}")
                print("   Cannot fallback to short processing for audio > 1 minute")
                print("   Please check GCS configuration and try again")
                return False
        else:
            print("   Using short audio processing (synchronous)...")
            transcript_result = transcriber.transcribe(str(audio_path))
        
        if not transcript_result:
            print("   ❌ Transcription failed: No result returned")
            return False
        
        if not transcript_result.full_text:
            print("   ❌ Transcription failed: Empty transcript")
            print(f"   Result object: {transcript_result}")
            return False
        
        transcript_text = transcript_result.full_text
        print(f"   ✅ Transcription completed")
        print(f"   Transcript length: {len(transcript_text)} characters")
        
        # 2. 要約生成
        print("\n2. Generating meeting summary...")
        from src.processing.summarizer import LLMSummarizer
        
        summarizer = LLMSummarizer()
        
        # 文字起こし結果を要約
        from src.processing.post_processor import TranscriptPostProcessor
        
        post_processor = TranscriptPostProcessor()
        processed_transcript = post_processor.process_transcript(transcript_result)
        
        summary_result = summarizer.summarize(processed_transcript)
        
        if not summary_result:
            print("   ❌ Summary generation failed")
            return False
        
        print("   ✅ Summary generated successfully")
        
        # 3. Google Docs作成
        print("\n3. Creating Google Docs...")
        from src.docs.generator import DocsGenerator
        
        docs_generator = DocsGenerator(use_oauth=True)  # OAuth認証を使用
        
        # 議事録を作成
        doc_result = docs_generator.create_new_document(summary_result)
        
        if not doc_result:
            print("   ❌ Google Docs creation failed")
            return False
        
        # 文書URLを取得
        document_url = docs_generator.get_document_url(doc_result)
        
        print("   ✅ Google Docs created successfully")
        
        # 4. JSONファイルも保存（バックアップ用）
        print("\n4. Saving backup files...")
        
        # 出力ディレクトリを作成
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        # 議事録をJSONファイルとして保存
        summary_file = output_dir / f"{file_name}_meeting_summary.json"
        summarizer.save_summary(summary_result, str(summary_file))
        
        # 文字起こし結果も保存
        transcript_file = output_dir / f"{file_name}_transcript.json"
        with open(transcript_file, 'w', encoding='utf-8') as f:
            import json
            json.dump({
                'transcript': transcript_text,
                'segments': [{'start': s.start, 'end': s.end, 'text': s.text} for s in transcript_result.segments] if hasattr(transcript_result, 'segments') else []
            }, f, ensure_ascii=False, indent=2)
        
        print("   ✅ Backup files saved successfully")
        
        # 5. 結果表示
        print("\n" + "=" * 70)
        print("SUCCESS! Meeting Minutes Generated!")
        print("=" * 70)
        print(f"\n📄 Google Docs URL: {document_url}")
        print(f"📝 File Name: {file_name}")
        print(f"📊 Transcript Length: {len(transcript_text)} characters")
        print(f"📋 Summary: {summary_result.title}")
        print(f"💾 Backup Files: {summary_file}, {transcript_file}")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\nError in processing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Process local audio file')
    parser.add_argument('--file-path', required=True, help='Path to local audio file')
    
    args = parser.parse_args()
    
    success = process_local_audio_file(args.file_path)
    sys.exit(0 if success else 1)
