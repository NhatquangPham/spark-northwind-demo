"""Đáp án độc lập chỉ dùng trong kiểm thử, không được import bởi ứng dụng."""
import csv
from collections import defaultdict
from decimal import Decimal
from datetime import date

def oracle(folder,country=None,start=None,end=None,top_n=10):
    def read(t):
        with (folder/f'{t}.csv').open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
    customers={r['CustomerID']:r for r in read('Customers')}
    orders={r['OrderID']:r for r in read('Orders')}
    products={int(r['ProductID']):r for r in read('Products')}
    monthly=defaultdict(lambda:Decimal(0)); top=defaultdict(lambda:{'Revenue':Decimal(0),'Quantity':0})
    total=Decimal(0); count=0; oids=set(); cids=set()
    for row in read('OrderDetails'):
        order=orders[row['OrderID']]; customer=customers[order['CustomerID']]; day=order['OrderDate']
        if country and customer['Country']!=country:continue
        if start and day<start:continue
        if end and day>end:continue
        value=Decimal(row['UnitPrice'])*int(row['Quantity'])*(1-Decimal(row['Discount']))
        pid=int(row['ProductID']); qty=int(row['Quantity'])
        total+=value; count+=qty; oids.add(order['OrderID']); cids.add(order['CustomerID'])
        monthly[date.fromisoformat(day[:7]+'-01')]+=value
        top[pid]['Revenue']+=value; top[pid]['Quantity']+=qty
    return {'kpi':[{'Revenue':total,'Orders':len(oids),'Customers':len(cids),'Quantity':count}],
            'monthly':[{'OrderMonth':month,'Revenue':value} for month,value in sorted(monthly.items())],
            'top_products':[{'ProductID':pid,'ProductName':products[pid]['ProductName'],**q} for pid,q in sorted(top.items(),key=lambda r:(-r[1]['Revenue'],r[0]))[:top_n]]}
