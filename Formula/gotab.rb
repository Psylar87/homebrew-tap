class Gotab < Formula
  desc "Terminal editor for native cron jobs"
  homepage "https://github.com/Psylar87/gotab"
  url "https://github.com/Psylar87/gotab/archive/refs/tags/v0.2.2.tar.gz"
  sha256 "d2a378250eeee8d62aed6f42f66b554bd2485978c160e228d503a76b005568d1"
  license "MIT"

  depends_on "go" => :build

  def install
    ldflags = "-X main.version=v#{version}"
    system "go", "build", *std_go_args(ldflags:), "./cmd/gotab"
  end

  test do
    ENV["GOTAB_HOME"] = testpath/"data"
    assert_equal "gotab v#{version}", shell_output("#{bin}/gotab --version").strip
    assert_match "Usage:", shell_output("#{bin}/gotab --help")
    refute_path_exists testpath/"data"
  end
end
