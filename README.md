# homebrew-tap

mizucopo のデスクトップアプリを [Homebrew](https://brew.sh/) でインストールするための Tap です。

## インストール

| 名前 | 対応環境 | インストールコマンド | 配布元 |
| --- | --- | --- | --- |
| Game Screen Pick | Apple Silicon Mac（macOS 14 Sonoma 以降） | `brew install --cask mizucopo/tap/game-screen-pick` | [Releases](https://github.com/mizucopo/game-screen-pick/releases) |
| Gameplay Timestamps | Apple Silicon Mac | `brew install --cask mizucopo/tap/gameplay-timestamps` | [Releases](https://github.com/mizucopo/gameplay-timestamps/releases) |
| Mizu Pairrank | Apple Silicon Mac | `brew install --cask mizucopo/tap/mizu-pairrank` | [Releases](https://github.com/mizucopo/mizu-pairrank/releases) |
| Video Overlap Merger | Apple Silicon Mac | `brew install --cask mizucopo/tap/video-overlap-merger` | [Releases](https://github.com/mizucopo/video-overlap-merger/releases) |
| Video Trim Merger | Apple Silicon Mac | `brew install --cask mizucopo/tap/video-trim-merger` | [Releases](https://github.com/mizucopo/video-trim-merger/releases) |
| Voice Live Comment | Apple Silicon Mac | `brew install --cask mizucopo/tap/voice-live-comment` | [Releases](https://github.com/mizucopo/voice-live-comment/releases) |
| YouTube Playlist Metadata Editor | Apple Silicon Mac | `brew install --cask mizucopo/tap/youtube-playlist-metadata-editor` | [Releases](https://github.com/mizucopo/youtube-playlist-metadata-editor/releases) |

初回は `brew tap mizucopo/tap` で Tap を追加し、一覧から目的のインストールコマンドを実行します。
Homebrew に信頼の設定を求められた場合は、配布元を確認し、表示された `brew trust` の案内に従ってください。

## 利用時の注意

Cask で配布する macOS アプリはアドホック署名で、Apple の公証を受けていません。
Gatekeeper が起動を止める場合は、配布元を確認したうえで [Apple の案内](https://support.apple.com/ja-jp/102445)を参照してください。

- **Game Screen Pick** はインストール後に「アプリケーション」フォルダから開きます。FFmpeg と FFprobe は Cask の依存で入ります。
  FFmpeg や FFprobe を認識できない場合は「接続設定・詳細設定」で、`brew --prefix` が返すパスの下にある `bin` を指定してください。
- **Gameplay Timestamps** は Cask の依存で `ffmpeg` と `ffprobe` が入ります。検出されない場合は、右上の歯車から実行ファイルを個別に指定してください。
  Apple Silicon Mac の標準パスは `/opt/homebrew/bin/ffmpeg` と `/opt/homebrew/bin/ffprobe` です。[配布元のインストール案内](https://github.com/mizucopo/gameplay-timestamps#インストール)
- **Mizu Pairrank** の起動と利用方法は [配布元の README](https://github.com/mizucopo/mizu-pairrank#ダウンロード)を参照してください。
- **Video Overlap Merger** は Cask の依存で FFmpeg と ffprobe が入ります。
  起動方法は [配布元の README](https://github.com/mizucopo/video-overlap-merger#配布版を使う)を参照してください。
- **Video Trim Merger** は Cask の依存で、動画の読み込みと書き出しに必要な FFmpeg が入ります。
  起動方法は [配布元の README](https://github.com/mizucopo/video-trim-merger#macos)を参照してください。
- **Voice Live Comment** はライブチャットの閲覧・投稿に Google Chrome が必要です。音声認識にはマイクと macOS のマイク使用許可が必要です。
  [音声認識の利用条件](https://github.com/mizucopo/voice-live-comment#初回起動)と[配信への接続方法](https://github.com/mizucopo/voice-live-comment#配信への接続と投稿)は配布元の README を参照してください。
- **YouTube Playlist Metadata Editor** の Windows 版は一覧の Releases から入手できます。
  Google への接続手順は [配布元の README](https://github.com/mizucopo/youtube-playlist-metadata-editor#起動と-google-接続)を参照してください。

## 更新とアンインストール

<a name="アプリの識別子が変わる更新"></a>

### 旧版からの移行

次の旧版をお使いの場合は、**アプリを終了する前に**、各ガイドで保存が必要なデータや引き継げない設定を確認してください。

- Game Screen Pick（旧 CLI 版）　[GUI 版への移行](https://github.com/mizucopo/game-screen-pick/blob/main/docs/technical-reference.md#cli-版から移行する)
- Mizu Pairrank（4.x 以前から 5.0.0 以降）　[アプリ識別子の変更と画像検索の再設定](https://github.com/mizucopo/mizu-pairrank/blob/main/docs/user-guide.md#アプリ識別子が変わる更新)
- Voice Live Comment（5.3.0 以前）　[更新署名鍵の切り替え](https://github.com/mizucopo/voice-live-comment/blob/main/docs/migration.md#macos-と-linux-の更新署名鍵の切り替え)
- YouTube Playlist Metadata Editor（2.0.3 以前から 3.0.0 以降）　[旧識別子からの移行](https://github.com/mizucopo/youtube-playlist-metadata-editor/blob/main/docs/identifier-migration.md)

### Homebrew での通常更新とアンインストール

対象のアプリを終了してください。更新する場合は、`brew update` の後に一覧の更新コマンドを実行します。
パッケージをまとめて更新する場合は `brew upgrade` を使います。

| 名前 | 更新 | アンインストール |
| --- | --- | --- |
| Game Screen Pick | `brew upgrade --cask mizucopo/tap/game-screen-pick` | `brew uninstall --cask mizucopo/tap/game-screen-pick` |
| Gameplay Timestamps | `brew upgrade --cask mizucopo/tap/gameplay-timestamps` | `brew uninstall --cask mizucopo/tap/gameplay-timestamps` |
| Mizu Pairrank | `brew upgrade --cask mizucopo/tap/mizu-pairrank` | `brew uninstall --cask mizucopo/tap/mizu-pairrank` |
| Video Overlap Merger | `brew upgrade --cask mizucopo/tap/video-overlap-merger` | `brew uninstall --cask mizucopo/tap/video-overlap-merger` |
| Video Trim Merger | `brew upgrade --cask mizucopo/tap/video-trim-merger` | `brew uninstall --cask mizucopo/tap/video-trim-merger` |
| Voice Live Comment | `brew upgrade --cask mizucopo/tap/voice-live-comment` | `brew uninstall --cask mizucopo/tap/voice-live-comment` |
| YouTube Playlist Metadata Editor | `brew upgrade --cask mizucopo/tap/youtube-playlist-metadata-editor` | `brew uninstall --cask mizucopo/tap/youtube-playlist-metadata-editor` |

### Voice Live Comment のアプリ内更新

起動時に新版の案内が出たら「更新して再起動」を選べます。読み取り専用のエラーや更新後の起動トラブルは、[配布元の対処手順](https://github.com/mizucopo/voice-live-comment#mac-で更新や再起動が止まったとき)を参照してください。

アプリ内更新の直後は Homebrew の記録が古いままの場合があります。[通常の `brew upgrade`](https://docs.brew.sh/FAQ#how-does-brew-upgrade-handle-apps-that-update-themselves) はアプリ本体が Cask より古ければ更新し、同じ版かそれより新しければ入れ直しません。
Tap の版を入れ直すには `brew reinstall --cask mizucopo/tap/voice-live-comment` を実行してください。

## 配布の保守

Cask の追加・自動更新は [配布・更新の運用手順](automation/README.md)を参照してください。
