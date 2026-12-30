"""Optional extraction from the same Eurostat JSON-stat response used by europe_v1."""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def extract(path):
    data = json.loads(Path(path).read_text())
    assert data['id']==['freq','unit','indic_nrg','geo','time'] and data['size'][:2]==[1,1]
    def index(key):
        return data['dimension'][key]['category']['index']
    years = list(range(2014,2024))
    with (HERE.parent/'europe_v1/inputs/countries.csv').open() as source, (
        HERE/'inputs/cdd.csv').open('w',newline='') as dest:
        writer = csv.writer(dest,lineterminator='\n')
        writer.writerow(['iso',*(f'cdd_{year}' for year in years)])
        for old in csv.DictReader(source):
            iso = old['iso']
            geo = index('geo')['EL' if iso=='GR' else iso]
            def values(indicator):
                start = (index('indic_nrg')[indicator]*data['size'][3]+geo)*data['size'][4]
                return [data['value'][str(start+index('time')[str(year)])] for year in years]
            assert values('HDD')==[float(old[f'hdd_{year}']) for year in years]
            writer.writerow([iso,*values('CDD')])


if __name__=='__main__':
    extract(sys.argv[1])
