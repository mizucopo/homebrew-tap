cask "game-screen-pick" do
  version "3.1.0"
  sha256 "a8b2715b479df14b1cf77261f483a9fa5cfb1eb3589fbf57345ccb979b5769c2"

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
