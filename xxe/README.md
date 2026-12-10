# XML external entities (XXE) in Python

**How do I prevent XXE in Python?** Do not let the XML parser resolve external entities, and refuse documents that declare a DTD when you do not need one. An external entity (`<!ENTITY x SYSTEM "file:///etc/passwd">`) makes the parser fetch a local file or a URL and paste it into the document, which turns an XML upload into file disclosure or SSRF.

Where to look: `xml.sax` with `feature_external_ges` switched on, `lxml.etree.XMLParser(resolve_entities=True)` or `load_dtd=True` with `no_network=False`, and any XML library configured for DTD processing. The standard library's parsers leave external entities off by default; the `defusedxml` package wraps them with stricter defaults.

## Vulnerable

```python
parser = xml.sax.make_parser()
# VULNERABLE: external entities are switched on
parser.setFeature(xml.sax.handler.feature_external_ges, True)
```

## Fixed

```python
class _NoDoctype:                      # a lexical handler; see fixed.py for the full class
    def startDTD(self, name, public_id, system_id):
        raise ValueError("XML with a DOCTYPE is not accepted")

parser = xml.sax.make_parser()
# FIXED: external entities stay off, and a document that declares a DTD is refused
parser.setFeature(xml.sax.handler.feature_external_ges, False)
parser.setFeature(xml.sax.handler.feature_external_pes, False)
parser.setProperty(xml.sax.handler.property_lexical_handler, _NoDoctype())
```

`test_xxe.py` sends a document whose entity points at a secret file in a temporary directory: the vulnerable parser returns the file's content, the fixed one refuses the document.

```bash
pip install -r ../requirements.txt
pytest xxe
```

## Catching it at runtime

The parser fetches the entity through `urllib`, so eyalsec-guard records it (`GET file:///...`) with the line that parsed the document, and `--block network` stops fetches to hosts off your allow-list. es-python reports the flow from the uploaded document to the file or address it made the server read. More: [path traversal and SSRF in Python](https://eyalsec.com/docs/python-path-traversal-ssrf).
