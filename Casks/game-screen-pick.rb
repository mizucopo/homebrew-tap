cask "game-screen-pick" do
  version "3.0.3"
  sha256 "fc78808d3cdce0e24f666ea2d112712aa590fc1af6c3eed1a18091785ef2db75"

  url "https://github.com/mizucopo/game-screen-pick/releases/download/#{version}/game-screen-pick-#{version}-macos-arm64.zip"
  name "Game Screen Pick"
  desc "Select full-resolution screenshots from game recordings"
  homepage "https://github.com/mizucopo/game-screen-pick"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on formula: "ffmpeg"
  depends_on macos: :sonoma

  app "Game Screen Pick.app"

  caveats <<~EOS
    If the app cannot find ffmpeg and ffprobe, choose their folder in the app's settings.
    Homebrew installs both in #{HOMEBREW_PREFIX}/bin.

    This macOS release is ad-hoc signed and is not notarized.
    macOS Gatekeeper may prevent it from opening after installation.
  EOS
end
