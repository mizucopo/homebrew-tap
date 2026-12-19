cask "gameplay-timestamps" do
  version "4.0.0"
  sha256 "4638755df2668b5fc4a298c1cc010ddd104b1dfc945c090b85f0809a1632cdd8"

  url "https://github.com/mizucopo/gameplay-timestamps/releases/download/#{version}/gameplay-timestamps-#{version}-macos-arm64.zip"
  name "Gameplay Timestamps"
  desc "Create YouTube timestamps and thumbnails from gameplay recordings"
  homepage "https://github.com/mizucopo/gameplay-timestamps"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on formula: "ffmpeg"
  depends_on :macos

  app "Gameplay Timestamps.app"

  caveats <<~EOS
    Homebrew installs ffmpeg and ffprobe with this app. If the app cannot
    find either tool, specify its executable in Settings. The default paths
    on Apple Silicon are /opt/homebrew/bin/ffmpeg and /opt/homebrew/bin/ffprobe.

    This macOS release is ad-hoc signed and is not notarized.
    macOS Gatekeeper may prevent it from opening after installation.
  EOS
end
