# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import os
from dotenv import load_dotenv
from pymongo import MongoClient

class WebscrapPipeline:
    def process_item(self, item, spider):

        #print(ItemAdapter(item).asdict())
        client = MongoClient(os.environ.get('MONGO_CONNECTION'))
        mydb = client[os.environ.get('MONGO_DBNAME')]
        mycol = mydb[os.environ.get('MONGO_DBNAME')]

        mycol.insert_one(ItemAdapter(item).asdict())
        print('WRITE')

        return item
