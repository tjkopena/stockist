#!python3

from PyPDF2 import PdfReader
import re
import sys

import logberry

from dataclasses import dataclass

@dataclass
class LineItem:
    qty: int
    sku: str
    name: str
    price_wholesale: float


if len(sys.argv) < 2:
    print("Must specify Estes invoice PDF file")
    exit(-1)

fn = sys.argv[1]


logberry.start()

def extract(fn: str):
    t = logberry.task("Extracting", file=fn)

    reader = PdfReader(fn)
    logberry.info("Pages", n=len(reader.pages))

    lineitems = []
    items = 0
    loc = 0

    for page in reader.pages:
        text = page.extract_text()

        for line in text.splitlines():
            loc += 1
            match = re.search(r"^(?P<name>.+)\s+SKU: (?P<sku>\d+)\s+(?P<qty>\d+)\s+(?P<cost>\$?[\d\.]+)\s+\$[\d\.]+\s+\$[\d\.]+\s*$", line)
            if not match:
                t.warning("Could not parse line", loc=loc, line=line)
                continue

            name = match.group("name")
            sku = int(match.group("sku"))
            qty = int(match.group("qty"))
            price_wholesale = float(match.group("cost"))

            lineitems.append(LineItem(qty, sku, name, price_wholesale))

    t.end_success(lineitems=len(lineitems), items=items)
    return lineitems

def write_csv(fn: str, items: list[LineItem]):
    fn += '.csv'
    t = logberry.task("Write CSV", fn=fn)
    with open(fn, "wt") as f:
        for item in items:
            f.write(f'"EST/{item.sku}";{item.qty};{item.price_wholesale}\n')
    t.end_success()


try:

    items = extract(fn)
    write_csv(fn, items)

except Exception as e:
    logberry.end_exception(e)

logberry.stop()
