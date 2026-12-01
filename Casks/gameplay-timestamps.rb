cask "gameplay-timestamps" do
  version "1.0.0"
  sha256 "7035a6d8636b49c308926e7ccac258dd3e9cf491e174e0179b68ad2d43c2757c"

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
    Opening recordings requires ffmpeg and ffprobe on the app's PATH.

    This macOS release is ad-hoc signed and is not notarized.
    macOS Gatekeeper may prevent it from opening after installation.
  EOS
end
