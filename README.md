# Google Meet to Google Docs - 会議録音自動議事録生成システム

Google Meetの録音から自動的に文字起こしを行い、AIで要約してGoogle Docsに議事録を作成するシステムです。

## 🚀 機能

- **長時間音声処理**: 1時間以上の会議録音も対応
- **高精度文字起こし**: Google Speech-to-Text API使用
- **AI要約**: OpenAI APIによる構造化された議事録生成
- **Google Docs自動作成**: 美しいフォーマットで議事録を出力
- **バックアップ保存**: JSON形式での結果保存

## 📋 必要要件

### Google Cloud Platform設定
- Google Cloud Project
- Speech-to-Text API有効化
- Google Docs API有効化
- Google Drive API有効化
- Google Cloud Storageバケット作成
- サービスアカウント作成とキー取得

### OpenAI設定
- OpenAI APIキー

## 🛠 セットアップ

### 1. リポジトリのクローン
```bash
git clone <repository-url>
cd google-meet-to-google-docs
```

### 2. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 3. 環境変数の設定
```bash
cp env.template .env
```

`.env`ファイルを編集して、以下の値を設定してください：

```env
# GCP設定
GCP_PROJECT_ID=your-project-id
GCS_BUCKET=your-gcs-bucket-name
SERVICE_ACCOUNT_KEY_JSON=./secrets/service_account_key.json

# OpenAI設定
OPENAI_API_KEY=your-openai-api-key

# その他の設定
WHISPER_MODEL=medium
LOG_LEVEL=INFO
AUDIO_SEGMENT_MINUTES=30
MAX_FILE_SIZE_MB=100
```

### 4. サービスアカウントキーの配置
```bash
mkdir secrets
# secrets/service_account_key.json にサービスアカウントキーを配置
```

### 5. 権限設定
サービスアカウントに以下のロールを付与：
- **編集者** (Editor)
- **Google Docs API エディタ**
- **Drive ファイルオーガナイザー**
- **Storage オブジェクト管理者**

## 📖 使用方法

### 基本的な使用方法
```bash
python process_local_audio.py --file-path "path/to/audio.wav"
```

### サポートされている音声形式
- WAV (推奨)
- MP4
- M4A
- MP3

### 処理フロー
1. 音声ファイルの長さを検出
2. 60秒以上: GCS + LongRunningRecognize (長時間処理)
3. 60秒未満: 同期処理
4. 文字起こし結果の要約生成
5. Google Docs議事録作成
6. バックアップファイル保存

## 📁 プロジェクト構造

```
google-meet-to-google-docs/
├── src/
│   ├── audio/
│   │   └── speech_to_text_transcriber.py
│   ├── processing/
│   │   ├── summarizer.py
│   │   └── post_processor.py
│   ├── docs/
│   │   └── generator.py
│   └── utils/
│       ├── config.py
│       ├── auth.py
│       └── logger.py
├── temp/                    # 一時ファイル（.gitignore対象）
├── output/                  # 出力ファイル（.gitignore対象）
├── secrets/                 # 機密情報（.gitignore対象）
├── process_local_audio.py   # メイン処理スクリプト
├── requirements.txt
├── env.template            # 環境変数テンプレート
├── .gitignore
└── README.md
```

## 🔧 トラブルシューティング

### よくある問題

#### 1. GCS_BUCKETエラー
```
'Config' object has no attribute 'gcs_bucket'
```
**解決策**: `.env`ファイルで`GCS_BUCKET`が正しく設定されているか確認

#### 2. 権限エラー
```
HttpError 403: The caller does not have permission
```
**解決策**: サービスアカウントに適切なロールが付与されているか確認

#### 3. 長時間音声処理エラー
```
400 Sync input too long
```
**解決策**: GCSバケットが正しく設定され、権限があるか確認

### ログの確認
```bash
# ログレベルをDEBUGに変更して詳細ログを確認
LOG_LEVEL=DEBUG python process_local_audio.py --file-path "audio.wav"
```

## 📝 ライセンス

MIT License

## 🤝 貢献

プルリクエストやイシューの報告を歓迎します。

## 📞 サポート

問題が発生した場合は、GitHubのIssuesで報告してください。