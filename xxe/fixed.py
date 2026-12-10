import io
import xml.sax
import xml.sax.handler


class _Text(xml.sax.handler.ContentHandler):
    def __init__(self):
        super().__init__()
        self.text = []

    def characters(self, content):
        self.text.append(content)


class _NoDoctype:
    """A lexical handler that refuses any document type declaration."""

    def startDTD(self, name, public_id, system_id):
        raise ValueError("XML with a DOCTYPE is not accepted")

    def endDTD(self):
        pass

    def comment(self, content):
        pass

    def startCDATA(self):
        pass

    def endCDATA(self):
        pass


def read_text(document: bytes) -> str:
    parser = xml.sax.make_parser()
    # FIXED: external entities stay off (the default), and a document that
    # declares a DTD at all is refused, which also stops entity-expansion bombs
    parser.setFeature(xml.sax.handler.feature_external_ges, False)
    parser.setFeature(xml.sax.handler.feature_external_pes, False)
    parser.setProperty(xml.sax.handler.property_lexical_handler, _NoDoctype())
    handler = _Text()
    parser.setContentHandler(handler)
    parser.parse(io.BytesIO(document))
    return "".join(handler.text).strip()
