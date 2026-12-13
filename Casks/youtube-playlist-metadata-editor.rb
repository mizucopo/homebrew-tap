cask "youtube-playlist-metadata-editor" do
  version "2.0.2"
  sha256 "716a5be4a5bb7256748fc057d1d173c9e4d989f5451a45fedb9c915dbfd147b9"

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
