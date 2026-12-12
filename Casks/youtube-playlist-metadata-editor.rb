cask "youtube-playlist-metadata-editor" do
  version "2.0.1"
  sha256 "ac2d88e70e5482f99aed6ab89d97ebc23c9d4c5df991dc6e626d35c4e937762a"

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
