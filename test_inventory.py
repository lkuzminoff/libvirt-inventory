import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from inventory import main, parse


class Inventory(unittest.TestCase):
    def test_capacity(self):
        self.assertEqual(parse("demo.xml"), ("db-lab", 4, 8192, 1, 1))

    def test_default_unit(self):
        xml = "<domain><name>x</name><memory>2048</memory><vcpu>1</vcpu></domain>"
        self.assertEqual(parse(io.StringIO(xml))[2], 2)

    def test_no_partial_output(self):
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            self.assertEqual(main(["demo.xml", io.StringIO("<bad>")]), 2)
            self.assertEqual(out.getvalue(), "")
