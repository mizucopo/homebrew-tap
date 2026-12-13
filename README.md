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
- **Voice Live Comment** はライブチャットの閲覧・投稿に Google Chrome が必要です。音声認識にはマイク、macOS のマイク使用許可、Google Cloud STT または Grok STT の API キーが必要です。
  配信への接続やログイン方法は [配布元の README](https://github.com/mizucopo/voice-live-comment#配信への接続と投稿)を参照してください。
- **YouTube Playlist Metadata Editor** の Windows 版は一覧の Releases から入手できます。
  Google への接続手順は [配布元の README](https://github.com/mizucopo/youtube-playlist-metadata-editor#起動と-google-接続)を参照してください。

## 更新とアンインストール

Mizu Pairrank と YouTube Playlist Metadata Editor をお使いの方は、更新前に[識別子の変更に伴う再設定](#アプリの識別子が変わる更新)を確認してください。

Homebrew で更新・削除するときは、アプリを終了してください。`brew update` の後に `brew upgrade` を実行すると、対象のパッケージをまとめて更新できます。
アンインストールには `brew uninstall` を使います。例のパッケージ名を一覧の対象に置き換えてください。

| 種別 | 更新 | アンインストール |
| --- | --- | --- |
| Game Screen Pick | `brew upgrade --cask mizucopo/tap/game-screen-pick` | `brew uninstall --cask mizucopo/tap/game-screen-pick` |
| Mizu Pairrank | `brew upgrade --cask mizucopo/tap/mizu-pairrank` | `brew uninstall --cask mizucopo/tap/mizu-pairrank` |
| YouTube Playlist Metadata Editor | `brew upgrade --cask mizucopo/tap/youtube-playlist-metadata-editor` | `brew uninstall --cask mizucopo/tap/youtube-playlist-metadata-editor` |
| Cask | `brew upgrade --cask mizucopo/tap/video-trim-merger` | `brew uninstall --cask mizucopo/tap/video-trim-merger` |

### アプリの識別子が変わる更新

次の版に初めて更新するときは、一部の設定を引き継げません。更新前に必要な情報を控え、新版が Tap に反映されたら上の手順で更新してください。

#### Mizu Pairrank（4.x 以前から 5.0.0 以降）

同じドキュメントフォルダーを使えば、リスト・ランキング・画像をそのまま開けます。画像検索を使う場合は、更新前に API キーを再入力できることを確認し、OpenAI の取得方法とモデル ID を控えてください。
更新後に必要な API キーの再入力や ChatGPT の再接続を行い、サービスごとに疎通テストを実行してください。

#### YouTube Playlist Metadata Editor（2.x 以前から 3.0.0 以降）

更新前に各プレイリストの「最終回」を控え、必要な下書きを保存してください。
更新後は「Google に接続」でデスクトップ用 OAuth クライアント JSON を選び直し、ブラウザーで再認可します。接続先のチャンネルを確認し、各プレイリストで「最終回」を指定し直してください。

### Voice Live Comment のアプリ内更新

3.16.1 より前の版をお使いの場合は、初回だけ `brew update` の後に `brew upgrade --cask voice-live-comment` で更新してください。
以降は起動時に新版の案内が出たら「更新して再起動」を選べます。読み取り専用のエラーで更新できない場合も、初回と同じコマンドで手動更新できます。

更新後に macOS が開発元を確認できず起動を保留することがあります。
[配布元](https://github.com/mizucopo/voice-live-comment/releases)を確認し、信頼できる場合だけ、[Apple の案内](https://support.apple.com/ja-jp/102445)に従って「システム設定」→「プライバシーとセキュリティ」で Voice Live Comment の「このまま開く」を選んでください。

アプリ内更新の直後は Homebrew の記録が古いままの場合があります。[通常の `brew upgrade`](https://docs.brew.sh/FAQ#how-does-brew-upgrade-handle-apps-that-update-themselves) はアプリ本体が Cask より古ければ更新し、同じ版かそれより新しければ入れ直しません。
Tap の版を入れ直すには `brew reinstall --cask voice-live-comment`、削除するには `brew uninstall --cask voice-live-comment` を実行してください。

## 配布の保守

Cask の追加・自動更新は [配布・更新の運用手順](automation/README.md)を参照してください。
