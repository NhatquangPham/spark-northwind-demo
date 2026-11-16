import pytest
from src.spark_pipeline.spark_session import create_spark,ROOT
from src.spark_pipeline.spark_service import load_dataset,release_dataset

@pytest.fixture(scope='session')
def spark():
    session=create_spark('Northwind pytest real Spark')
    yield session
    session.stop()

@pytest.fixture(scope='session')
def tiny(spark):
    data=load_dataset(spark,ROOT/'data/fixtures/tiny')
    yield data
    release_dataset(data)

@pytest.fixture(scope='session')
def dirty(spark):
    data=load_dataset(spark,ROOT/'data/fixtures/dirty')
    yield data
    release_dataset(data)
