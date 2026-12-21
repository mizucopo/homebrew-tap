cask "youtube-playlist-metadata-editor" do
  version "4.1.1"
  sha256 "0ac8e70c3d24f2786f1ff4d5b1cdc9a968d0058c764c7b3200c8af7fd92bdcca"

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
