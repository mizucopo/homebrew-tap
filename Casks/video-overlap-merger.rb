cask "video-overlap-merger" do
  version "0.4.2"
  sha256 "20cc3c3d150e521cfe56762bd30f58c3c4f2fa11ad455ee4152a570b77a6956a"

  url "https://github.com/mizucopo/video-overlap-merger/releases/download/#{version}/video-overlap-merger-#{version}-macos-arm64.zip"
  name "Video Overlap Merger"
  desc "Merge videos while keeping overlapping footage only once"
  homepage "https://github.com/mizucopo/video-overlap-merger"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on formula: "ffmpeg"
  depends_on :macos

  app "Video Overlap Merger.app"

  caveats <<~EOS
    This macOS release is ad-hoc signed and is not notarized.
    If Gatekeeper blocks the app, follow Apple's instructions for opening it.
    https://support.apple.com/102445
  EOS
end
