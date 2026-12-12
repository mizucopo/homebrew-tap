cask "voice-live-comment" do
  version "4.1.3"
  sha256 "153b925788bea68291a222a01338c590153833356bce0a8e4e8e0d4ebca66f55"

  url "https://github.com/mizucopo/voice-live-comment/releases/download/#{version}/voice-live-comment-#{version}-macos-arm64.zip"
  name "Voice Live Comment"
  desc "Read YouTube live chat and compose comments with speech recognition"
  homepage "https://github.com/mizucopo/voice-live-comment"

  livecheck do
    url :url
    strategy :github_latest
  end

  auto_updates true
  depends_on arch: :arm64
  depends_on :macos

  app "Voice Live Comment.app"

  caveats <<~EOS
    Live chat requires Google Chrome. Speech recognition requires microphone access.

    This macOS release is ad-hoc signed and is not notarized.
    If Gatekeeper blocks the app, follow Apple's instructions for opening it.
    https://support.apple.com/102445
  EOS
end
