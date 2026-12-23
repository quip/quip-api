import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import quip


class ParseDocumentHTMLTest(unittest.TestCase):
    def setUp(self):
        self.client = quip.QuipClient(access_token="test")

    def test_well_formed_document_parses_as_before(self):
        html = ("<div id='d1'><table id='t1'><tr id='r1'>"
                "<td id='c1'>a &amp; b</td><td id='c2'>c</td></tr>"
                "</table></div>")
        spreadsheet = self.client.get_first_spreadsheet(document_html=html)
        self.assertEqual(spreadsheet.attrib["id"], "t1")
        rows = self.client.parse_spreadsheet_contents(spreadsheet)
        self.assertEqual(rows["headers"], ["a & b", "c"])

    def test_bare_ampersand_in_cell_does_not_raise(self):
        html = ("<div id='d1'><table id='t1'>\n"
                "<tr id='r1'><td id='c1'>AT&T</td><td id='c2'>x</td></tr>\n"
                "</table></div>")
        spreadsheet = self.client.get_first_spreadsheet(document_html=html)
        rows = self.client.parse_spreadsheet_contents(spreadsheet)
        self.assertEqual(rows["headers"], ["AT&T", "x"])

    def test_named_entity_and_void_elements(self):
        html = ("<div id='d1'><table id='t1'><tr id='r1'>"
                "<td id='c1'>a&nbsp;b</td><td id='c2'>line1<br>line2</td></tr>"
                "<tr id='r2'><td id='c3'>c</td><td id='c4'>d</td></tr>"
                "</table></div>")
        spreadsheet = self.client.get_first_spreadsheet(document_html=html)
        rows = self.client.parse_spreadsheet_contents(spreadsheet)
        self.assertEqual(rows["headers"], ["a\xa0b", "line1"])
        self.assertEqual(rows["rows"][1]["cells"]["a\xa0b"]["content"], "c")

    def test_mismatched_tags_are_tolerated(self):
        html = ("<div id='d1'><table id='t1'><tr id='r1'>"
                "<td id='c1'><b>bold<i>italic</b></i></td>"
                "<td id='c2'>plain</td></tr></table></div>")
        spreadsheet = self.client.get_first_spreadsheet(document_html=html)
        rows = self.client.parse_spreadsheet_contents(spreadsheet)
        self.assertEqual(rows["headers"], ["bold", "plain"])

    def test_parse_document_html_preserves_attributes(self):
        tree = self.client.parse_document_html(
            "<p id='p1' class='line'>text</p>")
        element = list(tree.iterfind(".//*[@id='p1']"))[0]
        self.assertEqual(element.attrib["class"], "line")
        self.assertEqual(element.text, "text")


if __name__ == "__main__":
    unittest.main()
