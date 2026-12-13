"""Offline tests for the ip_check tool."""
import unittest

from app.tools.ip_check import ip_check


class IpCheckTests(unittest.TestCase):
    def test_private_ipv4_is_named(self):
        self.assertEqual(ip_check("192.168.1.1"), "192.168.1.1 is a valid IPv4 address (private)")

    def test_public_ipv4_is_named(self):
        self.assertEqual(ip_check("8.8.8.8"), "8.8.8.8 is a valid IPv4 address (public)")

    def test_loopback_is_named(self):
        self.assertIn("loopback", ip_check("127.0.0.1"))

    def test_ipv6_loopback_is_named(self):
        self.assertEqual(ip_check("::1"), "::1 is a valid IPv6 address (loopback)")

    def test_ipv6_is_normalised(self):
        self.assertIn("2001:db8::1", ip_check("2001:0db8:0000:0000:0000:0000:0000:0001"))

    def test_documentation_range_is_private(self):
        self.assertIn("private", ip_check("2001:db8::1"))

    def test_multicast_is_named(self):
        self.assertIn("multicast", ip_check("224.0.0.1"))

    def test_link_local_is_named(self):
        self.assertIn("link-local", ip_check("169.254.1.1"))

    def test_spaces_around_the_address_are_ignored(self):
        self.assertIn("is a valid IPv4 address", ip_check("  10.0.0.1  "))

    def test_bad_address_is_refused(self):
        self.assertEqual(ip_check("999.1.1.1"), "999.1.1.1 is not a valid IPv4 or IPv6 address")

    def test_a_hostname_is_not_an_address(self):
        self.assertIn("not a valid", ip_check("example.com"))

    def test_empty_input_is_explained(self):
        self.assertIn("Nothing to check", ip_check(""))
        self.assertIn("Nothing to check", ip_check(None))

    def test_non_text_is_refused(self):
        self.assertIn("give an IP address", ip_check(42))

    def test_long_input_is_refused(self):
        self.assertIn("too long", ip_check("1" * 120))


if __name__ == "__main__":
    unittest.main()
