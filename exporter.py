import csv
import io

def products_csv_bytes(products):
    output = io.StringIO()
    fields = ["id","name","price","affiliate_url","image_path","notes","created_at"]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(products)
    return ("\ufeff" + output.getvalue()).encode("utf-8")
