"""Export one fictional quote as CSV. Amounts are integer pence."""
import csv
import sys

from pricing import total_pence

quote_id, units, unit_pence = sys.argv[1:]
writer = csv.writer(sys.stdout)
writer.writerow(["quote_id", "total_pence", "currency"])
writer.writerow([quote_id, total_pence(int(units), int(unit_pence)), "GBP"])
