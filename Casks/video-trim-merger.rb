cask "video-trim-merger" do
  version "0.9.1"
  sha256 "a1e13592f5b619bdd6e910a16dfc08341bcd674881666c05f188c8ee872d97d0"

  url "https://github.com/mizucopo/video-trim-merger/releases/download/#{version}/video-trim-merger-#{version}-macos-arm64.zip"
  name "Video Trim Merger"
  desc "Trim and merge videos"
  homepage "https://github.com/mizucopo/video-trim-merger"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on formula: "ffmpeg"
  depends_on :macos

  app "Video Trim Merger.app"

  caveats <<~EOS
    This macOS release is ad-hoc signed and is not notarized.
    If Gatekeeper blocks the app, follow Apple's instructions for opening it.
    https://support.apple.com/102445
  EOS
end
