cask "youtube-playlist-metadata-editor" do
  version "2.0.0"
  sha256 "74d206131efaaf966c335a4809252342388aef496cc0403dc75b6726b9f36229"

  url "https://github.com/mizucopo/youtube-playlist-metadata-editor/releases/download/#{version}/youtube-playlist-metadata-editor-#{version}-macos-arm64.zip"
  name "YouTube Playlist Metadata Editor"
  desc "Bulk edit video titles and descriptions from YouTube playlists"
  homepage "https://github.com/mizucopo/youtube-playlist-metadata-editor"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on :macos

  app "YouTube Playlist Metadata Editor.app"

  caveats <<~EOS
    This macOS release is ad-hoc signed and is not notarized.
    If Gatekeeper blocks the app, follow Apple's instructions for opening it.
    https://support.apple.com/102445
  EOS
end
