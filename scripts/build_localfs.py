"""Biên dịch adapter local Windows từ source đi kèm, dùng JDK và Hadoop jars của PySpark."""
import os,shutil,subprocess
from pathlib import Path
import pyspark
ROOT=Path(__file__).resolve().parents[1]
def main():
    java_home=os.environ.get('JAVA_HOME')
    javac=str(Path(java_home)/'bin/javac.exe') if os.name=='nt' and java_home else shutil.which('javac')
    jar=str(Path(java_home)/'bin/jar.exe') if os.name=='nt' and java_home else shutil.which('jar')
    target=ROOT/'work/java-classes'; target.mkdir(parents=True,exist_ok=True)
    (ROOT/'runtime').mkdir(exist_ok=True)
    classpath=str(Path(pyspark.__file__).parent/'jars/*')
    subprocess.run([javac,'-encoding','UTF-8','-cp',classpath,'-d',str(target),str(ROOT/'scripts/java/demo/PortableLocalFileSystem.java')],check=True)
    subprocess.run([jar,'cf',str(ROOT/'runtime/localfs.jar'),'-C',str(target),'.'],check=True)
    print('PASS: runtime/localfs.jar compiled from project Java source')
if __name__=='__main__':main()
