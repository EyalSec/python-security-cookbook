import io
import xml.sax
import xml.sax.handler


class _Text(xml.sax.handler.ContentHandler):
    def __init__(self):
        super().__init__()
        self.text = []

    def characters(self, content):
        self.text.append(content)


def read_text(document: bytes) -> str:
    parser = xml.sax.make_parser()
    # VULNERABLE: external entities are switched on, so <!ENTITY x SYSTEM "file:///...">
    # makes the parser read that file into the document
    parser.setFeature(xml.sax.handler.feature_external_ges, True)
    handler = _Text()
    parser.setContentHandler(handler)
    parser.parse(io.BytesIO(document))
    return "".join(handler.text).strip()
