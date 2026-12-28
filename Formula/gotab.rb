class Gotab < Formula
  desc "Terminal editor for native cron jobs"
  homepage "https://github.com/Psylar87/gotab"
  url "https://github.com/Psylar87/gotab/archive/refs/tags/v0.3.0.tar.gz"
  sha256 "8990d92dc7ac50b6c79e0c030c1ababce5b79f5b6876efd17a0cee8f2df45988"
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
