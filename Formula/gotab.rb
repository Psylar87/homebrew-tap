class Gotab < Formula
  desc "Terminal editor for native cron jobs"
  homepage "https://github.com/Psylar87/gotab"
  url "https://github.com/Psylar87/gotab/archive/refs/tags/v0.2.1.tar.gz"
  sha256 "17ab76b2a772872675b8eba7fc42dca245b6279fbedaca6aaf38779a17751b56"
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
