class Gotab < Formula
  desc "Terminal editor for native cron jobs"
  homepage "https://github.com/Psylar87/gotab"
  url "https://github.com/Psylar87/gotab/archive/8683ce604b01303b1f2a6b58765cb51049ed154b.tar.gz"
  version "0.2.0-pre.2"
  sha256 "9bbd8b8a9661e3a0f43c07461d93a764d19e40c39b1a4c5b89fe00bc72bb0ee5"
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
