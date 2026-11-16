"""Chuẩn bị CSV bằng Python thuần; không tính báo cáo nghiệp vụ của ứng dụng."""
import argparse, csv, hashlib, json, random, re, shutil, urllib.request
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADERS = {'Customers':['CustomerID','CompanyName','Country'],
           'Products':['ProductID','ProductName','CatalogPrice'],
           'Orders':['OrderID','CustomerID','OrderDate'],
           'OrderDetails':['OrderID','ProductID','UnitPrice','Quantity','Discount']}
SOURCE = 'https://raw.githubusercontent.com/microsoft/sql-server-samples/master/samples/databases/northwind-pubs/instnwnd.sql'

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dataset_version(folder):
    return hashlib.sha256(''.join(file_hash(Path(folder)/f'{t}.csv') for t in sorted(HEADERS)).encode()).hexdigest()[:16]

def write_tables(folder, tables):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (folder / f'{name}.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(HEADERS[name])
            writer.writerows(rows)

def generate(seed=20261010, customers=250, products=50, orders=5000):
    if customers < 2 or products < 2 or orders < 2:
        raise ValueError('Quy mô tối thiểu: 2 khách, 2 sản phẩm, 2 đơn.')
    rng = random.Random(seed)
    countries = ['France','Germany','Vietnam','USA','Brazil','UK','Japan','Canada']
    names = ['Trà','Cà phê','Bánh','Phô mai','Nước trái cây','Gia vị','Hạt','Mứt']
    tables = {t:[] for t in HEADERS}
    tables['Customers'] = [[f'C{i:04d}',f'Công ty {i:03d}',countries[(i-1)%len(countries)]] for i in range(1,customers+1)]
    prices = {i:Decimal(rng.randint(500,18000))/100 for i in range(1,products+1)}
    tables['Products'] = [[i,f'{names[(i-1)%len(names)]} {i:02d}',str(prices[i])] for i in prices]
    for oid in range(1,orders+1):
        cid = rng.choices(range(1,customers+1), weights=[1 + ((customers-i)//40) for i in range(1,customers+1)])[0]
        day = date(2022,1,1)+timedelta(days=rng.randrange(1096))
        tables['Orders'].append([oid,f'C{cid:04d}',day.isoformat()])
        for pid in rng.sample(range(1,products+1), rng.randint(1,min(5,products))):
            price = (prices[pid]*Decimal(rng.choice(['0.9','1','1.1']))).quantize(Decimal('0.0001'))
            discount = rng.choices(['0','0.05','0.10','0.15','0.20'],weights=[55,20,15,7,3])[0]
            tables['OrderDetails'].append([oid,pid,str(price),rng.randint(1,15),discount])
    return tables

def tiny_tables():
    return {'Customers':[['F','Khách Pháp','France'],['G','Khách Đức','Germany']],
            'Products':[[1,'Sản phẩm 1','999'],[2,'Sản phẩm 2','888']],
            'Orders':[[1,'F','2023-01-10'],[2,'G','2023-02-10']],
            'OrderDetails':[[1,1,'10',2,'0.1'],[1,2,'5',3,'0'],[2,1,'20',1,'0']]}

def fixtures():
    tiny = tiny_tables()
    write_tables(ROOT/'data/fixtures/tiny',tiny)
    years = tiny_tables()
    years['Orders'].append([3,'F','2024-01-10'])
    years['OrderDetails'].append([3,2,'7',1,'0'])
    write_tables(ROOT/'data/fixtures/years',years)
    dirty = tiny_tables()
    dirty['Customers'] += [['G','Khách Đức','Germany'],['X','X1','USA'],['X','X2','UK'],['','Không khóa','France']]
    dirty['Products'] += [[3,'P3','1'],[3,'P3 conflict','2'],[4,'','5']]
    dirty['Orders'] += [[3,'X','2023-03-10'],[4,'Z','2023-04-10'],[5,'F','2023-02-30'],['bad','F','2023-01-11'],[6,' F ','2023-05-01']]
    dirty['OrderDetails'] += [[1,1,'10',2,'0.1'],[9,1,'1',1,'0'],[3,1,'1',1,'0'],[4,2,'1',1,'0'],[5,1,'1',1,'0'],[6,3,'1',1,'0'],[6,4,'2',1,'0'],[6,1,'-1',0,'1.5'],[6,2,'x','bad','bad'],['',2,'1',1,'0']]
    write_tables(ROOT/'data/fixtures/dirty',dirty)
    for name in ('tiny','dirty','years'):
        write_manifest(ROOT/f'data/fixtures/{name}', 'fixture', {'fixture':name}, 'Đáp án kiểm thử do dự án tạo', manifest_name=name)

def sql_values(text):
    """Parser whitelist literal SQL; không chạy SQL, không eval."""
    tokens = re.findall(r"N?'(?:[^']|'')*'|NULL|[-+]?\d+(?:\.\d+)?", text)
    residue = re.sub(r"N?'(?:[^']|'')*'|NULL|[-+]?\d+(?:\.\d+)?|[,\s]", '',text)
    if residue:
        raise ValueError(f'SQL có biểu thức không hỗ trợ: {residue[:80]}')
    return [None if v=='NULL' else v[v.index("'")+1:-1].replace("''", "'") if "'" in v else v for v in tokens]

def download_original():
    request = urllib.request.Request(SOURCE,headers={'User-Agent':'Northwind-course-demo/1.0'})
    payload = urllib.request.urlopen(request,timeout=30).read()
    text = payload.decode('utf-8-sig')
    tables = {t:[] for t in HEADERS}
    pattern = r'INSERT\s+(?:INTO\s+)?"(Customers|Products|Orders|Order Details)"\s*(?:\([^)]*\))?\s*VALUES\s*\((.*?)\)\s*(?=\r?\n|$)'
    for match in re.finditer(pattern,text,re.S|re.I):
        table,body = match.groups()
        vals = sql_values(body)
        if table=='Customers': row=[vals[i] for i in (0,1,8)]
        elif table=='Products': row=[vals[i] for i in (0,1,5)]
        elif table=='Orders': row=[vals[0],vals[1],datetime.strptime(vals[3],'%m/%d/%Y').date().isoformat()]
        else: row=vals
        tables[table.replace(' ','')].append(row)
    counts = {t:len(rows) for t,rows in tables.items()}
    if counts != {'Customers':91,'Products':77,'Orders':830,'OrderDetails':2155}:
        raise ValueError(f'Không đạt số dòng nguồn đã biết: {counts}')
    return tables, hashlib.sha256(payload).hexdigest()

def write_manifest(folder, mode, params, source, fallback=None, manifest_name='main'):
    folder = Path(folder)
    dates=[]; counts={}
    for t in HEADERS:
        with (folder/f'{t}.csv').open(encoding='utf-8',newline='') as f:
            rows=list(csv.DictReader(f)); counts[t]=len(rows)
            if t=='Orders': dates=[r['OrderDate'] for r in rows if re.fullmatch(r'\d{4}-\d{2}-\d{2}',r['OrderDate'])]
    manifest={'mode':mode,'parameters':params,'source':source,'fallback_reason':fallback,
        'version':dataset_version(folder),'sha256':{t:file_hash(folder/f'{t}.csv') for t in HEADERS},
        'rows':counts,'schema':HEADERS,'encoding':'utf-8','delimiter':',','date_format':'yyyy-MM-dd',
        'discount':'fraction [0,1]','currency':'đơn vị tiền mô phỏng' if mode in ('synthetic','fixture') else 'đơn vị tiền nguồn (không xác định currency)',
        'date_min':min(dates) if dates else None,'date_max':max(dates) if dates else None}
    target=ROOT/f'data/manifests/{manifest_name}.json'; target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return manifest

def prepare(mode='auto', seed=20261010, customers=250, products=50, orders=5000, existing=None, dest=None):
    dest=Path(dest or ROOT/'data/raw')
    if any(dest.glob('*.csv')):
        raise ValueError('Thư mục đích đã có CSV. Chọn --dest mới; không ghi đè bộ raw bất biến.')
    fallback=None; params={'seed':seed,'customers':customers,'products':products,'orders':orders}
    actual=mode
    if mode=='existing':
        if not existing: raise ValueError('existing cần --existing DIR')
        dest.mkdir(parents=True,exist_ok=True)
        for t in HEADERS: shutil.copy2(Path(existing)/f'{t}.csv',dest/f'{t}.csv')
        source='Bốn CSV do người dùng cung cấp; chưa xác định currency'
    else:
        if mode=='auto':
            try:
                tables,source_hash=download_original(); actual='northwind'; params={'source_sha256':source_hash}
                source=SOURCE
            except Exception as exc:
                fallback=f'{type(exc).__name__}: {exc}'; actual='synthetic'
        if actual=='synthetic':
            tables=generate(seed,customers,products,orders); source='Generator dự án, seed cố định; mô phỏng theo cấu trúc Northwind'
        write_tables(dest,tables)
    manifest_name='main' if dest.resolve()==(ROOT/'data/raw').resolve() else dest.name
    return write_manifest(dest,actual,params,source,fallback,manifest_name=manifest_name)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['auto','synthetic','existing'],default='auto')
    parser.add_argument('--seed',type=int,default=20261010)
    parser.add_argument('--customers',type=int,default=250)
    parser.add_argument('--products',type=int,default=50)
    parser.add_argument('--orders',type=int,default=5000)
    parser.add_argument('--existing'); parser.add_argument('--dest')
    args=parser.parse_args()
    result=prepare(**vars(args)); fixtures()
    print(json.dumps(result,ensure_ascii=True,indent=2))

if __name__=='__main__': main()
