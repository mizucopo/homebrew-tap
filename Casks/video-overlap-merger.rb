cask "video-overlap-merger" do
  version "0.4.0"
  sha256 "d93aa8251435377a2f8d53bec62780c4812c1ff2f55b8fb475f16d83bbf71555"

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
