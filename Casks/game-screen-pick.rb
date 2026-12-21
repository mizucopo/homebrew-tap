cask "game-screen-pick" do
  version "4.0.0"
  sha256 "0b19336a79bbc941a0b5aa595b12c97e355de61499f1da6162b37670c5f6d483"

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
