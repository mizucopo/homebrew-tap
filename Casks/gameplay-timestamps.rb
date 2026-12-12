cask "gameplay-timestamps" do
  version "3.0.4"
  sha256 "cc5abc8abda89808edfd921ca43ff47b5761eee0a0d665f769e09c5d60066cff"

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
