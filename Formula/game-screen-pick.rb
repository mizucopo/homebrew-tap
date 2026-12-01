class GameScreenPick < Formula
  desc "Select full-resolution screenshots from game recordings"
  homepage "https://github.com/mizucopo/game-screen-pick"
  license all_of: ["MIT", "OFL-1.1"]

  if OS.mac?
    url "https://github.com/mizucopo/game-screen-pick/releases/download/2.0.4/game-screen-pick-2.0.4-macos-arm64.tar.gz"
    sha256 "d66cc63a68d11af1e7d4ea340242fa0a8ac55068733274d3c5cd9e323b0fb7c4"
  else
    url "https://github.com/mizucopo/game-screen-pick/releases/download/2.0.4/game-screen-pick-2.0.4-linux-x86_64.tar.gz"
    sha256 "b2653be79515b6893c695677615780f28621ad340631e2145ba5d77ce6573123"
  end

  livecheck do
    url :stable
    strategy :github_latest
  end

  depends_on "ffmpeg"

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sonoma
  end

  on_linux do
    depends_on arch: :x86_64
  end

  def install
    bin.install "game-screen-pick"
    pkgshare.install "config.example.toml"
    doc.install "README.md", "docs", "BUILD-INFO.json", "DEPENDENCIES.txt"
    prefix.install "licenses"
  end

  test do
    assert_equal "game-screen-pick #{version}", shell_output("#{bin}/game-screen-pick --version").strip
    system formula_opt_bin("ffmpeg")/"ffmpeg", "-f", "lavfi", "-i", "testsrc=size=64x64:rate=2",
           "-t", "1", "-c:v", "ffv1", "input.mkv"
    system bin/"game-screen-pick", "extract", "--at", "0.5", "input.mkv", "frames"
    assert_path_exists testpath/"frames/frame.png"
    assert_path_exists testpath/"frames/extraction.json"
  end
end
