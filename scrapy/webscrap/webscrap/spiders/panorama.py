import scrapy
import os
from dotenv import load_dotenv
from pymongo import MongoClient


class PanoramaSpider(scrapy.Spider):
    name = "panorama"
    allowed_domains = ["panorama.pub"]
    start_urls = ["https://panorama.pub"]

    def parse(self, response):
        load_dotenv('.env')
        client = MongoClient(os.environ.get('MONGO_CONNECTION'))
        mydb = client[os.environ.get('MONGO_DBNAME')]
        mycol = mydb[os.environ.get('MONGO_DBNAME')]

        url_list = []
        for exist_url in mycol.find({},{ "_id": 0, "url": 1}):
            url_list.append(exist_url['url'])

        for url in response.xpath('/html/body/div[3]/div/div/div[2]/ul/li'):
            abs_link = response.urljoin(url.xpath('a/@href').get())
            print(url.xpath('a/@href').get(), end='')

            if abs_link in url_list:
                print("EXIST")
                continue
        
            yield scrapy.Request(abs_link, callback=self.parse_article)

    def parse_article(self, response):
        #print(response.xpath('//html/head/title//text()')[0])

        article = ''
        articleBody = response.xpath('/html/body/div[3]/div[2]/div/div[1]/div[3]/p//text()')

        for i in articleBody: article += i.get() + ' '
        
        yield {
            'url': response.url,
            'title': response.xpath('//html/head/title//text()')[0].get(),
            'description': response.xpath('/html/head/meta[@name = "description"]/@content')[0].get(),
            'author': response.xpath('/html/head/meta[@property = "article:author"]/@content')[0].get(),
            'published_time': response.xpath('/html/head/meta[@property = "article:published_time"]/@content')[0].get(),
            'article': article
        }