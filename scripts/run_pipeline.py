import sys,argparse,json,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.spark_pipeline.spark_session import ROOT,create_spark
from src.spark_pipeline.spark_service import load_dataset,run_analysis,release_dataset
from src.spark_pipeline.spark_export import json_value

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--dataset',default='data/raw'); p.add_argument('--country')
    p.add_argument('--start'); p.add_argument('--end'); p.add_argument('--top-n',type=int,default=10)
    p.add_argument('--engine',choices=['DataFrame API','Spark SQL'],default='DataFrame API')
    p.add_argument('--compare',action='store_true'); p.add_argument('--no-parquet',action='store_true'); p.add_argument('--final-demo',action='store_true')
    a=p.parse_args(); spark=create_spark('Northwind CLI')
    try:
        data=load_dataset(spark,ROOT/a.dataset)
        result=run_analysis(spark,data,a.country,a.start,a.end,a.top_n,a.engine,a.compare,not a.no_parquet)
        if a.final_demo: shutil.copytree(ROOT/result['output'],ROOT/'output/final_demo',dirs_exist_ok=True)
        print(json.dumps(result,default=json_value,ensure_ascii=True,indent=2))
        release_dataset(data)
    finally: spark.stop()

if __name__=='__main__': main()
