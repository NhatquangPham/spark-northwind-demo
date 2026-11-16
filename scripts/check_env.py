import sys,os,json,platform,subprocess,importlib.metadata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    result={'platform':platform.platform(),'python':sys.version,'cpu_count':os.cpu_count(),
            'java':subprocess.run(['java','-version'],capture_output=True,text=True).stderr.strip(),
            'packages':{name:importlib.metadata.version(name) for name in ['pyspark','streamlit','pandas','numpy','pyarrow','plotly','pytest','py4j']},
            'timezone_processing':'UTC','master':'local[4] (SPARK_MASTER override)','shuffle_partitions':4}
    (ROOT/'evidence').mkdir(exist_ok=True)
    (ROOT/'evidence/environment.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
