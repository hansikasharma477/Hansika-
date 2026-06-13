---
name: fpdf2 Latin-1 encoding constraint
description: fpdf2 default Helvetica/core fonts are Latin-1 only; Unicode chars above U+00FF crash cell() with FPDFUnicodeEncodingException
---

## Rule
Never use em-dashes (`—` U+2014), smart quotes (`"` `"` U+201C/D), or any character above U+00FF in fpdf2 text cells when using the built-in core fonts (Helvetica, Times, Courier).

**Why:** fpdf2 core fonts use Latin-1 encoding. Any codepoint > 255 raises `FPDFUnicodeEncodingException` at render time, not at write time, making it easy to miss in syntax checks.

**How to apply:** Replace em-dashes with ` - `, smart quotes with straight quotes, and ellipsis `…` with `...` in all strings passed to `pdf.cell()`, `pdf.multi_cell()`, or the header/footer methods. If Unicode is needed, switch to a TrueType font via `pdf.add_font()`.
