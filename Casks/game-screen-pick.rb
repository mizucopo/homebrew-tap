cask "game-screen-pick" do
  version "3.0.2"
  sha256 "8baf5433cdc2df32d3541bbb6c2eef7ac36fcb4d2e6fbc5577572ce4afae1290"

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
