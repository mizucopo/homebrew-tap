cask "voice-live-comment" do
  version "3.18.2"
  sha256 "0479ded7d68dcac36a799d16df1da202875cbbf3e23788a1d0029305b86f0090"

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
