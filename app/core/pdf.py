"""PDF receipts: every page is rendered to a JPEG, which then goes through the same recognition as a photo."""
import io

MAX_PAGES = 30          # a receipt PDF with more pages than this is almost certainly not one
DPI = 200               # A4 -> 1654 x 2339 px: sharp enough for the recognition engines, small enough to be quick
MAX_SIDE = 3200         # px; a poster-sized page is scaled down to this


def render_pages(data, dpi=DPI, max_pages=MAX_PAGES):
    """PDF bytes -> list of JPEG bytes, one per page. Raises ValueError with a readable message."""
    import pypdfium2 as pdfium
    try:
        doc = pdfium.PdfDocument(data)
    except pdfium.PdfiumError as e:
        text = str(e).lower()
        raise ValueError("PDF 有密码，请先去掉密码再导入" if "password" in text else "PDF 文件已损坏或无法打开") from e
    try:
        n = len(doc)
        if n == 0:
            raise ValueError("PDF 里没有页面")
        if n > max_pages:
            raise ValueError(f"PDF 有 {n} 页，超过 {max_pages} 页，不像是一张票据")
        out = []
        for i in range(n):
            page = doc[i]
            try:
                w, h = page.get_size()                      # points (1/72 inch)
                scale = min(dpi / 72, MAX_SIDE / max(w, h))
                img = page.render(scale=scale).to_pil().convert("RGB")
            finally:
                page.close()
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=92)
            out.append(buf.getvalue())
        return out
    finally:
        doc.close()
