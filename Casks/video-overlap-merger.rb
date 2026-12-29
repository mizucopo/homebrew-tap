cask "video-overlap-merger" do
  version "1.0.5"
  sha256 "9cfa9d1bcb921f1918114271ab3a462c2d4363aad35a9ec0926c165e9dc56806"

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
