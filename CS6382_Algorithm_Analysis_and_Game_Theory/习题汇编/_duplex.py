
import sys, pymupdf
for p in sys.argv[1:]:
    d = pymupdf.open(p)
    cat = d.pdf_catalog()
    d.xref_set_key(cat, "ViewerPreferences/Duplex", "/DuplexFlipLongEdge")
    d.saveIncr()
    d.close()
    print("set duplex:", p)
