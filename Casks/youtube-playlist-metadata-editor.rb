cask "youtube-playlist-metadata-editor" do
  version "3.2.1"
  sha256 "5956b8696f6ee9303687ca0ff6a3de5acf5e12779825f6a90763d61d11c7133d"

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
