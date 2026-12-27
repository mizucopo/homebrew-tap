cask "video-overlap-merger" do
  version "1.0.4"
  sha256 "77d44242d6558ef0b051327e4de4d6a8d99c0d75b69d6219f80988040779286e"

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
