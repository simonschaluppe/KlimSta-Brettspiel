"""Optional rebuild of the two small data extracts from local downloads. See README."""
from pathlib import Path
import json
import sys
import pandas as pd

HERE = Path(__file__).resolve().parent / 'inputs'


def prepare(hdd_file, pv_file):
    countries = pd.read_csv(HERE / 'grid.csv').set_index('iso')
    data = json.loads(Path(hdd_file).read_text())
    geo = data['dimension']['geo']['category']['index']
    assert data['id'] == ['freq', 'unit', 'indic_nrg', 'geo', 'time']
    assert data['size'][:2] == [1, 1] and data['size'][-1] == 10
    assert data['dimension']['indic_nrg']['category']['index']['HDD'] == 0
    for year in range(2014, 2024):
        t = data['dimension']['time']['category']['index'][str(year)]
        countries[f'hdd_{year}'] = [
            data['value'][str(10 * geo['EL' if iso == 'GR' else iso] + t)]
            for iso in countries.index
        ]
    columns = [iso + '_pv_national_current' for iso in countries.index]
    pv = pd.read_csv(pv_file, usecols=['time', *columns], index_col='time')
    pv = pv.loc['2010-01-01T00:00:00Z':'2019-12-31T23:00:00Z', columns]
    pv.index = pd.to_datetime(pv.index, utc=True)
    assert pv.index.equals(pd.date_range('2010', '2020', freq='h', inclusive='left', tz='UTC'))
    assert ((pv >= 0) & (pv <= 1)).all().all()
    for year, values in pv.groupby(pv.index.year):
        countries[f'pv_{year}'] = values.sum().round(4).to_numpy()
    countries.to_csv(HERE / 'countries.csv')


def map_extract(zip_file):
    import shapefile
    from shapely.geometry import box, shape
    from shapely.ops import transform
    from pyproj import Transformer
    project = Transformer.from_crs(4326, 3035, always_xy=True).transform
    eu = set(pd.read_csv(HERE / 'grid.csv').iso)
    polygons = {}
    for item in shapefile.Reader(zip_file).iterShapeRecords():
        iso = item.record['ISO_A2_EH']
        if item.record['ADMIN'] == 'Northern Cyprus':
            iso = 'CY'
        if iso == 'AX':
            iso = 'FI'
        geom = shape(item.shape.__geo_interface__).intersection(box(-13, 33, 37, 73))
        if geom.is_empty:
            continue
        geom = transform(project, geom).simplify(7000)
        for part in getattr(geom, 'geoms', [geom]):
            if part.area > 100e6:
                ring = [[round(x/1000), round(y/1000)] for x, y in part.exterior.coords]
                polygons.setdefault(iso if iso in eu else 'background', []).append(ring)
    assert set(polygons) == eu | {'background'}
    (HERE / 'map.json').write_text(json.dumps(polygons, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    prepare(*sys.argv[1:3])
    map_extract(sys.argv[3])
