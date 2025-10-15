#!/usr/bin/env python3
"""
Google Meet to Google Docs セットアップスクリプト
"""

import os
import shutil
from pathlib import Path

def create_directories():
    """必要なディレクトリを作成"""
    directories = ["temp", "output", "secrets", "logs"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def create_env_file():
    """環境変数ファイルのテンプレートをコピー"""
    if not Path(".env").exists():
        if Path("env.template").exists():
            shutil.copy("env.template", ".env")
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file with your actual values")
        else:
            print("❌ env.template not found")
    else:
        print("✅ .env file already exists")

def check_requirements():
    """必要なファイルの存在確認"""
    required_files = [
        "requirements.txt",
        "env.template",
        "README.md",
        ".gitignore"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {', '.join(missing_files)}")
        return False
    else:
        print("✅ All required files present")
        return True

def main():
    """メインセットアップ処理"""
    print("🚀 Google Meet to Google Docs Setup")
    print("=" * 50)
    
    # ディレクトリ作成
    create_directories()
    
    # 環境変数ファイル作成
    create_env_file()
    
    # 必要ファイル確認
    if check_requirements():
        print("\n✅ Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file with your actual configuration values")
        print("2. Place your service account key in secrets/service_account_key.json")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Test with: python process_local_audio.py --file-path 'path/to/audio.wav'")
    else:
        print("\n❌ Setup incomplete. Please check missing files.")

if __name__ == "__main__":
    main()