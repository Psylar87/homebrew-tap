class Gotab < Formula
  desc "Terminal editor for native cron jobs"
  homepage "https://github.com/Psylar87/gotab"
  url "https://github.com/Psylar87/gotab/archive/06b965de902ec29715fc9c79a237363c062309c9.tar.gz"
  version "0.2.0-pre.2"
  sha256 "5eef2abbbccc073e5bc2783ebedef8c7fe1af9440fdd2da672697bae23966d39"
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
