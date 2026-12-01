# homebrew-tap

mizucopo の CLI とデスクトップアプリを [Homebrew](https://brew.sh/) でインストールするための Tap です。

## インストール

| 名前 | 対応環境 | インストールコマンド | 配布元 |
| --- | --- | --- | --- |
| Gameplay Timestamps | Apple Silicon Mac | `brew install --cask mizucopo/tap/gameplay-timestamps` | [Releases](https://github.com/mizucopo/gameplay-timestamps/releases) |
| Mizu Pairrank | Apple Silicon Mac | `brew install --cask mizucopo/tap/mizu-pairrank` | [Releases](https://github.com/mizucopo/mizu-pairrank/releases) |
| Video Overlap Merger | Apple Silicon Mac | `brew install --cask mizucopo/tap/video-overlap-merger` | [Releases](https://github.com/mizucopo/video-overlap-merger/releases) |
| Video Trim Merger | Apple Silicon Mac | `brew install --cask mizucopo/tap/video-trim-merger` | [Releases](https://github.com/mizucopo/video-trim-merger/releases) |
| Voice Live Comment | Apple Silicon Mac | `brew install --cask mizucopo/tap/voice-live-comment` | [Releases](https://github.com/mizucopo/voice-live-comment/releases) |
| YouTube Playlist Metadata Editor | Apple Silicon Mac | `brew install --cask mizucopo/tap/youtube-playlist-metadata-editor` | [Releases](https://github.com/mizucopo/youtube-playlist-metadata-editor/releases) |
| game-screen-pick（CLI） | Apple Silicon Mac（macOS 14 Sonoma 以降）、Linux x86_64 GNU | `brew install --formula mizucopo/tap/game-screen-pick` | [Releases](https://github.com/mizucopo/game-screen-pick/releases) |

初回は `brew tap mizucopo/tap` で Tap を追加し、一覧から目的のインストールコマンドを実行します。
Homebrew に信頼の設定を求められた場合は、配布元を確認し、表示された `brew trust` の案内に従ってください。

## 利用時の注意

Cask で配布する macOS アプリはアドホック署名で、Apple の公証を受けていません。
Gatekeeper が起動を止める場合は、配布元を確認したうえで [Apple の案内](https://support.apple.com/ja-jp/102445)を参照してください。

- **Gameplay Timestamps** は Cask の依存で FFmpeg が入ります。録画を開くには、アプリの `PATH` から `ffmpeg` と `ffprobe` を参照できる必要があります。
  起動方法と自動解析の設定は [配布元の README](https://github.com/mizucopo/gameplay-timestamps#解析環境の設定)を参照してください。
- **Mizu Pairrank** の起動と利用方法は [配布元の README](https://github.com/mizucopo/mizu-pairrank#ダウンロード)を参照してください。
- **Video Overlap Merger** は Cask の依存で FFmpeg と ffprobe が入ります。
  起動方法は [配布元の README](https://github.com/mizucopo/video-overlap-merger#配布版を使う)を参照してください。
- **Video Trim Merger** は Cask の依存で、動画の読み込みと書き出しに必要な FFmpeg が入ります。
  起動方法は [配布元の README](https://github.com/mizucopo/video-trim-merger#macos)を参照してください。
- **Voice Live Comment** はライブチャットの閲覧・投稿に Google Chrome が必要です。音声認識にはマイク、macOS のマイク使用許可、Google Cloud STT または Grok STT の API キーが必要です。
  配信への接続やログイン方法は [配布元の README](https://github.com/mizucopo/voice-live-comment#配信への接続と投稿)を参照してください。
- **YouTube Playlist Metadata Editor** の Windows 版は一覧の Releases から入手できます。
  Google への接続手順は [配布元の README](https://github.com/mizucopo/youtube-playlist-metadata-editor#起動と-google-接続)を参照してください。
- **game-screen-pick** は配布済みのバイナリを使い、FFmpeg は Formula の依存で入ります。Linux は Ubuntu 22.04 相当以降（glibc 2.35 以降、libgcc、標準の動的ローダー）が必要です。
  Tap 経由の導入・更新は macOS 27 ARM64 で確認済みです。Linux の検証は配布物の完全性・実行形式・CPU の確認までです。
  AI 選定には画像・動画入力に対応した推論先が必要です。`$(brew --prefix)/share/game-screen-pick/config.example.toml` を新しい設定ファイルにコピーし、[配布元の接続設定ガイド](https://github.com/mizucopo/game-screen-pick#設定して実行)に沿って編集してください。
  推論なしで画像を抽出する手順も [配布元の README](https://github.com/mizucopo/game-screen-pick#抽出と開発)にあります。

## 更新とアンインストール

アプリを終了してから操作します。更新時は `brew update` を実行し、`brew upgrade` で Tap に登録されたバージョンへ更新します。
アンインストールには `brew uninstall` を使います。例のパッケージ名を一覧の対象に置き換えてください。

| 種別 | 更新 | アンインストール |
| --- | --- | --- |
| Cask | `brew upgrade --cask mizucopo/tap/video-trim-merger` | `brew uninstall --cask mizucopo/tap/video-trim-merger` |
| Formula | `brew upgrade --formula mizucopo/tap/game-screen-pick` | `brew uninstall --formula mizucopo/tap/game-screen-pick` |

## 配布の保守

Cask の追加・自動更新と Formula の更新は [配布・更新の運用手順](automation/README.md)を参照してください。
