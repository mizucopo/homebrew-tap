cask "voice-live-comment" do
  version "3.8.1"
  sha256 "ce5ce8448fa2d402b3c509a5f55f8dcf7cc65b99049c71899c334dccf714c1af"

  url "https://github.com/mizucopo/voice-live-comment/releases/download/#{version}/voice-live-comment-#{version}-macos-arm64.zip"
  name "Voice Live Comment"
  desc "Read YouTube live chat and compose comments with speech recognition"
  homepage "https://github.com/mizucopo/voice-live-comment"

  livecheck do
    url :url
    strategy :github_latest
  end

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
